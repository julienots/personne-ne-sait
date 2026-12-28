import numpy as np
def perlin(X,Z,f,seed):
    r=np.random.default_rng(seed);a=r.uniform(0,2*np.pi,(256,256));gx,gz=np.cos(a),np.sin(a);x=X*f+50.3;z=Z*f+50.7;i=np.floor(x).astype(int);j=np.floor(z).astype(int);u=x-i;v=z-j
    d=lambda di,dj:gx[(j+dj)%256,(i+di)%256]*(u-di)+gz[(j+dj)%256,(i+di)%256]*(v-dj)
    s=u*u*u*(u*(u*6-15)+10);t=v*v*v*(v*(v*6-15)+10);return ((d(0,0)*(1-s)+d(1,0)*s)*(1-t)+(d(0,1)*(1-s)+d(1,1)*s)*t)*1.55
def fbm(X,Z,f,o,seed,g=.5): return sum(perlin(X,Z,f*2**k,seed+k)*g**k for k in range(o))
def ridge(X,Z,f,o,seed,g=.5):
    s=0;w=1
    for k in range(o): n=(1-np.abs(perlin(X,Z,f*2**k,seed+k)))**2;s=s+n*w*g**k;w=np.clip(n*1.4,0,1)
    return s
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
