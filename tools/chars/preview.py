"""fast ray-marched previews of a character SDF (no meshing)"""
import numpy as np
from sdf import *
from PIL import Image
def view(ch,center,w,h,res,yaw=0,pitch=0,persp=None):
    m=ch.m;a,b=np.radians([yaw,pitch])
    f=-np.array([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)]);r=np.array([np.cos(a),0,-np.sin(a)]);u=np.cross(r,f)
    W=int(w*res);Hh=int(h*res)
    X,Y=np.meshgrid((np.arange(W)+.5)/res-w/2,h/2-(np.arange(Hh)+.5)/res)
    L=2.0
    if persp: # camera at distance persp
        D=(X[...,None]*r+Y[...,None]*u+f*persp).reshape(-1,3);D/=np.linalg.norm(D,axis=1)[:,None]
        O=np.repeat((np.asarray(center,float)-f*persp)[None],len(D),0);L=persp*2
    else:
        O=(np.asarray(center,float)-f*1.0+X[...,None]*r+Y[...,None]*u).reshape(-1,3);D=np.repeat(f[None],len(O),0)
    T=march(m.O,m.B,O,D,L);ok=T>0
    img=np.ones((len(O),3))*np.array([.16,.24,.25])
    P=O[ok]+D[ok]*T[ok][:,None];N=m.g(P,.0012);_,I=m.f(P)
    C=ch.paint(P,I,N,aa=.5/res)
    lin=np.clip(C,0,1)**2.2
    k=np.array([.45,.65,.6]);k/=np.linalg.norm(k);k=k[0]*r+k[1]*u-k[2]*f
    rim=-.8*r+.35*u+.55*f;rim/=np.linalg.norm(rim)
    dif=np.clip(N@k,0,1)[:,None];hem=(.5+.5*N[:,1])[:,None]
    sh=dif*np.array([1.0,.93,.82])*1.05+hem*np.array([.34,.42,.46])+.12+np.clip(N@rim,0,1)[:,None]*np.array([.2,.5,.45])*.7
    img[ok]=np.clip(lin*sh,0,1)**(1/2.2)
    return img.reshape(Hh,W,3)
def save(ims,path):
    h=max(i.shape[0] for i in ims);ims=[np.pad(i,((0,h-i.shape[0]),(0,0),(0,0))) for i in ims]
    Image.fromarray((np.clip(np.concatenate(ims,1),0,1)*255).astype(np.uint8)).save(path)
