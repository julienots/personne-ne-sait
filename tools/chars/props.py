"""props.py : shield / baton / flashlight / tuning_fork. Authored in the local frame of the hand bone:
origin = hand bone (wrist), +Y = along the fingers, +Z = thumb side, palm = +X (left hand) / -X (right hand). Attach with an identity transform."""
import io,os,json,numpy as np
from sdf import *
from head import hexc,ss,mix
from cast_base import decal,CREAM,PET
from build import grid,project,raster,fine_ao,OUT,marching_cubes,xatlas,ndimage,Image
import fast_simplification,glb
def dec(v,f,n):
    """extra passes while the silhouette is kept"""
    b=np.r_[v.min(0),v.max(0)]
    for t in(.8,.65,.5,.35):
        if len(f)<=n*1.05:break
        a,c=fast_simplification.simplify(v.astype(np.float32),f.astype(np.int32),target_count=max(n,int(len(f)*t)),agg=5)
        if abs(np.r_[a.min(0),a.max(0)]-b).max()>.004:break
        v,f=a,c
    return v,f
def save(name,m,paint,lo,hi,h,tris,R,rough=.6,metal=0,emis=None):
    lo=np.array(lo,float);hi=np.array(hi,float);G,_,_=grid(m,lo,hi,h=h,H=h*8);V,F,_,_=marching_cubes(G,0,spacing=(h,)*3);V=V+lo+h/2;F=F[:,::-1]
    v,f=fast_simplification.simplify(V.astype(np.float32),F.astype(np.int32),target_count=tris,agg=4);v,f=dec(v,f,tris);v=project(m,np.asarray(v,float),3,.002);f=np.asarray(f,np.int64)
    ok=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>1e-10;f=f[ok];n=m.g(v,.0012)
    if (np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f].mean(1))<0).mean()>.5:f=f[:,::-1]
    co=xatlas.ChartOptions();co.max_cost=4;po=xatlas.PackOptions();po.resolution=R;po.padding=3;po.bilinear=True;d=0
    while 1:
        at=xatlas.Atlas();at.add_mesh(v.astype(np.float32),f.astype(np.uint32),n.astype(np.float32));at.generate(co,po)
        if at.atlas_count==1 and max(at.width,at.height)<=R:break
        po.texels_per_unit=at.texels_per_unit*.96
    r,f2,uv=at[0];uv=uv*np.array([at.width,at.height])/R;v2=v[r];n2=n[r];f2=f2.astype(np.int64)
    S=R*2;idx=np.full((S,S),-1,np.int64);bar=np.zeros((S,S,3));raster(uv*S,f2,S,idx,bar);k=idx>=0;fi=f2[idx[k]];b=bar[k][...,None]
    P=(v2[fi]*b).sum(1);N=(n2[fi]*b).sum(1);N/=np.linalg.norm(N,axis=1)[:,None];_,pi=m.f(P);C=np.clip(paint(P,pi,N),0,1);oc=fine_ao(m,lo-.05,hi+.05,P,N);C=C*(1-.6*oc[:,None])*(.92+.10*N[:,2:3])
    img=np.zeros((S,S,3));img[k]=C;cv=k.astype(float).reshape(R,2,R,2).sum((1,3));img=img.reshape(R,2,R,2,3).sum((1,3))/np.maximum(cv,1)[...,None];q=ndimage.distance_transform_edt(cv==0,return_distances=False,return_indices=True);img=img[q[0],q[1]]
    bf=io.BytesIO();Image.fromarray((np.clip(img,0,1)*255+.5).astype(np.uint8)).save(bf,'JPEG',quality=90,subsampling=0)
    g=glb.W();g.j['nodes']=[dict(name=name,mesh=0)];g.j['scenes']=[dict(name=name,nodes=[0])]
    a=dict(POSITION=g.acc(v2.astype(np.float32),'VEC3',34962,mm=True),NORMAL=g.acc(n2.astype(np.float32),'VEC3',34962),TEXCOORD_0=g.acc(np.round(np.clip(uv,0,1)*65535).astype(np.uint16),'VEC2',34962,True))
    g.j['meshes']=[dict(name=name,primitives=[dict(attributes=a,indices=g.acc(f2.astype(np.uint16).ravel(),'SCALAR',34963),material=0)])]
    g.j['images']=[dict(bufferView=g.view(bf.getvalue()),mimeType='image/jpeg')];g.j['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)];g.j['textures']=[dict(source=0,sampler=0)];g.j['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=metal,roughnessFactor=rough))]
    g.save(OUT+name+'.glb');print(name,len(f2),'tris',len(v2),'verts',os.path.getsize(OUT+name+'.glb')//1024,'KB',v2.min(0).round(2),v2.max(0).round(2))
rep=lambda c,P:np.repeat(hexc(c)[None],len(P),0)
def baton():
    x,y=-.042,.130;m=Model();m.part('b',.001,.004);a=lambda z,r2,z2,r1:m.cone((x,y,z),(x,y,z2),r1,r2,k=.004)
    a(-.085,.0175,.075,.0170);a(.075,.0165,.47,.0165);m.ell((x,y,-.088),(.022,.022,.012),k=.004);m.torus((x,y,.082),.0175,.0065,R=rot(90,0,0),k=.003);m.ell((x,y,.476),.0195,k=.006)
    for q in range(6):m.torus((x,y,-.065+.022*q),.0185,.0035,R=rot(90,0,0),op=EMB,k=.0035,h=-.0022)
    m.build()
    def p(P,I,N):C=mix(rep('#1b1d21',P),hexc('#5a626b'),ss(.2,1,N[:,1])*.6);C=np.where((P[:,2]<.072)[:,None],C*1.15,C);return mix(C,CREAM,(abs(P[:,2]-.435)<.012)*1.)
    save('baton',m,p,(x-.05,y-.05,-.13),(x+.05,y+.05,.53),.0022,420,256)
def flashlight():
    x,y=.041,.128;m=Model();m.part('f',.001,.004);m.cone((x,y,-.095),(x,y,.085),.0185,.0185);m.cyl((x,y,-.10),.0205,.010,.004,R=rot(90,0,0),k=.003);m.cone((x,y,.085),(x,y,.125),.0190,.0290,k=.006);m.cyl((x,y,.142),.0335,.022,.005,R=rot(90,0,0),k=.006);m.cyl((x,y,.166),.0270,.008,.002,R=rot(90,0,0),op=SUB,k=.002);m.ell((x,y+.0185,.050),(.007,.005,.011),k=.002)
    for q in range(5):m.torus((x,y,-.075+.024*q),.0195,.004,R=rot(90,0,0),op=EMB,k=.0035,h=-.002)
    m.build()
    def p(P,I,N):
        C=mix(rep('#23272c',P),hexc('#6d7780'),ss(.2,1,N[:,1])*.6);C=mix(C,hexc('#F08A3C'),(abs(P[:,2]-.120)<.004)*1.);r=np.hypot(P[:,0]-x,P[:,1]-y);C=mix(C,hexc('#FFF1CC'),(r<.0268)*(P[:,2]>.150)*(N[:,2]>.5)*1.);return mix(C,hexc('#E23D3D'),((P[:,1]-y)>.0195)*(abs(P[:,2]-.05)<.010)*1.)
    save('flashlight',m,p,(x-.06,y-.06,-.13),(x+.06,y+.06,.19),.0020,520,256)
def fork():
    x,y=-.041,.126;m=Model();m.part('t',.001,.003);m.cone((x,y,-.075),(x,y,.085),.0080,.0080);m.ell((x,y,-.080),.0125,k=.004);m.ell((x,y,.075),(.0125,.0125,.012),k=.006)
    for i in(1,-1):m.chain([(x,y,.085),(x,y+i*.020,.100),(x,y+i*.0265,.130),(x,y+i*.0265,.350)],.0072,k=.003,n=11);m.ell((x,y+i*.0265,.352),.0085,k=.003)
    for q in range(4):m.torus((x,y,-.05+.024*q),.0085,.003,R=rot(90,0,0),op=EMB,k=.003,h=.0018)
    m.build()
    def p(P,I,N):return mix(mix(rep('#C98F3A',P),hexc('#FFE9B8'),ss(.1,1,N[:,0]*-.5+N[:,1]*.6+.2)*.7),hexc('#F0A83C')*1.05,ss(.25,.35,P[:,2])*.5)
    save('tuning_fork',m,p,(x-.04,y-.06,-.12),(x+.04,y+.06,.38),.0018,620,256)
def shield():
    # plate: normal -X, up +Z, width along Y; curved around the bearer
    cx,cy,cz=-.150,-.110,-.20;W,Hh=.315,.50;Rr=.62;ax=cx+Rr;m=Model();m.part('s',.001,.006)
    m.cyl((ax,cy,cz),Rr,.9,.01,R=rot(90,0,0),k=0);m.cyl((ax,cy,cz),Rr-.018,1.2,.01,R=rot(90,0,0),op=SUB,k=.002);m.box((cx+.05,cy,cz),(.16,W,Hh),r=.085,R=None,op=INTER,k=.004)
    # rim following the outline
    a=np.linspace(0,2*np.pi,49);e=.28;u=np.sign(np.cos(a))*abs(np.cos(a))**e*(W-.006);v=np.sign(np.sin(a))*abs(np.sin(a))**(e*.75)*(Hh-.006);px=ax-np.sqrt((Rr-.009)**2-u**2)
    m.chain(np.stack([px,cy+u,cz+v],1),.0135,k=.004)
    m.box((cx+.010,cy,cz+.255),(.030,.150,.062),r=.022,op=EMB,k=.008,h=.006)
    m.ell((cx+.004,cy,cz-.06),(.026,.105,.105),k=.010)
    for z in(-.44,.44):
        for yy in(-.2,.2):m.ell((ax-np.sqrt(Rr**2-yy**2)-.002,cy+yy,cz+z),(.008,.014,.014),k=.003)
    m.part('g',.001,.004);gx,gy=.046,.146;m.cone((gx,gy,-.075),(gx,gy,.075),.0145,k=0)
    for z in(-.078,.078):m.chain([(gx,gy,z),(gx-.05,gy,z*1.1),(ax-np.sqrt((Rr-.018)**2-(gy-cy)**2)+.002,gy,z*1.15)],.0125,k=.003,n=6)
    m.build()
    def p(P,I,N):
        y=P[:,1]-cy;z=P[:,2]-cz;out=N[:,0]<.1;C=mix(rep('#2B5260',P),hexc('#5f8d97'),ss(.0,.5,z)*.35);C=np.where(out[:,None],C,hexc('#1c2c33'))
        ed=np.maximum(abs(y)-W+.030,abs(z)-Hh+.030);C=mix(C,hexc('#1a2429'),ss(-.002,.002,ed))
        w=(abs(y)<.135)&(abs(z-.255)<.048);C=mix(C,mix(rep('#0f1c22',P),hexc('#9FD0D4'),ss(.004,0,abs((y*.6+z-.255))-.012)*.7),w*1.)
        C=mix(C,CREAM,(abs(z+.255)<.030)*(abs(y)<.20)*out*1.);C=mix(C,PET*.8,decal('IRIS',-y,z+.255,.036)*out)          # reader's right = -Y seen from the front
        q=np.hypot(y,z+.06);e2=ss(.001,-.001,abs(q-.078)-.009);C=mix(C,CREAM,e2*out);l=ss(.0012,-.0012,abs(z+.06+.030*(1-(y/.078)**2)-.012)-.007)*(q<.074);C=mix(C,CREAM,l*out)
        for d in(-.045,0,.045):C=mix(C,CREAM,ss(.0012,-.0012,np.hypot((y-d-(z+.095)*-d*8*.0),0)-.0045)*(z+.06<-.022-(0 if d else .006)+.0)*(z+.06>-.046-(0 if d else .008))*out)
        C=np.where((I==1)[:,None],hexc('#17191c'),C);return C
    save('shield',m,p,(cx-.06,cy-W-.04,cz-Hh-.04),(.10,cy+W+.04,cz+Hh+.04),.0042,1500,512)
if __name__=='__main__':
    baton();flashlight();fork();shield()
    json.dump({'_frame':'hand bone local axes: +Y fingers, +Z thumb side, palm +X (hand_l) / -X (hand_r); attach with identity transform','baton':dict(bone='hand_r',grip=[-.042,.130,0],axis='+Z towards the tip'),'flashlight':dict(bone='hand_l',grip=[.041,.128,0],axis='+Z = beam, lens at z=0.166'),'tuning_fork':dict(bone='hand_r',grip=[-.041,.126,0],axis='+Z towards the prongs'),'shield':dict(bone='hand_l',grip=[.046,.146,0],axis='outer face -X, up +Z (upright and facing forward in shield_idle)')},open(OUT+'props.json','w'),indent=1)
