"""lod.py <id,id..|all> : light version <id>_lo.glb (same skeleton, <=1600 triangles, 256 px texture) made from the finished <id>.glb"""
import sys,os,io,json,time,struct,numpy as np,xatlas,fast_simplification
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image
import cast2 as cast,build,glb
OUT=build.OUT;CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32};NC=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)
def load(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:]
    vw=lambda i:B[j['bufferViews'][i].get('byteOffset',0):][:j['bufferViews'][i]['byteLength']]
    def acc(i):
        a=j['accessors'][i];c=NC[a['type']];t=np.dtype(CT[a['componentType']]);v=j['bufferViews'][a['bufferView']];st=v.get('byteStride') or c*t.itemsize;raw=np.frombuffer(vw(a['bufferView']),np.uint8)[a.get('byteOffset',0):]
        r=np.lib.stride_tricks.as_strided(raw,(a['count'],c*t.itemsize),(st,1)).copy().view(t).astype(float);return r/np.iinfo(t).max if a.get('normalized') else r
    return j,acc,vw
def make(cid,tris=1590,A=256):
    t0=time.time();j,acc,vw=load(OUT+cid+'.glb');pr=j['meshes'][0]['primitives'][0];a=pr['attributes'];P,N,UV,JO,WE=(acc(a[k]) for k in('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'));F=acc(pr['indices']).astype(int).reshape(-1,3)
    tex=np.asarray(Image.open(io.BytesIO(vw(j['images'][0]['bufferView']))).convert('RGB'))/255.;T=tex.shape[0];ch=cast.CAST[cid]()
    # weld the uv seams, simplify with the head a little favoured and the hands reduced
    _,i0,iv=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True);V=P[i0];G=iv.ravel()[F];G=G[(G[:,0]!=G[:,1])&(G[:,1]!=G[:,2])&(G[:,0]!=G[:,2])]
    ch.headgain=1+.42*(ch.headgain-1);ch.handgain=.80
    fw=build.warp_fn(ch);v,f=build.simplify(V,G,fw,tris)
    ar=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1);f=f[ar>1e-10];u,f=np.unique(f,return_inverse=True);v=v[u];f=f.reshape(-1,3)
    # dense samples of the full model
    rng=np.random.default_rng(1);c=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);ar=np.linalg.norm(c,axis=1);hd=1+4*(P[F].mean(1)[:,1]>ch.O[1]-.17);w=ar*hd;q=rng.choice(len(F),420000,p=w/w.sum());b=rng.dirichlet((1,1,1),len(q))
    mix=lambda X:(X[F[q]]*b[...,None]).sum(1);SP,SN,SU=mix(P),mix(N),mix(UV);SN/=np.linalg.norm(SN,axis=1)[:,None];xy=np.clip(SU*T-.5,0,T-1.001);x0=xy.astype(int);r=xy-x0;SC=0
    for dx in(0,1):
        for dy in(0,1):SC=SC+tex[x0[:,1]+dy,x0[:,0]+dx]*((r[:,0] if dx else 1-r[:,0])*(r[:,1] if dy else 1-r[:,1]))[:,None]
    K=cKDTree(SP)
    def near(p,n,k,pw):
        d,i=K.query(p,k=k);al=np.einsum('pkc,pc->pk',SN[i],n);z=1/(d+.0008)**pw*np.clip(al,.02,1)**3;z/=z.sum(1)[:,None];return i,z
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros_like(v)
    for k in range(3):np.add.at(n,f[:,k],fn)
    n/=np.linalg.norm(n,axis=1)[:,None]+1e-12;i,z=near(v,n,24,1.);m=(SN[i]*z[...,None]).sum(1)+.35*n;n=m/np.linalg.norm(m,axis=1)[:,None]
    # weights through the closest full vertices
    W=np.zeros((len(P),len(build.NAMES)));np.put_along_axis(W,JO.astype(int),WE,1);fi=F[q[i]];ww=(W[fi]*b[i][...,None]).sum(2);o=(ww*z[...,None]).sum(1);s=np.argsort(-o,1)[:,:4];x=np.take_along_axis(o,s,1);x[x<.01]=0;x/=x.sum(1)[:,None]
    # atlas
    co=xatlas.ChartOptions();co.max_cost=3.2;co.normal_deviation_weight=1.2;co.roundness_weight=.02;co.straightness_weight=3;co.max_iterations=3;po=xatlas.PackOptions();po.resolution=A;po.padding=2;po.bilinear=True;po.create_image=False;po.texels_per_unit=0;wv=build.warp_fn(ch,1.0)(v)
    def gen():
        at=xatlas.Atlas();at.add_mesh(wv.astype(np.float32),f.astype(np.uint32),n.astype(np.float32));at.generate(co,po);return at
    at=gen();d=at.texels_per_unit
    while at.atlas_count>1 or at.width>A or at.height>A:d*=.98;po.texels_per_unit=d;at=gen()
    r,f2,uv=at[0];uv=uv*np.array([at.width,at.height])/A;f2=f2.astype(np.int64);v2=v[r];n2=n[r];s=s[r];x=x[r]
    R=A*4;idx=np.full((R,R),-1,np.int64);bar=np.zeros((R,R,3));build.raster(uv*R,f2,R,idx,bar);k=idx>=0;fi=f2[idx[k]];bb=bar[k][...,None];pp=(v2[fi]*bb).sum(1);pn=(n2[fi]*bb).sum(1);pn/=np.linalg.norm(pn,axis=1)[:,None]
    i,z=near(pp,pn,5,2.);img=np.zeros((R,R,3));img[k]=(SC[i]*z[...,None]).sum(1);cv=k.astype(float)
    img=img.reshape(A,4,A,4,3).sum((1,3));cv=cv.reshape(A,4,A,4).sum((1,3));img/=np.maximum(cv,1)[...,None];k=cv>0
    bl=ndimage.gaussian_filter(img*k[...,None],(.8,.8,0))/np.maximum(ndimage.gaussian_filter(k*1.,.8),1e-3)[...,None];img=np.where(k[...,None],np.clip(img+.35*(img-bl),0,1),img)      # light sharpening
    e=ndimage.distance_transform_edt(~k,return_distances=False,return_indices=True);img=img[e[0],e[1]];bf=io.BytesIO();Image.fromarray((img*255+.5).astype(np.uint8)).save(bf,'JPEG',quality=90,subsampling=0,optimize=True)
    # write: same nodes and skin as the full file
    g=glb.W();nm=cid+'_lo';g.j['nodes']=json.loads(json.dumps(j['nodes']));g.j['nodes'][0]['name']=nm
    wt=np.round(x*255).astype(int);wt[:,0]+=255-wt.sum(1);o=np.argsort(f2.min(1));at_=dict(POSITION=g.acc(v2.astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.acc(n2.astype(np.float32),'VEC3',34962),TEXCOORD_0=g.acc(np.round(np.clip(uv,0,1)*65535).astype(np.uint16),'VEC2',34962,True),JOINTS_0=g.acc(s.astype(np.uint8),'VEC4',34962),WEIGHTS_0=g.acc(wt.astype(np.uint8),'VEC4',34962,True))
    g.j['meshes']=[dict(name=nm,primitives=[dict(attributes=at_,indices=g.acc(f2[o].astype(np.uint16).ravel(),'SCALAR',34963),material=0)])]
    sk=dict(j['skins'][0]);sk['inverseBindMatrices']=g.acc(acc(sk['inverseBindMatrices']).astype(np.float32),'MAT4');g.j['skins']=[sk]
    g.j['images']=[dict(bufferView=g.view(bf.getvalue()),mimeType='image/jpeg')]
    for q_ in('samplers','textures','materials','scenes'):g.j[q_]=j[q_]
    g.j['scenes']=[dict(j['scenes'][0],name=nm)];p=OUT+nm+'.glb';g.save(p+'.tmp');os.replace(p+'.tmp',p)
    cj=OUT+'chars.json';J=json.load(open(cj));J[nm]={**{q_:J[cid][q_] for q_ in('height','legScale','eyeHeight')},'file':nm+'.glb','lod_of':cid,'tris':len(f2),'verts':len(v2),'bytes':os.path.getsize(p)};J[cid]['lo']=nm;json.dump(dict(sorted(J.items())),open(cj+'.tmp','w'),indent=1);os.replace(cj+'.tmp',cj)
    print(nm,len(f2),'tris',len(v2),'verts',os.path.getsize(p)//1024,'KB charts',at.chart_count,f'{time.time()-t0:.0f}s',flush=True)
if __name__=='__main__':
    for i in(list(cast.CAST) if sys.argv[1]=='all' else sys.argv[1].split(',')):make(i)
