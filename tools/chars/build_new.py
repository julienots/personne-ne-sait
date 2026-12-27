"""build.py <id,id..|all> [--draft] : SDF -> mesh -> UV -> bake -> skin -> game/assets/chars/<id>.glb"""
import sys,os,io,json,time,numpy as np
from sdf import *
import cast,skel,glb
from skel import NAMES,PAR,RQ,IX
from skimage.measure import marching_cubes
import fast_simplification,xatlas
from scipy import ndimage,sparse
from scipy.spatial import cKDTree
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../game/assets/chars/')
def grid(m,lo,hi,h=.0034,H=.0272):
    q=int(round(H/h));n=np.ceil((hi-lo)/H).astype(int)
    c=[lo[a]+(np.arange(n[a])+.5)*H for a in range(3)]
    P=np.stack(np.meshgrid(*c,indexing='ij'),-1).reshape(-1,3);D,_=m.f(P)
    G=np.repeat(np.repeat(np.repeat(np.where(D<0,-.05,.05).reshape(n).astype(np.float32),q,0),q,1),q,2)
    near=np.nonzero(abs(D)<H*1.05)[0];of=(np.arange(q)+.5)*h-H/2
    O=np.stack(np.meshgrid(of,of,of,indexing='ij'),-1).reshape(-1,3)
    for s in range(0,len(near),400):
        nn=near[s:s+400];v,_=m.f((P[nn][:,None]+O[None]).reshape(-1,3));v=v.reshape(-1,q,q,q)
        for b,i in enumerate(nn):
            x,y,z=np.unravel_index(i,n);G[x*q:x*q+q,y*q:y*q+q,z*q:z*q+q]=v[b]
    return G,D.reshape(n),c
def warp_fn(ch,u=0):
    """monotone warp enlarging head and hands: gives them more triangles and texels"""
    y0=ch.O[1]-.17;hx=ch.J('hand_l')[0]-.02;S=ch.headgain*(.9 if u else 1);Hh=ch.handgain
    c=ch.J('hand_l')[1:]
    def I(d,w,g):   # integral of a ramp 1 -> g over [0,w]
        t=np.clip(d,0,w);return d+(g-1)*(t*t/(2*w)+np.maximum(d-w,0))
    def fwd(P):
        d=P[:,1]-y0;s=1+(S-1)*np.clip(d/.08,0,1);x=abs(P[:,0])-hx;h=1+(Hh-1)*np.clip(x/.05,0,1)
        return np.stack([np.sign(P[:,0])*(np.where(x>0,I(x,.05,Hh)+hx,abs(P[:,0])*s)),np.where(x>0,(P[:,1]-c[0])*h+c[0],I(d,.08,S)+y0),np.where(x>0,(P[:,2]-c[1])*h+c[1],ch.O[2]+(P[:,2]-ch.O[2])*s*(1+.45*np.clip(d/.08,0,1)*(P[:,2]>ch.O[2]+.02))-.02*s*.45*np.clip(d/.08,0,1)*(P[:,2]>ch.O[2]+.02))],1)
    return fwd
def simplify(V,F,fwd,target):
    Q=fwd(V)
    q2,f2,col=fast_simplification.simplify(Q.astype(np.float32),F.astype(np.int32),target_count=target,agg=4,return_collapses=True)
    q2=np.asarray(q2,float)
    # unwarp: newton on the fwd map starting from the nearest original vertex
    _,i=cKDTree(Q).query(q2);p=V[i].copy()
    for _ in range(12):
        r=q2-fwd(p);J=np.empty((len(p),3,3));e=1e-5
        for a in range(3):
            d=np.zeros(3);d[a]=e;J[:,:,a]=(fwd(p+d)-fwd(p-d))/(2*e)
        p+=np.clip(np.linalg.solve(J,r[...,None])[...,0],-.004,.004)
    return p,np.asarray(f2,np.int64)
def project(m,P,it=3,lim=.004,e=.0008):
    Q=P.copy()
    for _ in range(it):
        d,_=m.f(Q);g=m.g(Q,e);Q-=g*np.clip(d,-lim,lim)[:,None]*.9
    return Q
from numba import njit
@njit(cache=True)
def raster(uv,F,R,idx,bar):
    for f in range(F.shape[0]):
        ax,ay=uv[F[f,0]];bx,by=uv[F[f,1]];cx,cy=uv[F[f,2]]
        d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy)
        if abs(d)<1e-12:continue
        for y in range(max(0,int(min(ay,by,cy)-1)),min(R,int(max(ay,by,cy)+2))):
            for x in range(max(0,int(min(ax,bx,cx)-1)),min(R,int(max(ax,bx,cx)+2))):
                px=x+.5;py=y+.5
                u=((by-cy)*(px-cx)+(cx-bx)*(py-cy))/d;v=((cy-ay)*(px-cx)+(ax-cx)*(py-cy))/d;w=1-u-v
                if u>=-1e-6 and v>=-1e-6 and w>=-1e-6:
                    idx[y,x]=f;bar[y,x,0]=u;bar[y,x,1]=v;bar[y,x,2]=w
def fib(n):
    i=np.arange(n)+.5;p=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;return np.stack([np.cos(t)*np.sin(p),np.cos(p),np.sin(t)*np.sin(p)],1)
def weights(ch,V,F,I):
    mv,mw,_=skel.mannequin();T0=skel.RT;T1=ch.T
    # deform the mannequin on the character's joints (scale along each bone)
    child={'pelvis':'spine_01','spine_01':'spine_02','spine_02':'spine_03','spine_03':'neck_01','neck_01':'Head'}
    for s in 'lr':
        child.update({'clavicle_'+s:'upperarm_'+s,'upperarm_'+s:'lowerarm_'+s,'lowerarm_'+s:'hand_'+s,'hand_'+s:'middle_01_'+s,'thigh_'+s:'calf_'+s,'calf_'+s:'foot_'+s,'foot_'+s:'ball_'+s})
        for f in('index','middle','ring','pinky','thumb'):child.update({f+'_01_'+s:f+'_02_'+s,f+'_02_'+s:f+'_03_'+s})
    X=np.zeros_like(mv);g=ch.girth
    for i,n in enumerate(NAMES):
        w=mw[:,i];k=w>0
        if not k.any():continue
        d=mv[k]-T0[i];c=child.get(n)
        if c:
            a0=T0[IX[c]]-T0[i];a1=T1[IX[c]]-T1[i];u0=a0/np.linalg.norm(a0);u1=a1/np.linalg.norm(a1)
            al=(d@u0)[:,None];pe=d-al*u0;fg=g.get(n.split('_')[0],1);Y=al*np.linalg.norm(a1)/np.linalg.norm(a0)*u1+pe*fg
        else: Y=d*g.get(n.split('_')[0],1)
        X[k]+=w[k,None]*(Y+T1[i])
    side=np.sign(X[:,0]);W=np.zeros((len(V),len(NAMES)))
    d,i=cKDTree(X).query(V,k=6);q=1/(d+.004)**2;q/=q.sum(1)[:,None]
    for k in range(6):W+=mw[i[:,k]]*q[:,k,None]
    # explicit rules
    hy=(V-ch.O)/ch.H['scale'];hd=IX['Head'];nk=IX['neck_01']
    w=cast.ss(-.150,-.118,hy[:,1])*(abs(V[:,0])<.2)
    chin=cast.ss(.0,.04,hy[:,2])*cast.ss(-.165,-.135,hy[:,1])*(abs(V[:,0])<.12)
    w=np.maximum(w,chin)[:,None];Hw=np.zeros_like(W);Hw[:,hd]=1;W=W*(1-w)+Hw*w
    names=ch.m.parts
    # smoothing on the mesh graph
    E=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);n=len(V)
    A=sparse.coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),(n,n)).tocsr();A=((A+A.T)>0).astype(float);D=sparse.diags(1/np.asarray(A.sum(1)).ravel())@A
    isf=(abs(V[:,0])>ch.J('hand_l')[0]+.05)
    S=np.where(isf,.25,.5)[:,None]
    for _ in range(ch.wsmooth):W=W*(1-S)+(D@W)*S
    low=V[:,1]<ch.J('thigh_l')[1]-.12
    for sd,k in(('r',low&(V[:,0]>.002)),('l',low&(V[:,0]<-.002))):
        for b in('thigh_','calf_','foot_','ball_'):W[k,IX[b+sd]]=0
    W[W.sum(1)<1e-6,IX['pelvis']]=1;W/=W.sum(1)[:,None]
    W=ch.weights(V,I,W,names)
    W[W<.01]=0;o=np.argsort(-W,1)[:,:4];v=np.take_along_axis(W,o,1);v/=v.sum(1)[:,None]
    return o,v
def build(cid,draft=False,tris=None,log=True,lo_=False):
    """lo_: crowd version <id>_lo, 2500 triangles, 512 texture, same skeleton"""
    t0=time.time();ch=cast.CAST[cid]();m=ch.m;tris=tris or (2500 if lo_ else ch.tris);A=512 if lo_ else 1024
    if lo_:ch.headgain=1.75;ch.handgain=1.0;cid+='_lo'
    x1=ch.J('middle_03_l')[0]+.09;y1=ch.O[1]+ch.topm
    lo=np.array([-x1,-.02,-ch.zext[0]]);hi=np.array([x1,y1,ch.zext[1]])
    G,Gc,cc=grid(m,lo,hi,h=.0034)
    V,F,_,_=marching_cubes(G,0,spacing=(.0034,)*3);V=V+lo+.0017;del G
    F=F[:,::-1].astype(np.int64)
    # keep components bigger than a few cm
    E=sparse.coo_matrix((np.ones(len(F)*2),(np.r_[F[:,0],F[:,1]],np.r_[F[:,1],F[:,2]])),(len(V),)*2);nc,lab=sparse.csgraph.connected_components(E,False)
    cnt=np.bincount(lab);ok=cnt[lab]>250;F=F[ok[F[:,0]]];mp=np.cumsum(ok)-1;V=V[ok];F=mp[F]
    t1=time.time();n0=len(F)
    v,f=simplify(V,F,warp_fn(ch),tris)
    v=project(m,v);
    a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(a,axis=1);f=f[ar>1e-10]
    vn=m.g(v,.0030);a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (np.einsum('ij,ij->i',a,vn[f].mean(1))<0).mean()>.5:f=f[:,::-1]
    fl=(np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),vn[f].mean(1))<0).sum()
    at=xatlas.Atlas();co=xatlas.ChartOptions();co.max_cost=3.2;co.normal_deviation_weight=1.4;co.roundness_weight=.02;co.straightness_weight=3;co.normal_seam_weight=1;co.max_iterations=3
    po=xatlas.PackOptions();po.resolution=A;po.padding=4;po.bilinear=True;po.create_image=False
    wv=warp_fn(ch,1.0)(v);at.add_mesh(wv.astype(np.float32),f.astype(np.uint32),vn.astype(np.float32))
    po.resolution=A;po.texels_per_unit=0
    at.generate(co,po);r,f2,uv=at[0]
    # one atlas only: binary search of the texel density
    if at.atlas_count>1 or at.width>A or at.height>A:
        d=at.texels_per_unit
        while at.atlas_count>1 or at.width>A or at.height>A:
            d*=.97;po.texels_per_unit=d;at=xatlas.Atlas();at.add_mesh(wv.astype(np.float32),f.astype(np.uint32),vn.astype(np.float32));at.generate(co,po)
        r,f2,uv=at[0]
    uv=uv*np.array([at.width,at.height])/float(A)
    v2=v[r];n2=vn[r];f2=f2.astype(np.int64)
    d,I=m.f(v2)
    j,w=weights(ch,v,f,m.f(v)[1]);j=j[r];w=w[r]
    t2=time.time()
    # bake
    R=A if draft else 2*A
    idx=np.full((R,R),-1,np.int64);bar=np.zeros((R,R,3));raster(uv*R,f2,R,idx,bar)
    k=idx>=0;fi=f2[idx[k]];b=bar[k]
    P=(v2[fi]*b[...,None]).sum(1);Nl=(n2[fi]*b[...,None]).sum(1);Nl/=np.linalg.norm(Nl,axis=1)[:,None]
    P=project(m,P,2,.004);Nh=m.g(P,.0011);_,pi=m.f(P)
    C=ch.paint(P,pi,Nh,aa=.0006)
    occ=ao(Gc.astype(np.float64),np.array([c[0] for c in cc]),cc[0][1]-cc[0][0],P,Nl,fib(40),.22) if 0 else fine_ao(m,lo,hi,P,Nl)
    L=np.array([.15,.85,.50]);L/=np.linalg.norm(L)
    rel=np.clip((Nh-Nl)@L,-.7,.7)
    curv=-(m.f(P+Nl*.004)[0]-.004)                      # concave (+) / convex (-) at 4 mm
    curv2=-(m.f(P+Nl*.012)[0]-.012)
    cav=np.clip(curv/.004,-1,1);cav2=np.clip(curv2/.012,-1,1)
    em=ch.emissive(P,pi)
    occ=np.clip(occ*1.15-.04,0,1)
    hd_y=ch.loc(P)[:,1]
    aoC=1-occ[:,None]*np.where((hd_y>-.13)[:,None],np.array([.42,.52,.50]),np.array([.62,.72,.70]))
    sh=(1+.42*rel-.16*np.clip(cav,0,1)-.20*np.clip(cav2,0,1)+.10*np.clip(-cav,0,1))*(.93+.10*Nl[:,1]+.05*Nl[:,2])
    sh=sh*(.90+.12*np.clip(P[:,1]/1.6,0,1))              # soft vertical gradient: face and chest read first
    lum=aoC*np.clip(sh,.3,1.3)[:,None]
    C=np.clip(C*(lum*(1-em[:,None])+em[:,None]),0,1)
    img=np.zeros((R,R,3));img[k]=C;cov=k.astype(float)
    if R==2*A:
        img=(img*cov[...,None]).reshape(A,2,A,2,3).sum((1,3));cv=cov.reshape(A,2,A,2).sum((1,3));img=img/np.maximum(cv,1)[...,None];k=cv>0
    q=ndimage.distance_transform_edt(~k,return_distances=False,return_indices=True);img=img[q[0],q[1]]
    im=Image.fromarray((img*255+.5).astype(np.uint8));bf=io.BytesIO();im.save(bf,'JPEG',quality=90,subsampling=0,optimize=True)
    # write
    g=glb.W();LT=skel.local_translations(ch.T);LQ=skel.local_quats();g.j['nodes'].append(dict(name=cid,mesh=0,skin=0));b0=glb.add_skeleton(g,NAMES,PAR,LT,LQ)
    ibm=np.zeros((len(NAMES),4,4),np.float32)
    from scipy.spatial.transform import Rotation as Ro
    WQ=[];WT=[]
    for i,p in enumerate(PAR):   # world transforms rebuilt from the rounded locals
        r_=Ro.from_quat(LQ[i]).as_matrix();
        if p<0:WQ.append(r_);WT.append(LT[i])
        else:WQ.append(WQ[p]@r_);WT.append(WT[p]+WQ[p]@LT[i])
        M=np.eye(4);M[:3,:3]=WQ[i].T;M[:3,3]=-WQ[i].T@WT[i];ibm[i]=M.T
    order=np.argsort(f2.min(1));f3=f2[order]
    wt=np.round(w*255).astype(int);wt[:,0]+=255-wt.sum(1)
    at_=dict(POSITION=g.acc(v2.astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.acc(n2.astype(np.float32),'VEC3',34962),TEXCOORD_0=g.acc(np.round(np.clip(uv,0,1)*65535).astype(np.uint16),'VEC2',34962,True),
        JOINTS_0=g.acc(j.astype(np.uint8),'VEC4',34962),WEIGHTS_0=g.acc(wt.astype(np.uint8),'VEC4',34962,True))
    g.j['meshes']=[dict(name=cid,primitives=[dict(attributes=at_,indices=g.acc(f3.astype(np.uint16).ravel(),'SCALAR',34963),material=0)])]
    g.j['skins']=[dict(joints=[b0+i for i in range(len(NAMES))],inverseBindMatrices=g.acc(ibm.reshape(-1,16),'MAT4'),skeleton=b0)]
    ims=g.view(bf.getvalue());g.j['images']=[dict(bufferView=ims,mimeType='image/jpeg')];g.j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    g.j['textures']=[dict(source=0,sampler=0)];g.j['materials']=[dict(name='char',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.78))]
    ht=float(v2[:,1].max());meta=dict(height=round(ht,3),legScale=round(float(ch.T[IX['pelvis']][1]/skel.RT[IX['pelvis']][1]),4),eyeHeight=round(float(ch.O[1]),3))
    g.j['scenes']=[dict(name=cid,nodes=[0,b0],extras=meta)];os.makedirs(OUT,exist_ok=True);p=OUT+cid+'.glb';g.save(p)
    cj=OUT+'chars.json';J=json.load(open(cj)) if os.path.exists(cj) else {}
    J[cid]=dict(file=cid+'.glb',**meta,tris=len(f2),verts=len(v2),bytes=os.path.getsize(p));
    J=json.load(open(cj))|{cid:J[cid]} if os.path.exists(cj) else J
    json.dump(dict(sorted(J.items())),open(cj,'w'),indent=1)
    if log:print(cid,f'mc {n0} -> {len(f2)} tris {len(v2)} verts, charts {at.chart_count}, util {at.utilization:.2f}, flipped {fl}, {os.path.getsize(p)//1024} KB, h {ht:.2f}, {t1-t0:.0f}+{t2-t1:.0f}+{time.time()-t2:.0f}s',flush=True)
def fine_ao(m,lo,hi,P,N):
    h=.011;n=np.ceil((hi-lo)/h).astype(int)+1;ax=[lo[a]+np.arange(n[a])*h for a in range(3)]
    G=m.f(np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3))[0].reshape(n).astype(np.float64)
    return ao(G,lo.astype(float),h,P,N,fib(56),.24)
if __name__=='__main__':
    a=[x for x in sys.argv[1:] if not x.startswith('--')];ids=list(cast.CAST) if a[0]=='all' else a[0].split(',')
    for i in ids:build(i,'--draft' in sys.argv,lo_='--lo' in sys.argv)
