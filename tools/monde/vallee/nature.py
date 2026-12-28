"""Espèces instanciées (3 niveaux de détail) + semis. Repère three.js direct. python nature.py"""
import numpy as np,math,json,os,sys
from carte import *
from terrain_bruit import fbm,ss
hx=lambda h:np.array([int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])**2.2
HERBE,ROCHE,ECORCE,NEIGE,BOIS=10,11,13,16,9
class G:
    """maillage : p,n,c (linéaire),vent,ao,couche ; triangles"""
    def __init__(s): s.v=[];s.t=[];s.k=0
    def add(s,p,n,c,w,ao,lay,tri):
        m=len(p);n=np.asarray(n,float);n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9);c=np.broadcast_to(c,(m,3));w=np.broadcast_to(w,(m,));ao=np.broadcast_to(ao,(m,))
        s.v.append(np.c_[p,n,c,w,ao,np.full(m,lay)]);s.t.append(np.asarray(tri)+s.k);s.k+=m
    def data(s): return np.concatenate(s.v),np.concatenate(s.t)
def tube(g,pts,rs,m,c,lay=ECORCE,w=0,ao=1,bout=True,flute=0,seed=0):
    pts=np.array(pts,float);N=len(pts);rs=np.broadcast_to(rs,(N,));w=np.broadcast_to(w,(N,));ao=np.broadcast_to(ao,(N,));T=np.gradient(pts,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T,[0,0,1.]) ;u=np.where(np.linalg.norm(u,axis=1,keepdims=True)<.2,np.cross(T,[1.,0,0]),u);u/=np.linalg.norm(u,axis=1,keepdims=True);v=np.cross(T,u)
    a=np.arange(m)*2*np.pi/m;R=1+flute*np.cos(a*3+seed);d=u[:,None]*np.cos(a)[None,:,None]+v[:,None]*np.sin(a)[None,:,None];p=pts[:,None]+d*(rs[:,None]*np.where(np.arange(N)[:,None]<2,R[None],1))[...,None]
    c=np.asarray(c);c=np.broadcast_to(c,(N,3)) if c.ndim<2 else c;tri=[]
    for i in range(N-1):
        for j in range(m): q=(j+1)%m;A,B,C,D=i*m+j,i*m+q,(i+1)*m+j,(i+1)*m+q;tri+=[[A,C,B],[B,C,D]]
    P=p.reshape(-1,3);Q=d.reshape(-1,3)
    if bout: P=np.r_[P,pts[-1:]];Q=np.r_[Q,T[-1:]];b=(N-1)*m;tri+=[[b+j,N*m,b+(j+1)%m] for j in range(m)]
    k=lambda x:np.r_[np.repeat(x,m,0),x[-1:]] if bout else np.repeat(x,m,0)
    # sens des faces vérifié par la normale sortante
    tri=np.array(tri);f=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]);s=(f*Q[tri].sum(1)).sum(1)<0;tri[s]=tri[s][:,::-1]
    g.add(P,Q,k(c),k(w),k(ao),lay,tri)
def rameau(g,b,yaw,L,W,dr,c0,c1,w0,w1,ns,rnd,lev=.12,ao0=.35):
    """branche de sapin : nappe en toit, bord denté, qui ploie. dr : chute au bout"""
    d=np.array([math.sin(yaw),0,math.cos(yaw)]);s=np.array([d[2],0,-d[0]]);P=[];C=[];Wn=[];A=[];N=[];T=[]
    prof=[.34,1,.80,.42,0] if ns==4 else [.55,1,0] if ns==2 else [.5,1,.6,0]
    for i in range(ns+1):
        t=i/ns;y=L*lev*math.sin(t*2.2)-dr*t**1.8;c=np.array(b)+d*L*t+[0,y,0];hw=W*prof[i]*(1+.25*rnd.uniform(-1,1));col=c0*(1-t)+c1*t;wv=w0+(w1-w0)*t**1.4;ao=ao0+(1-ao0)*t**.7
        if i==ns: P.append(c);C.append(col*1.1);Wn.append(wv);A.append(1);N.append(d*.8+[0,.55,0]);continue
        back=d*L*(.10 if i%2 else -.02)
        for q in(-1,0,1): P.append(c+s*hw*q+(back if q else 0)-np.array([0,abs(q)*hw*.55,0]));C.append(col*(1.18 if q else .8));Wn.append(wv);A.append(ao*(1 if q else .85));N.append(d*(.35+.3*t)+s*q*.55+np.array([0,.8,0]))
    for i in range(ns-1):
        a=i*3;T+=[[a,a+3,a+1],[a+1,a+3,a+4],[a+1,a+4,a+2],[a+2,a+4,a+5]]
    a=(ns-1)*3;T+=[[a,a+3,a+1],[a+1,a+3,a+2]];g.add(np.array(P),np.array(N),np.array(C),np.array(Wn),np.array(A),HERBE,T)
def jupe(g,y,r,hh,n,c0,c1,w0,w1,rnd,dents=.24,rings=2,cx=0,cz=0,ao0=.3):
    """étage : cône à bord denté et retombant"""
    P=[[cx,y+hh,cz]];N=[[0,1,0]];C=[c0*.9];Wn=[w0];A=[ao0+.2];T=[];m=n*2;ph=rnd.uniform(0,6.28);am=[rnd.uniform(-.5,.5) for _ in range(m)]
    for k in range(1,rings+1):
        t=k/rings
        for j in range(m):
            a=ph+j*2*np.pi/m;f=(1+dents*(1 if j%2 else -1)*(t**2)+am[j]*.16*t);R=r*t*f;yy=y+hh*(1-t)**1.0*(1)-(.16*r*(t**2)*(1.5 if j%2 else .4))-am[j]*.08*r;P.append([cx+math.cos(a)*R,yy,cz+math.sin(a)*R]);N.append([math.cos(a)*.9,.75,math.sin(a)*.9]);tt=t*(1 if j%2 else .6);C.append(c0*(1-tt)+c1*tt);Wn.append(w0+(w1-w0)*t);A.append(ao0+(1-ao0)*t*(1 if j%2 else .72))
    for j in range(m): T.append([0,1+(j+1)%m,1+j])
    for k in range(rings-1):
        for j in range(m): a,b=1+k*m+j,1+k*m+(j+1)%m;T+=[[a,b,a+m],[b,b+m,a+m]]
    g.add(np.array(P),np.array(N),np.array(C),np.array(Wn),np.array(A),HERBE,T)
def fronde(g,b,yaw,L,W,dr,c0,c1,w0,w1,ns,rnd,cy,Rm,lev=.10,ao0=.22):
    """palme de sapin : nervure qui ploie, dents fines de chaque côté ; normales en bulle (aucune facette). (cy,Rm) : centre et rayon de la bulle"""
    d=np.array([math.sin(yaw),0,math.cos(yaw)]);s=np.array([d[2],0,-d[0]]);b=np.array(b,float);k=np.arange(ns+1)/ns;cv=rnd.uniform(-.16,.16)
    sp=b+d*(L*k)[:,None]+s*(cv*L*k**2)[:,None];sp[:,1]+=L*lev*np.sin(k*2.3)-dr*k**1.7;P=[*sp];K=[*k];S=[0.]*(ns+1);T=[]
    for q in(-1,1):
        for i in range(ns):
            t=(i+.5)/ns;w=W*(.42+1.15*math.sin(min(1,t*1.25+.12)*math.pi*.92)**.8*(1-t*.45))*rnd.uniform(.78,1.18);tt=min(1,t+.55/ns+.16);e=b+d*L*tt+s*(q*w+cv*L*tt**2);e[1]+=L*lev*math.sin(tt*2.3)-dr*tt**1.7-w*rnd.uniform(.34,.58);T.append([i,len(P),i+1] if q<0 else [i,i+1,len(P)]);P.append(e);K.append(tt);S.append(.8)
    e=sp[-1]+d*L*.11-[0,dr*.16,0];T.append([ns-1,ns,len(P)]);P.append(e);K.append(1.);S.append(.6)
    P=np.array(P);K=np.array(K);S=np.array(S);u=np.clip(K*.55+S*.45,0,1)[:,None];C=c0*(1-u)+c1*u;N=(P-[0,cy,0])/Rm;N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6);N=N+[0,.42,0]
    g.add(P,N,C,w0+(w1-w0)*K**1.3,ao0+(1-ao0)*np.clip(K**.8*.8+S*.22,0,1),HERBE,T)
def feuille(g,c,n,sz,cx,cl,w,rnd,q=2,ctr=None,ao=1.,cour=.24,asp=1.,cen=None):
    """rosette de feuillage bombée, bord dentelé ; les normales suivent la rondeur de la grappe, pas la nappe"""
    n=n/np.linalg.norm(n);u=np.cross(n,[0,1,0.05]);u/=np.linalg.norm(u);v=np.cross(u,n);a=rnd.uniform(0,6.28);u,v=u*math.cos(a)+v*math.sin(a),v*math.cos(a)-u*math.sin(a);m={2:6,1:6,3:8}[q];P=[c+n*sz*cour*.4];C=[cx*.78+cl*.14];T=[];A=[ao*.74];f=lambda p:n if cen is None else ((p-cen[0])/cen[1])/max(1e-6,np.linalg.norm((p-cen[0])/cen[1]))
    lo=.58 if q!=1 else .78;cx=cx*(tn:=rnd.uniform(.86,1.14));cl=cl*tn
    for j in range(m):
        t=(j+rnd.uniform(-.18,.18))*2*np.pi/m;r=sz*(1.04 if j%2 else lo)*rnd.uniform(.86,1.12);P.append(c+(u*math.cos(t)*asp+v*math.sin(t))*r-n*sz*cour*(r/sz)**2*.95);k=.75 if j%2 else .30;C.append(cx*(1-k)+cl*k);A.append(ao*(1. if j%2 else .84));T.append([0,1+j,1+(j+1)%m])
    P=np.array(P);N=np.array([f(p)+((p-ctr)/max(1e-6,np.linalg.norm(p-ctr))*.55 if ctr is not None else 0)+[0,.12,0] for p in P]);T=np.array(T);fa=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])@n;T[fa<0]=T[fa<0][:,::-1];g.add(P,N,np.array(C),w,np.array(A),HERBE,T)
def feuilles(g,c,r,k,L,W,cx,cl,rnd,ctr,w=(.3,.8),bas=-.75):
    """grappe : k feuilles en losange plié, en désordre, qui débordent d'une bulle ; normales de la bulle (douces)"""
    c=np.array(c,float);r=np.array(r,float);i=np.arange(k);y=1-(i+.5)/k*(1-bas);h=np.sqrt(np.maximum(0,1-y*y));a=i*2.39996+rnd.uniform(-.25,.25,k);n=np.c_[np.cos(a)*h,y,np.sin(a)*h];p=c+n*r*rnd.uniform(.72,1.06,k)[:,None]
    f=n/r+rnd.normal(0,.38,(k,3));f/=np.linalg.norm(f,axis=1,keepdims=True);d=rnd.normal(0,1,(k,3))+[0,-.55,0]+n*.55;d-=f*(d*f).sum(1,keepdims=True)*.8;d/=np.linalg.norm(d,axis=1,keepdims=True);s=np.cross(d,f);s/=np.linalg.norm(s,axis=1,keepdims=True);q=rnd.uniform(.7,1.3,k)[:,None];l=L*q;b=W*q*.5
    P=np.stack([p-d*l*.45,p+s*b-f*b*.35-d*l*.05,p+d*l*.55-f*l*.12,p-s*b-f*b*.35-d*l*.05],1);N=(P-c)/r;N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-6);e=P-ctr;N=N+.55*e/np.maximum(np.linalg.norm(e,axis=2,keepdims=True),1e-6)+[0,.12,0]
    lu=.5+.5*n[:,1];t=rnd.uniform(.82,1.16,k)*(.66+.44*lu);pr=np.clip((np.linalg.norm((p-c)/r,axis=1)-.70)/.36,0,1);m=np.array([.18,.5,.85,.5])[None,:]+(pr[:,None]-.5)*.3;C=(cx*(1-m[...,None])+cl*m[...,None])*t[:,None,None];ao=(.40+.60*lu)[:,None]*(np.array([.72,.9,1.,.9])[None]*(.70+.30*pr[:,None]))
    o=np.arange(k)[:,None]*4;T=np.concatenate([o+[0,1,2],o+[0,2,3]]);g.add(P.reshape(-1,3),N.reshape(-1,3),C.reshape(-1,3),np.repeat(w[0]+(w[1]-w[0])*rnd.random(k),4),np.clip(ao,0,1).ravel(),HERBE,T)
def masse(g,c,r,k,sz,cx,cl,rnd,q=2,ctr=None,w=(.3,.8),bas=-.45,gold=0):
    c=np.array(c,float);r=np.array(r,float);ctr=c if ctr is None else np.array(ctr,float)
    for i in range(k):
        y=1-(i+.5)/k*(1-bas);h=math.sqrt(max(0,1-y*y));a=i*2.39996+gold;n=np.array([math.cos(a)*h,y,math.sin(a)*h]);p=c+n*r*rnd.uniform(.74,1.10);l=.5+.5*n[1];feuille(g,p,n/r+rnd.normal(0,.42 if q==2 else .22,3),sz*rnd.uniform(.72,1.22),cx*(.66+.44*l),cl*(.62+.5*l),w[0]+(w[1]-w[0])*rnd.random(),rnd,q,ctr,.42+.58*l,cen=(c,r))
def coeur(g,c,r,col,w=.3,n=6,m=3):
    """noyau rond et sombre : on ne voit pas à travers, sans arêtes"""
    la=np.linspace(0,np.pi,m+2)[1:-1];P=[[0,1,0]];
    for i,t in enumerate(la): P+=[[math.sin(t)*math.cos(a)*(1+.06*math.sin(a*3+i)),math.cos(t),math.sin(t)*math.sin(a)*(1+.06*math.cos(a*2+i))] for a in np.arange(n)*2*np.pi/n+i*.5*2*np.pi/n]
    P+=[[0,-1,0]];P=np.array(P);T=[];z=len(P)-1
    for j in range(n):
        q=(j+1)%n;T.append([0,1+q,1+j]);T.append([1+(m-1)*n+j,1+(m-1)*n+q,z])
        for i in range(m-1): a,b=1+i*n+j,1+i*n+q;T+=[[a,b,a+n],[b,b+n,a+n]]
    g.add(np.array(c)+P*np.array(r),P,col,w,.30+.32*(P[:,1]+1)/2,HERBE,T)
E_={}
def espece(f): E_[f.__name__]=f;return f
def sapin(h,r,etages,c0,c1,tr,seed,nu=.10,dens=1.,penche=0):
    """étages de palmes retombantes, silhouette irrégulière (branches cassées, plus longues, inégales)"""
    c0,c1=hx(c0),hx(c1);out=[]
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(seed);yb=h*nu;cou=lambda t:r*((1-t)**.92*(1+.09*math.sin(t*17+seed))+.05)
        if lod<2:
            m=7 if lod==0 else 4;ys=np.array([-.5,.35,h*.2,h*.55,h*.96]) if lod==0 else np.array([-.5,h*.4,h*.9]);tube(g,[[0,y,0] for y in ys],[tr*1.55,tr*1.05,tr*.8,tr*.45,tr*.10] if lod==0 else [tr*1.4,tr*.7,tr*.15],m,hx('#5b4334'),flute=.18,w=[0,0,.05,.2,.4] if lod==0 else 0,ao=[.5,.7,.5,.35,.6] if lod==0 else .6)
        n=(etages,max(5,int(round(etages*.66))),5)[lod]
        for i in range(n):
            t=i/n;y=yb+(h-yb)*t**.94;R=cou(t);pas=(h-yb)/n;w0,w1=.05+.35*t,.18+.55*t;cy=y-R*.75-pas*.4;Rm=R
            if lod==2: jupe(g,y-pas*.12,R*1.02,pas*1.75,(8,7,6,5,4)[i],c0*.9+c1*.1,c0*.35+c1*.62,w0,w1,rnd,dents=.24,rings=1,ao0=.35);continue
            jupe(g,y+pas*.18,R*(.36 if lod==0 else .50),pas*1.35,4 if lod==0 else 3,c0*.55,c0*.8,w0,w0*1.2,rnd,dents=.12,rings=1,ao0=.10)      # ombre intérieure
            nb=max(4,int(round((11.5-6.*t)*dens))) if lod==0 else max(4,int(round((7.4-4.*t)*dens)));ph=rnd.uniform(0,6.28)
            for j in range(nb):
                a=ph+(j+rnd.uniform(-.22,.22))*2*np.pi/nb;L=R*rnd.uniform(.80,1.16)*(.72 if rnd.random()<.08 else 1.);ba=y+pas*rnd.uniform(.05,.75);fronde(g,[math.sin(a)*tr*.3,ba,math.cos(a)*tr*.3],a,L,L*(.17 if lod==0 else .27)+.07,L*rnd.uniform(.30,.46),c0*rnd.uniform(.82,1.02),c1*rnd.uniform(.86,1.18),w0,min(1,w1*1.1),(9 if R>r*.6 else 8 if R>r*.33 else 6) if lod==0 else (4 if R>r*.33 else 3),rnd,cy,Rm)
        if lod<2:   # flèche
            for j in range(3): a=j*2.09+.4;fronde(g,[0,h*.93,0],a,r*.13,r*.05,-h*.035,c0,c1,.4,.8,3,rnd,h*.9,r*.15)
        out.append(g.data())
    return out
@espece
def sapin_a(): return dict(lods=sapin(11.5,2.9,9,'#26392d','#667a56',.24,3,nu=.14),h=11.5,r=.3,climb=1)
@espece
def sapin_b(): return dict(lods=sapin(8.2,1.85,9,'#263d37','#648570',.17,8,nu=.11,dens=.9),h=8.2,r=.22,climb=1)
@espece
def sapin_geant(): return dict(lods=sapin(18.5,4.5,10,'#1f332c','#58735a',.46,5,nu=.17,dens=1.),h=18.5,r=.5,climb=1)
def feuillu(seed,tronc,rays,masses,cx,cl,bark,sz,coupe=1,larg=.6):
    """tronc : points ; masses : [(centre,rayon,nb nappes)]"""
    cx,cl=hx(cx),hx(cl);out=[];tr=np.array(tronc,float);ctr=np.mean([m[0] for m in masses],0)
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(seed)
        if lod<2:
            q=np.arange(len(tr)) if lod==0 else np.r_[0:len(tr):2];col=bark(len(q),lod);tube(g,tr[q],np.array(rays)[q],7 if lod==0 else 4,col,w=np.linspace(0,.25,len(q)),ao=np.linspace(.75,.5,len(q)),flute=.12)
            for c,r,k in masses:
                j=np.argmin(np.abs(tr[:,1]-(c[1]-r[1]*1.1))) if len(tr)>2 else 0;c=np.array(c);a=tr[j];mid=(a+c)/2+[0,-.25*np.linalg.norm(c-a)*.4,0]
                if lod==0 and np.linalg.norm(c-a)>.5: tube(g,[a,mid,c],[rays[j]*.6,rays[j]*.4,rays[j]*.18],5,bark(3,0),w=[.15,.2,.3],ao=.5)
        for c,r,k in masses:
            if lod==2:
                if c==masses[1][0]: tube(g,[tr[0],tr[3],masses[0][0]],[rays[0]*1.1,rays[3]*1.15,rays[-1]],3,bark(3,0),w=[0,.1,.2],ao=.7,bout=False)
                if c==masses[-1][0] and len(masses)>4: continue
                coeur(g,c,np.array(r)*1.14,cx*.5+cl*.42,.4,5,1 if c!=masses[0][0] else 2);continue
            coeur(g,c,np.array(r)*(.76 if lod==0 else .86),cx*.5 if lod==0 else cx*.6,.3,7 if lod==0 else 5,2)
            if lod==0: feuilles(g,c,r,int(k*7.4),sz*1.12,sz*1.12*larg,cx,cl,rnd,ctr)
            else: masse(g,c,r,max(4,int(k*.46)),sz*1.25,cx,cl,rnd,1,ctr)
        out.append(g.data())
    return out
@espece
def bouleau():
    bk=lambda n,l:np.array([hx('#e4dfd2') if (i%2==0) else hx('#8d877c') for i in range(n)])
    T=[[0,-.5,0],[.02,.3,0],[.06,.9,.03],[.10,1.5,.05],[.08,2.3,.02],[-.02,3.1,-.04],[-.08,4.,-.02],[0,5.2,.05],[.06,6.6,.08]]
    return dict(lods=feuillu(11,T,[.24,.17,.15,.14,.13,.11,.09,.065,.03],[((0,7.1,.1),(1.25,1.75,1.25),28),((.85,5.5,.5),(1.15,1.25,1.15),19),((-.85,5.2,-.45),(1.2,1.3,1.1),19),((-.3,4.3,.95),(.95,.95,.95),12),((.35,5.6,-.95),(1.,1.15,1.),13)],'#56682f','#a3a852',bk,.52),h=8.6,r=.2,climb=1)
@espece
def pin_tordu():
    bk=lambda n,l:np.tile(hx('#7a5240'),(n,1))*np.linspace(.8,1.15,n)[:,None]
    T=[[0,-.5,0],[.05,.4,0],[.35,1.1,.1],[.75,1.7,.05],[.85,2.4,-.2],[.55,3.1,-.35],[.3,3.8,-.2],[.35,4.4,0]]
    return dict(lods=feuillu(23,T,[.36,.27,.23,.20,.17,.14,.10,.05],[((.4,4.7,0),(1.35,.55,1.3),22),((1.9,3.3,.2),(1.15,.45,1.05),17),((-.9,3.5,-.5),(1.1,.45,1.),16),((.6,3.7,1.35),(.95,.42,.95),14),((1.2,4.1,-1.3),(.9,.4,.85),12)],'#2c3f34','#77896a',bk,.52,larg=.36),h=5.3,r=.28,climb=1)
def buis(seed,ms,cx,cl,sz,baies=None):
    cx,cl=hx(cx),hx(cl);out=[]
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(seed);ctr=np.array([0,.2,0])
        for c,r,k in ms:
            if lod==2:
                if (c,r,k) in ms[:2]: coeur(g,c,np.array(r)*1.15,cx*.55+cl*.4,.4,5,1)
                continue
            coeur(g,c,np.array(r)*(.84 if lod==0 else .95),cx*.5 if lod==0 else cx*.8,.25,7 if lod==0 else 5,2)
            if lod==0: feuilles(g,c,r,int(k*6),sz*1.05,sz*.62,cx,cl,rnd,ctr,bas=-.1)
            else: masse(g,c,r,max(3,int(k*.34)),sz*1.45,cx,cl,rnd,1,ctr,bas=.05)
        if lod==0 and baies:
            for i in range(16):
                c,r,k=ms[i%len(ms)];a=rnd.uniform(0,6.28);y=rnd.uniform(.2,.95);h_=math.sqrt(1-y*y);p=np.array(c)+np.array([math.cos(a)*h_,y,math.sin(a)*h_])*np.array(r)*1.12;q=.045;P=p+np.array([[0,q,0],[q,0,0],[0,0,q],[-q,0,0],[0,0,-q]]);g.add(P,P-p+[0,.02,0],hx(baies),.5,1,8,[[0,2,1],[0,3,2],[0,4,3],[0,1,4]])
        out.append(g.data())
    return out
@espece
def buisson_a(): return dict(lods=buis(31,[((0,.55,0),(.85,.75,.8),22),((.7,.35,.3),(.6,.5,.55),12),((-.55,.35,.45),(.6,.5,.6),12)],'#3c5230','#7c8a50',.42),h=1.35,r=0,climb=0)
@espece
def buisson_b(): return dict(lods=buis(37,[((0,.4,0),(.7,.55,.7),20),((-.6,.28,-.2),(.5,.4,.5),12)],'#4b4a2a','#a5743a',.34,'#c23a32'),h=1.0,r=0,climb=0)
@espece
def fougere():
    out=[]
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(41);n=(11,6,3)[lod]
        for i in range(n):
            a=i*2*np.pi/n+rnd.uniform(-.2,.2);L=rnd.uniform(.75,1.05);rameau(g,[0,.05,0],a,L,.17 if lod==0 else .24,L*.55,hx('#354c2a'),hx('#7f9450'),.1,.9,(4,2,2)[lod],rnd,lev=.95,ao0=.4)
        out.append(g.data())
    return dict(lods=out,h=.8,r=0,climb=0)
def rocher(seed,R,plat,cuts,mousse,c='#7c7469'):
    """bloc : sphère de points lissée, tranchée par des plans, arêtes adoucies"""
    from scipy.spatial import ConvexHull
    out=[]
    for lod,k in((0,230),(1,64),(2,13)):
        r=np.random.default_rng(seed);i=np.arange(k)+.5;ph=np.arccos(1-2*i/k);th=np.pi*(1+5**.5)*i;P=np.c_[np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)]
        for q in range(cuts):
            n=r.normal(size=3);n[1]=abs(n[1])*.7;n/=np.linalg.norm(n);d=r.uniform(.52,.86);e=P@n-d;P=P-np.where(e>0,e*.93,0)[:,None]*n
        Q=P*1.0;f=r.uniform(0,6.28,(5,3));fr=r.normal(0,2.6,(5,3));am=sum(np.sin(P@fr[q]+f[q,0])*.045 for q in range(5));U=Q*(1+am)[:,None];U=U*np.array(plat)*R;U[:,1]+=R*plat[1]*.62;U[:,1]=np.maximum(U[:,1],-.35*R)
        T=ConvexHull(P/np.linalg.norm(P,axis=1,keepdims=True)).simplices;f_=np.cross(U[T[:,1]]-U[T[:,0]],U[T[:,2]]-U[T[:,0]]);s=(f_*(U[T].mean(1)-[0,R*plat[1]*.4,0])).sum(1)<0;T=T.copy();T[s]=T[s][:,::-1];f_[s]*=-1
        l=np.maximum(np.linalg.norm(f_,axis=1,keepdims=True),1e-9);u=f_/l
        # normales : lissées sauf arêtes franches -> sommets dédoublés par face, moyenne des faces proches
        inc=[[] for _ in range(k)]
        for t,(a,b,c_) in enumerate(T): inc[a].append(t);inc[b].append(t);inc[c_].append(t)
        PV=[];NV=[]
        for t in range(len(T)):
            for a in T[t]: j=np.array(inc[a]);w=(u[j]@u[t]>.66);PV.append(U[a]);NV.append((u[j]*l[j]*w[:,None]).sum(0))
        PV=np.array(PV);NV=np.array(NV);NV/=np.maximum(np.linalg.norm(NV,axis=1,keepdims=True),1e-9);y=np.clip(PV[:,1]/(R*plat[1]*1.5),0,1);b=hx(c);col=b*(.72+.42*y)[:,None]*(1+.12*np.sin(PV[:,:1]*2.1/R*3+PV[:,1:2]*5/R));mo=np.clip((NV[:,1]-.62)*3.2,0,1)*mousse;col=col*(1-mo[:,None])+hx('#5d7136')*mo[:,None]
        g=G();K=np.round(np.c_[PV,NV]*500).astype('i8');_,fi,iv=np.unique(K,axis=0,return_index=True,return_inverse=True);g.add(PV[fi],NV[fi],col[fi],0,(.55+.45*y)[fi],ROCHE,iv.reshape(-1,3));out.append(g.data())
    H_=max(o[:,1].max() for o,_ in out);return dict(lods=out,h=round(float(H_),2),r=round(float(np.percentile(np.hypot(out[0][0][:,0],out[0][0][:,2]),82)),2),climb=1)
@espece
def rocher_s(): return rocher(51,.45,(1.15,.75,.95),7,.5)
@espece
def rocher_m(): return rocher(52,1.05,(1.2,.8,.95),9,.6)
@espece
def rocher_l(): return rocher(57,2.0,(1.1,.95,.9),11,.7)
@espece
def rocher_xl(): return rocher(59,3.1,(1.05,1.15,.95),13,.8)
@espece
def souche():
    out=[]
    for lod in(0,1,2):
        g=G();m=(12,7,4)[lod];tube(g,[[0,-.3,0],[0,.08,0],[0,.35,0],[.02,.62,0]][(3 if lod==2 else 0)*0:],[.62,.44,.35,.36],m,hx('#6b4e39'),flute=.22,ao=[.5,.6,.8,1],bout=False) if lod<2 else tube(g,[[0,-.3,0],[.02,.62,0]],[.55,.36],m,hx('#6b4e39'),ao=[.5,1],bout=False)
        a=np.arange(m)*2*np.pi/m;z=.62;P=np.r_[[[.02,z-.02,0]],np.c_[.02+np.cos(a)*.355,z+.05*np.sin(a*3)*(lod==0),np.sin(a)*.355]];g.add(P,np.tile([0,1.,0],(m+1,1)),np.r_[[hx('#a9794a')],np.tile(hx('#c99a63'),(m,1))],0,1,BOIS,[[0,1+(j+1)%m,1+j] for j in range(m)])
        if lod==0:
            for q in range(5): b=q*1.3+.4;tube(g,[[math.cos(b)*.3,.22,math.sin(b)*.3],[math.cos(b+.1)*.65,.02,math.sin(b+.1)*.65],[math.cos(b+.2)*1.,-.2,math.sin(b+.2)*1.]],[.13,.09,.03],5,hx('#5d4433'),ao=.7)
            for q in range(4): feuille(g,np.array([math.cos(q*1.7)*.34,.2+.1*q,math.sin(q*1.7)*.34]),np.array([math.cos(q*1.7),.4,math.sin(q*1.7)]),.17,hx('#4e6b2c'),hx('#8aa548'),0,np.random.default_rng(q),1)
        out.append(g.data())
    return dict(lods=out,h=.65,r=.42,climb=0)
@espece
def tronc_couche():
    out=[]
    for lod in(0,1,2):
        g=G();m=(10,6,4)[lod];n=(8,4,3)[lod];x=np.linspace(-3.1,3.1,n);y=.36+.05*np.sin(x*1.3);tube(g,np.c_[x,y,.12*np.sin(x*.9)],np.interp(x,[-3.1,-2.4,3.1],[.5,.40,.26]),m,hx('#64503c'),ao=.8,bout=False)
        for s,xx,r in((-1,-3.1,.5),(1,3.1,.26)): a=np.arange(m)*2*np.pi/m;P=np.r_[[[xx-.0*s,y[0 if s<0 else -1],.12*math.sin(xx*.9)]],np.c_[np.full(m,xx),y[0 if s<0 else -1]+np.cos(a)*r,.12*math.sin(xx*.9)+np.sin(a)*r]];t=np.array([[0,1+(j+1)%m,1+j] for j in range(m)]);t=t if s<0 else t[:,::-1];g.add(P,np.tile([s,0,0.],(m+1,1)),hx('#b98a58'),0,.9,BOIS,t)
        if lod==0:
            rnd=np.random.default_rng(5);[tube(g,[[xx,.5,0],[xx+.2,.95+.1*k,.25*(-1)**k]],[.08,.03],5,hx('#5d4a38')) for k,xx in enumerate((-1.2,.3,1.7))]
            for q in range(13): xx=rnd.uniform(-2.9,2.7);feuille(g,np.array([xx,.38+np.interp(xx,[-3.1,-2.4,3.1],[.5,.4,.26]),rnd.uniform(-.12,.12)]),np.array([0,1.,rnd.uniform(-.5,.5)]),rnd.uniform(.16,.34),hx('#4c6a2b'),hx('#8fae4c'),0,rnd,1)
        out.append(g.data())
    return dict(lods=out,h=.8,r=.45,climb=0)
def brins(g,n,h,w,cx,cl,R,rnd,seg=2,pen=.35):
    for i in range(n):
        a=rnd.uniform(0,6.28);d=R*math.sqrt(rnd.random());b=np.array([math.cos(a)*d,0,math.sin(a)*d]);H_=h*rnd.uniform(.65,1.1);l=rnd.uniform(0,6.28);o=np.array([math.cos(l),0,math.sin(l)])*H_*pen*rnd.uniform(.3,1);s=np.array([-o[2],0,o[0]]);s=s/max(1e-6,np.linalg.norm(s))*w;P=[];N=[];C=[];W=[]
        for k in range(seg): t=k/seg;p=b+[0,H_*t,0]+o*t*t;P+=[p-s*(1-t*.4),p+s*(1-t*.4)];C+=[cx*(1-t)+cl*t]*2;W+=[t*.7]*2
        P.append(b+[0,H_*.96,0]+o);C.append(cl);W.append(1.);P=np.array(P);N=np.tile(o/max(1e-6,np.linalg.norm(o))*.5+[0,.85,0],(len(P),1));T=[]
        for k in range(seg-1): j=k*2;T+=[[j,j+1,j+2],[j+1,j+3,j+2]]
        j=(seg-1)*2;T.append([j,j+1,j+2]);g.add(P,N,np.array(C),np.array(W),np.linspace(.5,1,len(P)),HERBE,T)
@espece
def roseaux():
    out=[]
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(61);brins(g,(30,12,6)[lod],1.9,(.028,.05,.09)[lod],hx('#5d6a35'),hx('#b7a65c'),.7,rnd,(3,2,1)[lod],.22)
        if lod<2:
            for i in range((9,4)[lod]): a=rnd.uniform(0,6.28);d=.5*rnd.random();x,z=math.cos(a)*d,math.sin(a)*d;h=rnd.uniform(1.7,2.2);tube(g,[[x,h-.32,z],[x,h-.16,z],[x,h,z]],[.03,.05,.02],5 if lod==0 else 3,hx('#6a4326'),lay=8,w=.9)
        out.append(g.data())
    return dict(lods=out,h=2.2,r=0,climb=0)
def fleur(seed,cp,cc,n,h,pet,rp):
    out=[]
    for lod in(0,1,2):
        g=G();rnd=np.random.default_rng(seed);k=(n,int(n*.6),5)[lod]
        if lod<2: brins(g,(14,5)[lod],h*.7,.02,hx('#476127'),hx('#8aa548'),.38,rnd,2,.5)
        for i in range(k):
            a=i*2.4;d=.42*math.sqrt((i+.4)/k);H_=h*rnd.uniform(.7,1.1);x,z=math.cos(a)*d,math.sin(a)*d;c=np.array([x+rnd.uniform(-.05,.05),H_,z]);R=rp*rnd.uniform(.8,1.15)*(1,1.4,2.1)[lod]
            if lod==0: tube(g,[[x,0,z],c],[.011,.008],3,hx('#6b8436'),lay=HERBE,w=[0,.9],bout=False)
            m=pet if lod==0 else 4;t=np.arange(m*2 if lod==0 else m)*2*np.pi/(m*2 if lod==0 else m);rr=np.where(np.arange(len(t))%2==0,1,.45) if lod==0 else np.ones(m);til=rnd.uniform(-.35,.35,2);P=np.r_[[[0,-.012,0]],np.c_[np.cos(t)*rr*R,.22*R*rr+np.cos(t)*rr*R*til[0]+np.sin(t)*rr*R*til[1],np.sin(t)*rr*R]]+c;q=len(t);g.add(P,np.r_[[[0,1,0]],np.c_[np.cos(t)*.35,np.ones(q),np.sin(t)*.35]],np.r_[[hx(cc)],np.tile(hx(cp),(q,1))],.9,1,8,[[0,1+(j+1)%q,1+j] for j in range(q)])
        out.append(g.data())
    return dict(lods=out,h=h,r=0,climb=0)
@espece
def fleur_a(): return fleur(71,'#e9e4d2','#e0a93a',16,.42,6,.075)
@espece
def fleur_b(): return fleur(73,'#6d5fc4','#e8dcc0',18,.55,5,.065)
VIS=dict(buisson_a=170,buisson_b=150,fougere=75,rocher_s=90,rocher_m=260,souche=110,tronc_couche=170,roseaux=150,fleur_a=60,fleur_b=60)
def semer():
    T=Ter();rnd=np.random.default_rng(2024);d=np.load('/tmp/claude-0/s/695267905587/scratchpad/vallee/ter.npz');from PIL import Image
    M=np.asarray(Image.open(OUT+'terrain_masque.webp').convert('RGB')).astype(float)/255;mq=lambda x,z,k:M[np.clip((z+512).astype(int),0,1023),np.clip((x+512).astype(int),0,1023),k]
    from scipy.spatial import cKDTree
    R=json.load(open(OUT+'terrain.json'))['routes'];rp=[];rl=[]
    for k,v in R.items():
        q=np.array(v['pts'])[:,[0,2]];s=np.linalg.norm(np.diff(q,axis=0),axis=1);t=np.r_[0,np.cumsum(s)];u=np.arange(0,t[-1],1.);rp.append(np.c_[np.interp(u,t,q[:,0]),np.interp(u,t,q[:,1])]);rl.append(np.full(len(u),v['l']/2))
    rp=np.concatenate(rp);rl=np.concatenate(rl);tr=cKDTree(rp)
    from scipy.ndimage import map_coordinates as _mc
    S0=lambda A,x,z:_mc(A,[(z-O)/PAS,(x-O)/PAS],order=1,mode='nearest')
    def libre(x,z,m,mp=1.5):
        """vrai si loin des routes, plates-formes, eau, prison, ouvrages"""
        dd,i=tr.query(np.c_[x,z]);ok=dd>rl[i]+m;r=np.hypot(x,z);ok&=(r>150)|((r>139)&(m<1.2))
        for n,(a,b,rr,y,f) in PADS.items():
            if n in('prison','carriere'): continue
            ok&=np.hypot(x-a,z-b)>rr+mp
        ok&=~((np.abs(z-421)<8)&(x>-292)&(x<-92));ok&=~((np.hypot(x-BAR['cx'],z-BAR['cz'])<BAR['r']+9)&(z<232)&(np.abs(x+330)<62));ok&=~((np.abs(x-290)<7)&(z>-160)&(z<-66));ok&=~((x>-172)&(x<-134)&(np.abs(z+20)<8));ok&=~((np.abs(x-CASC[0])<9)&(np.abs(z-CASC[1])<16))
        qr=S0(d['rc'],x,z);ok&=(qr>33.5)&~((m>=2)&(qr<92)&(np.sin(x*12.9898+z*78.233)*43758.5%1>.10));ok&=~((np.abs(z-421)<17)&(x>-282)&(x<-236))
        for a,b,rr in SURPR: ok&=np.hypot(x-a,z-b)>rr
        return ok&(np.abs(x)<505)&(np.abs(z)<505)
    def tirer(n,w,ec,m=2.2,mp=1.5,occ=None):
        """n points de densité w(x,z) à au moins ec mètres"""
        k=n*40;x=rnd.uniform(-505,505,k);z=rnd.uniform(-505,505,k);p=w(x,z)*libre(x,z,m,mp);s=rnd.random(k)<p/max(p.max(),1e-9);x,z=x[s],z[s];o=[];g={}
        E0=occ if occ is not None else {}
        for a,b in zip(x,z):
            c=(int(a//8),int(b//8));e=ec*rnd.uniform(.75,1.35);v=[q for i in(-1,0,1) for j in(-1,0,1) for q in g.get((c[0]+i,c[1]+j),())+E0.get((c[0]+i,c[1]+j),())]
            if any((a-q[0])**2+(b-q[1])**2<max(e,q[2])**2 for q in v): continue
            g[c]=g.get(c,())+((a,b,e),);o.append((a,b))
            if len(o)>=n: break
        for c in g: E0[c]=E0.get(c,())+g[c]
        return np.array(o).reshape(-1,2)
    pen=lambda x,z:np.sqrt(np.maximum(0,1/np.maximum(T.nor(x,z)[1],.05)**2-1))
    n1=lambda x,z,f,s:fbm(x,z,f,3,s)
    P=[];ids=list(E_)
    def pose(o,es,ech,enf=0.,pr=None):
        if not len(o): return
        x,z=o.T;y=T(x,z);k=rnd.choice([ids.index(e) for e in es],len(x),p=pr);n=T.nor(x,z);P.append(np.c_[x,y-enf-(1-n[1])*.35,z,rnd.uniform(0,6.283,len(x)),rnd.uniform(*ech,len(x)),k])
    occ={}
    foret=lambda x,z:ss(150,95,np.hypot((x-278)/1.0,(z-165)/1.05))
    def arb(x,z):
        h=T(x,z);p=pen(x,z);r=np.hypot(x,z);b=n1(x,z,1/70,301);w=.02+.95*ss(.02,.42,b)*ss(150,230,r);w=np.maximum(w,foret(x,z)*1.25*(.35+.65*ss(-.42,-.05,n1(x,z,1/30,305))));w*=ss(1.15,.8,p)*ss(-22.5,-19,h)*ss(104,78,h);w*=ss(20,34,np.hypot(x-296,z-186));w*=1-.93*ss(75,45,np.hypot((x-60)/1.3,z-335))
        return w*(1-ss(.1,.4,mq(x,z,1)))*(1-.85*ss(120,60,np.hypot(x+40,z-262)))
    a=tirer(3850,arb,3.1,occ=occ);h=T(a[:,0],a[:,1]);f=foret(a[:,0],a[:,1]);u=rnd.random(len(a));gr=(u<.17*f+.03)&(h<60)
    lis=arb(a[:,0],a[:,1]);pose(a[gr],['sapin_geant'],(.8,1.18),.15);pose(a[~gr&(u<.62)],['sapin_a'],(.62,1.22),.1);pose(a[~gr&(u>=.62)],['sapin_b'],(.6,1.3),.1)
    b=tirer(520,lambda x,z:(ss(.1,.4,n1(x,z,1/55,311))*ss(-23,-21,T(x,z))*ss(42,20,T(x,z))*ss(.7,.4,pen(x,z))*ss(150,185,np.hypot(x,z)))*(1-.8*foret(x,z)),4.2,occ=occ);pose(b,['bouleau'],(.7,1.2),.1)
    c=tirer(330,lambda x,z:ss(62,80,T(x,z))*ss(138,112,T(x,z))*ss(1.5,.9,pen(x,z)),5,occ=occ);pose(c,['pin_tordu'],(.7,1.35),.15)
    # rien qui déborde sur les chemins : couronne hors de la voie
    CR=dict(sapin_a=2.9,sapin_b=1.8,sapin_geant=4.3,bouleau=1.9,pin_tordu=2.2);nA=0
    for q in range(len(P)):
        A=P[q];dd,i=tr.query(A[:,[0,2]]);cr=np.array([CR[ids[int(e)]] for e in A[:,5]])*A[:,4];P[q]=A[dd>rl[i]+cr*.92];nA+=len(P[q])
    # rochers : pied des falaises, éboulis, berges
    gz,gx=np.gradient(d['H'],2.);from scipy.ndimage import maximum_filter,gaussian_filter,map_coordinates
    pt=np.hypot(gx,gz);pied=np.clip(maximum_filter(pt,9)-1.1,0,1.2)*(pt<.75);S=lambda A,x,z:map_coordinates(A,[(z-O)/PAS,(x-O)/PAS],order=1);PR=gaussian_filter(pied,1.)
    wr=lambda x,z:(.05+S(PR,x,z)+.5*ss(-24.6,-23.6,T(x,z))*ss(-20,-22,T(x,z)))*ss(1.2,.8,pen(x,z))*ss(-27,-25,T(x,z))
    r=tirer(60,lambda x,z:wr(x,z)*(np.hypot(x,z)>165),17,m=5,mp=5);pose(r,['rocher_xl'],(.65,1.15),.5)
    r=tirer(230,wr,7,m=3.2,mp=3,occ=occ);pose(r,['rocher_l'],(.6,1.25),.3);r=tirer(520,wr,3.4,m=1.8,occ=occ);pose(r,['rocher_m'],(.55,1.3),.15);r=tirer(760,wr,1.8,m=.8,occ=occ);pose(r,['rocher_s'],(.6,1.6),.08)
    vg=lambda x,z:mq(x,z,0)*ss(.8,.5,pen(x,z));b1=tirer(820,lambda x,z:vg(x,z)*(.12+ss(.0,.4,n1(x,z,1/38,321))+.6*(arb(x,z)>.2)*(arb(x,z)<.75)),2.6,m=1.2);pose(b1,['buisson_a','buisson_b'],(.65,1.35),.08,[.62,.38])
    b2=tirer(1100,lambda x,z:vg(x,z)*(foret(x,z)+.25*(arb(x,z)>.3)),1.6,m=.7);pose(b2,['fougere'],(.7,1.35),.03)
    b3=tirer(60,lambda x,z:vg(x,z)*(foret(x,z)+.2*(arb(x,z)>.4)),7,m=2.5,occ=occ);pose(b3,['souche'],(.7,1.3),.05);b4=tirer(46,lambda x,z:vg(x,z)*(foret(x,z)+.25*(arb(x,z)>.4))*(pen(x,z)<.3),9,m=4.5,mp=4,occ=occ);pose(b4,['tronc_couche'],(.8,1.2),.1)
    b5=tirer(420,lambda x,z:ss(-24.75,-24.3,T(x,z))*ss(-22.9,-23.5,T(x,z))*ss(-.1,.25,n1(x,z,1/24,331)),1.5,m=1.2);pose(b5,['roseaux'],(.75,1.25),.05)
    b6=tirer(900,lambda x,z:vg(x,z)*ss(.02,.35,n1(x,z,1/33,341))*(1-foret(x,z)*.8)*ss(75,50,T(x,z)),1.5,m=.5);s=n1(b6[:,0],b6[:,1],1/50,345)>0;pose(b6[s],['fleur_a'],(.7,1.4),.02);pose(b6[~s],['fleur_b'],(.7,1.4),.02)
    A=np.concatenate(P);print('semis : %d arbres, %d rochers, %d autres'%(nA,((A[:,5]>=ids.index('rocher_s'))&(A[:,5]<=ids.index('rocher_xl'))).sum(),len(A)-nA-((A[:,5]>=ids.index('rocher_s'))&(A[:,5]<=ids.index('rocher_xl'))).sum()))
    # le pied des troncs ne doit jamais flotter : on descend au plus bas du disque d'appui
    rr=np.array([E_R[i] for i in A[:,5].astype(int)])*A[:,4]
    for t in range(6): A[:,1]=np.minimum(A[:,1],T(A[:,0]+np.cos(t*1.047)*rr,A[:,2]+np.sin(t*1.047)*rr)-.03)
    return A
if __name__=='__main__':
    blob=bytearray();J=dict(double=1,especes=[]);E_R=[]
    def put(a):
        while len(blob)%4: blob.append(0)
        o=len(blob);blob.extend(a.tobytes());return o
    for n,f in E_.items():
        e=f();L=[]
        for V,T_ in e['lods']:
            p,nn,c=V[:,:3],V[:,3:6],V[:,6:9];A=np.zeros(len(V),dtype=[('p','<f4',3),('n','i1',3),('l','u1'),('c','u1',4),('u','<i2',2),('e','u1',4)]);A['p']=p;A['n']=np.round(nn*127);A['l']=V[:,11];A['c'][:,:3]=np.round(np.sqrt(np.clip(c,0,1))*255);k=1.0 if n!='rocher_s' else 1.;ax=np.abs(nn).argmax(1);fo=V[:,11]==HERBE
            u=np.where(ax[:,None]==1,p[:,[0,2]],np.where(ax[:,None]==0,p[:,[2,1]],p[:,[0,1]]));u=np.where(V[:,11:12]==ECORCE,np.c_[np.arctan2(p[:,2],p[:,0])*.5,p[:,1]],np.where(fo[:,None],np.c_[p[:,0]+p[:,1]*.31,p[:,2]+p[:,1]*.73]*1.6,u));A['u']=np.round(u*.5*256).clip(-32767,32767)
            A['e'][:,0]=np.round(np.clip(V[:,9],0,1)*255);A['e'][:,3]=np.round(np.clip(V[:,10],0,1)*255);L.append(dict(n=len(A),v=put(A),i=put(T_.astype('<u4').ravel()),ni=int(T_.size)))
        J['especes'].append(dict(id=n,lods=L,h=e['h'],r=e['r'],climb=e['climb'],vis=VIS.get(n,900)));E_R.append(e['r'] or .15);print('%-13s'%n,[l['ni']//3 for l in L])
    # réserves : cascade et surprises
    CASC=CASCADE;SURPR=SURPRISES
    A=semer();J['placements']=dict(n=len(A),v=put(A.astype('<f4')))
    for f,b in(('nature.bin',bytes(blob)),('nature.json',json.dumps(J,separators=(',',':')).encode())): open(OUT+f+'.tmp','wb').write(b);os.replace(OUT+f+'.tmp',OUT+f)
    print(len(blob)//1024,'Ko')
