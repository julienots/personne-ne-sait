"""Data driven signed distance field engine (numba).
A model = ordered list of ops grouped in parts. glTF space: +Y up, +Z front, +X = character's left."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS','2')
import numpy as np, math
from numba import njit, prange

ELL,CONE,BOX,TORUS,CYL,PLANE,REF,NOISE,RIDGE=range(9)
UNION,SUB,INTER,EMB,ADD=range(5)
NF=32

@njit(cache=True,fastmath=True,inline='always')
def _hash(i,j,k):
    n=(i*374761393+j*668265263+k*2147483647)&0xffffffff
    n=((n^(n>>13))*1274126177)&0xffffffff
    return ((n^(n>>16))&0xffff)/32767.5-1.0

@njit(cache=True,fastmath=True)
def vnoise(x,y,z):
    i=math.floor(x);j=math.floor(y);k=math.floor(z)
    x-=i;y-=j;z-=k;i=int(i);j=int(j);k=int(k)
    u=x*x*x*(x*(x*6-15)+10);v=y*y*y*(y*(y*6-15)+10);w=z*z*z*(z*(z*6-15)+10)
    a=_hash(i,j,k)*(1-u)+_hash(i+1,j,k)*u
    b=_hash(i,j+1,k)*(1-u)+_hash(i+1,j+1,k)*u
    c=_hash(i,j,k+1)*(1-u)+_hash(i+1,j,k+1)*u
    d=_hash(i,j+1,k+1)*(1-u)+_hash(i+1,j+1,k+1)*u
    return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w

@njit(cache=True,fastmath=True)
def _prim(o,x,y,z,acc):
    t=int(o[0])
    dx=x-o[13];dy=y-o[14];dz=z-o[15]
    X=o[4]*dx+o[5]*dy+o[6]*dz; Y=o[7]*dx+o[8]*dy+o[9]*dz; Z=o[10]*dx+o[11]*dy+o[12]*dz
    if t==ELL:
        a=o[17];b=o[18];c=o[19]
        k0=math.sqrt((X/a)**2+(Y/b)**2+(Z/c)**2)
        k1=math.sqrt((X/(a*a))**2+(Y/(b*b))**2+(Z/(c*c))**2)
        if k1<1e-9: d=-min(a,min(b,c))
        else: d=k0*(k0-1.0)/k1
    elif t==CONE: # local axis Y from 0 to h ; r1 -> r2
        h=o[17];r1=o[18];r2=o[19]
        q=math.sqrt(X*X+Z*Z)
        if h<1e-6: d=math.sqrt(q*q+Y*Y)-max(r1,r2)
        else:
            b=(r1-r2)/h
            if b>0.999:b=0.999
            if b<-0.999:b=-0.999
            a=math.sqrt(1-b*b); k=-b*q+a*Y
            if k<0: d=math.sqrt(q*q+Y*Y)-r1
            elif k>a*h: d=math.sqrt(q*q+(Y-h)**2)-r2
            else: d=q*a+Y*b-r1
    elif t==BOX:
        r=o[20]
        a=abs(X)-o[17]+r;b=abs(Y)-o[18]+r;c=abs(Z)-o[19]+r
        d=math.sqrt(max(a,0)**2+max(b,0)**2+max(c,0)**2)+min(max(a,max(b,c)),0.0)-r
    elif t==TORUS: # ring in XZ
        q=math.sqrt(X*X+Z*Z)-o[17]; d=math.sqrt(q*q+Y*Y)-o[18]
    elif t==CYL: # axis Y, radius, halfheight, round
        r=o[19]
        a=math.sqrt(X*X+Z*Z)-o[17]+r;b=abs(Y)-o[18]+r
        d=min(max(a,b),0.0)+math.sqrt(max(a,0)**2+max(b,0)**2)-r
    elif t==PLANE: d=Y
    else: d=0.0
    return d*o[16]

@njit(cache=True,fastmath=True)
def evalp(ops,x,y,z,out):
    """fills out[part]"""
    out[:]=1.0;g=1.0
    for i in range(ops.shape[0]):
        o=ops[i]; part=int(o[3]); acc=out[part]; op=int(o[1]); k=o[2]; t=int(o[0])
        if t==REF:
            d=out[int(o[17])]-o[18]
        elif t==NOISE or t==RIDGE:
            if abs(acc)>0.08: continue
            m=1.0
            if o[25]>0:
                q=math.sqrt(((x-o[26])/o[29])**2+((y-o[27])/o[30])**2+((z-o[28])/o[31])**2)
                if q>=1: continue
                m=(1-q*q);m=m*m
            dx=x-o[13];dy=y-o[14];dz=z-o[15]
            X=o[4]*dx+o[5]*dy+o[6]*dz; Y=o[7]*dx+o[8]*dy+o[9]*dz; Z=o[10]*dx+o[11]*dy+o[12]*dz
            n=vnoise(X+o[20],Y+o[21],Z+o[22])
            if t==RIDGE: n=(1-abs(n)*2.2); n=n if n>-0.6 else -0.6
            out[part]=acc-o[17]*m*n
            continue
        elif o[23]>0:
            if o[25]<=0 or (math.sqrt((x-o[26])**2+(y-o[27])**2+(z-o[28])**2)-o[25])*o[22]<g:
                d=_prim(o,x,y,z,acc)
                if d<g:g=d
            if o[23]<1.5: continue
            d=g;g=1.0
        else:
            if o[25]>0:
                lb=(math.sqrt((x-o[26])**2+(y-o[27])**2+(z-o[28])**2)-o[25])
                if op==UNION:
                    if lb>acc+k:
                        continue
                elif op==SUB:
                    if lb>k-acc and lb>0: continue
                elif op==EMB:
                    if lb>3*k: continue
            d=_prim(o,x,y,z,acc)
        if op==UNION:
            h=max(k-abs(acc-d),0.0)
            out[part]=min(acc,d)-(h*h/k*0.25 if k>0 else 0.0)
        elif op==SUB:
            d=-d; h=max(k-abs(acc-d),0.0)
            out[part]=max(acc,d)+(h*h/k*0.25 if k>0 else 0.0)
        elif op==INTER:
            h=max(k-abs(acc-d),0.0)
            out[part]=max(acc,d)+(h*h/k*0.25 if k>0 else 0.0)
        elif op==EMB: # gaussian bump of height o[24], width k around primitive
            dd=max(d,0.0)/k
            out[part]=acc-o[24]*math.exp(-dd*dd)
        elif op==ADD:
            out[part]=acc+d

@njit(cache=True,fastmath=True)
def scene(ops,blend,x,y,z,tmp):
    evalp(ops,x,y,z,tmp)
    acc=1.0;b=0;bd=1.0
    for p in range(blend.shape[0]):
        if blend[p]<0: continue   # helper part, not rendered
        d=tmp[p];k=blend[p]
        if d<bd: bd=d;b=p
        h=max(k-abs(acc-d),0.0)
        acc=min(acc,d)-(h*h/k*0.25 if k>0 else 0.0)
    return acc,b

CH=256;BAND=.05
@njit(cache=True,fastmath=True)
def _sub(ops,P,a,b):
    """ops that matter for the points a..b (valid within BAND of the surface)"""
    lo=P[a].copy();hi=P[a].copy()
    for i in range(a,b):
        for q in range(3):
            v=P[i,q]
            if v<lo[q]:lo[q]=v
            if v>hi[q]:hi[q]=v
    c=(lo+hi)/2;R=math.sqrt(((hi-lo)**2).sum())/2+.004
    if R>.12: return ops,False
    keep=np.zeros(ops.shape[0],np.bool_)
    for i in range(ops.shape[0]):
        o=ops[i];t=int(o[0]);op=int(o[1]);k=True
        if t==NOISE or t==RIDGE:
            if o[25]>0:
                q=math.sqrt((c[0]-o[26])**2+(c[1]-o[27])**2+(c[2]-o[28])**2)-R;k=q<max(o[29],max(o[30],o[31]))
        elif t!=REF and t!=PLANE and op!=INTER and o[25]>0 and o[23]<1.5:
            lb=math.sqrt((c[0]-o[26])**2+(c[1]-o[27])**2+(c[2]-o[28])**2)-o[25]-R
            k=lb<BAND/min(1.0,max(o[16],.02) if o[23]<.5 else max(o[22],.02))*(1 if o[23]>0 else 1)+(3*o[2] if op==EMB else o[2])
        keep[i]=k
    return ops[keep],True
@njit(cache=True,fastmath=True,parallel=True)
def field(ops,blend,P):
    n=P.shape[0];D=np.empty(n,np.float32);I=np.empty(n,np.int16)
    nb=(n+CH-1)//CH
    for q in prange(nb):
        e=min(n,(q+1)*CH);sub,cut=_sub(ops,P,q*CH,e)
        tmp=np.empty(blend.shape[0])
        for i in range(q*CH,e):
            a,b=scene(sub,blend,P[i,0],P[i,1],P[i,2],tmp)
            if cut and a>BAND:a=BAND
            D[i]=a;I[i]=b
    return D,I

@njit(cache=True,fastmath=True,parallel=True)
def grad(ops,blend,P,e):
    n=P.shape[0];G=np.empty((n,3))
    nb=(n+CH-1)//CH
    for q in prange(nb):
        en=min(n,(q+1)*CH);sub,cut=_sub(ops,P,q*CH,en)
        tmp=np.empty(blend.shape[0])
        for i in range(q*CH,en):
            x=P[i,0];y=P[i,1];z=P[i,2]
            a=scene(sub,blend,x+e,y-e,z-e,tmp)[0];b=scene(sub,blend,x-e,y-e,z+e,tmp)[0]
            c=scene(sub,blend,x-e,y+e,z-e,tmp)[0];d=scene(sub,blend,x+e,y+e,z+e,tmp)[0]
            gx=a-b-c+d;gy=-a-b+c+d;gz=-a+b-c+d
            l=math.sqrt(gx*gx+gy*gy+gz*gz)+1e-12
            G[i,0]=gx/l;G[i,1]=gy/l;G[i,2]=gz/l
    return G

@njit(cache=True,fastmath=True,parallel=True)
def march(ops,blend,O,Dd,tmax):
    n=O.shape[0];T=np.empty(n)
    nb=(n+1023)//1024
    for q in prange(nb):
        tmp=np.empty(blend.shape[0])
        for i in range(q*1024,min(n,(q+1)*1024)):
            t=0.0;hit=False
            for s in range(160):
                d=scene(ops,blend,O[i,0]+t*Dd[i,0],O[i,1]+t*Dd[i,1],O[i,2]+t*Dd[i,2],tmp)[0]
                if d<0.0004: hit=True;break
                t+=d*0.8
                if t>tmax:break
            T[i]=t if hit else -1
    return T

@njit(cache=True,fastmath=True)
def _tri(G,o,h,x,y,z):
    x=(x-o[0])/h;y=(y-o[1])/h;z=(z-o[2])/h
    if x<0 or y<0 or z<0 or x>=G.shape[0]-1 or y>=G.shape[1]-1 or z>=G.shape[2]-1: return 0.3
    i=int(x);j=int(y);k=int(z);u=x-i;v=y-j;w=z-k
    a=G[i,j,k]*(1-u)+G[i+1,j,k]*u;b=G[i,j+1,k]*(1-u)+G[i+1,j+1,k]*u
    c=G[i,j,k+1]*(1-u)+G[i+1,j,k+1]*u;d=G[i,j+1,k+1]*(1-u)+G[i+1,j+1,k+1]*u
    return (a*(1-v)+b*v)*(1-w)+(c*(1-v)+d*v)*w

@njit(cache=True,fastmath=True,parallel=True)
def ao(G,o,h,P,N,dirs,dist):
    """hemispherical occlusion (0 open, 1 closed) on a coarse distance grid"""
    n=P.shape[0];A=np.empty(n)
    for i in prange(n):
        occ=0.0;tw=0.0
        for q in range(dirs.shape[0]):
            dx=dirs[q,0];dy=dirs[q,1];dz=dirs[q,2]
            c=dx*N[i,0]+dy*N[i,1]+dz*N[i,2]
            if c<0: dx=-dx;dy=-dy;dz=-dz;c=-c
            w=c*(1.0+0.35*dy)
            t=0.012;v=1.0
            while t<dist:
                d=_tri(G,o,h,P[i,0]+N[i,0]*0.006+dx*t,P[i,1]+N[i,1]*0.006+dy*t,P[i,2]+N[i,2]*0.006+dz*t)
                r=0.5+d/(0.35*t)
                if r<v:v=r
                if v<=0: v=0.0;break
                t+=max(d,0.012)
            occ+=w*(1-min(v,1.0));tw+=w
        A[i]=occ/tw
    return A

# ------------------------------------------------------------------ builder
def rot(ax=0,ay=0,az=0):
    ax,ay,az=np.radians([ax,ay,az]);cx,sx,cy,sy,cz,sz=np.cos(ax),np.sin(ax),np.cos(ay),np.sin(ay),np.cos(az),np.sin(az)
    X=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);Y=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]);Z=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    return Z@Y@X
def axis(d,up=None):
    """matrix whose Y column is d (and Z close to `up`)"""
    d=np.asarray(d,float);d=d/np.linalg.norm(d)
    u=np.array([0,0,1.]) if up is None else np.asarray(up,float)
    if abs(u@d)>.97:u=np.array([1.,0,0])
    x=np.cross(d,u);x/=np.linalg.norm(x);z=np.cross(x,d)
    return np.stack([x,d,z],1)

class Model:
    def __init__(s): s.ops=[];s.parts=[];s.blend=[];s.xf=None;s.cur=0;s.dk=.01
    def part(s,name,blend=.004,k=.01):
        if name in s.parts: s.cur=s.parts.index(name)
        else: s.parts.append(name);s.blend.append(blend);s.cur=len(s.parts)-1
        s.dk=k
        return s
    def _add(s,t,op,k,c,R,scale,par,rad,h=0,raw=None):
        c=np.asarray(c,float);R=np.eye(3) if R is None else np.asarray(R,float);scale=np.ones(3)*scale
        ds=float(scale.min())
        if s.xf is not None:                      # local frame -> world (origin, uniform scale, rotation)
            o,sc,Q=s.xf; c=o+sc*(Q@c);R=Q@R;scale=scale*sc;ds*=sc;rad*=1
            k=k*sc;h=h*sc
        o_=np.zeros(NF);o_[0]=t;o_[1]=op;o_[2]=k;o_[3]=s.cur
        o_[4:13]=(np.diag(1/scale)@R.T).ravel();o_[13:16]=c;o_[16]=ds
        o_[17:17+len(par)]=par;o_[24]=h
        o_[25]=rad*float(scale.max());o_[26:29]=c
        if raw is not None:
            for a,b in raw.items():o_[a]=b
        s.ops.append(o_);return s
    def ell(s,c,r,R=None,op=UNION,k=None,h=0):
        r=np.ones(3)*r;return s._add(ELL,op,s.dk if k is None else k,c,R,1,list(r),r.max(),h)
    def cone(s,a,b,r1,r2=None,op=UNION,k=None,h=0,flat=None,up=None):
        """round cone a->b. flat=(sx,sz) squash around axis; up = local Z direction"""
        a=np.asarray(a,float);b=np.asarray(b,float);r2=r1 if r2 is None else r2;L=np.linalg.norm(b-a)
        R=axis(b-a,up) if L>1e-6 else np.eye(3)
        sc=np.array([1,1,1.]) if flat is None else np.array([flat[0],1,flat[1]])
        s._add(CONE,op,s.dk if k is None else k,a,R,sc,[L,r1,r2],0,h)
        o=s.ops[-1];m=(a+b)/2
        if s.xf is not None: m=s.xf[0]+s.xf[1]*(s.xf[2]@m)
        o[26:29]=m;o[25]=(L/2+max(r1,r2)*max(1,sc.max()))*(s.xf[1] if s.xf is not None else 1)
        return s
    def box(s,c,h3,r=.005,R=None,op=UNION,k=None,h=0):
        h3=np.asarray(h3,float);return s._add(BOX,op,s.dk if k is None else k,c,R,1,list(h3)+[min(r,h3.min())],float(np.linalg.norm(h3)),h)
    def torus(s,c,R0,r,R=None,scale=1,op=UNION,k=None,h=0):
        return s._add(TORUS,op,s.dk if k is None else k,c,R,scale,[R0,r],R0+r,h)
    def cyl(s,c,r,hh,rd=.004,R=None,scale=1,op=UNION,k=None,h=0):
        return s._add(CYL,op,s.dk if k is None else k,c,R,scale,[r,hh,rd],math.hypot(r,hh),h)
    def plane(s,c,n,op=INTER,k=None):
        """keeps the side opposite to n (d = (p-c).n)"""
        return s._add(PLANE,op,s.dk if k is None else k,c,axis(n),1,[],0)
    def ref(s,name,off=0,op=UNION,k=0):
        q=s.xf;s.xf=None;s._add(REF,op,k,(0,0,0),None,1,[s.parts.index(name),off],0);s.xf=q;return s
    def noise(s,amp,size,c=None,rad=None,R=None,ridge=False,seed=0):
        """size = feature size (3), optional ellipsoidal mask"""
        s._add(RIDGE if ridge else NOISE,ADD,0,(0,0,0) if c is None else c,R,np.ones(3)*size,[amp],0,raw={16:1,20:seed*7.31,21:seed*3.17,22:seed*5.71})
        o=s.ops[-1];o[17]=amp*(s.xf[1] if s.xf is not None else 1)
        if rad is not None:
            rad=np.ones(3)*rad*(s.xf[1] if s.xf is not None else 1);o[25]=1;o[29:32]=rad
        else:o[25]=0
        return s
    def chain(s,pts,rs,op=UNION,k=None,h=0,flat=None,up=None,n=None):
        """smooth tapered curve through pts (Catmull-Rom, n samples)"""
        pts=np.asarray(pts,float);rs=np.asarray(rs,float)*np.ones(len(pts))
        if n:
            q=np.linspace(0,len(pts)-1,n);from scipy.interpolate import CubicSpline,PchipInterpolator
            i=np.arange(len(pts));pts=CubicSpline(i,pts)(q) if len(pts)>2 else np.stack([np.interp(q,i,pts[:,a]) for a in range(3)],1)
            rs=PchipInterpolator(i,rs)(q)
        q0=len(s.ops)
        for a,b,r1,r2 in zip(pts[:-1],pts[1:],rs[:-1],rs[1:]):s.cone(a,b,r1,r2,op,k,h,flat,up)
        for o in s.ops[q0:]:o[23]=1;o[22]=1 if flat is None else min(1,min(flat))
        s.ops[-1][23]=2
        return s
    def mirror(s,fn):
        fn(1);fn(-1);return s
    def build(s): 
        s.O=np.array(s.ops);s.B=np.array(s.blend,float);return s
    def _ord(s,P):
        q=np.floor(P/.032).astype(np.int64);return np.argsort((q[:,0]+500)*1000003+(q[:,1]+500)*1009+(q[:,2]+500),kind='stable')
    def f(s,P):
        P=np.ascontiguousarray(P,dtype=np.float64);o=s._ord(P);d,i=field(s.O,s.B,P[o]);D=np.empty_like(d);I=np.empty_like(i);D[o]=d;I[o]=i;return D,I
    def g(s,P,e=.002):
        P=np.ascontiguousarray(P,dtype=np.float64);o=s._ord(P);d=grad(s.O,s.B,P[o],e);D=np.empty_like(d);D[o]=d;return D
