"""Outils de construction des lieux : repère local de site (Blender : x droite, y fond, z haut ; façade vers -y), exporté par pack.py."""
import sys,os; H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_+'/..',H_]
from pack import *
from carte import *
import carte,shapely.geometry as sg,shapely.affinity as sa,random
from shapely.ops import unary_union
T=Ter()
PET,PETD,PETL,OCR,CRM,STL,DRK,RST,WOD,RED,MNT,YEL,SOD,WHT,CON=(getattr(props,n) for n in 'PET PETD PETL OCR CRM STL DRK RST WOD RED MNT YEL SOD WHT CON'.split())
PIERRE='#8f8778';PIERRE2='#746d62';BOISF='#5b3d2a';BOISC='#8d6240';CREPI='#d9c9a3';NEIGE_='#e8eef2'
def tri(p,pos,c,layer,nor=None,emit=0):
    """triangles bruts (n,3,3)"""
    pos=np.asarray(pos,float).reshape(-1,3);n=len(pos)
    if nor is None: f=np.cross(pos[1::3]-pos[::3],pos[2::3]-pos[::3]);f/=np.maximum(np.linalg.norm(f,axis=1,keepdims=True),1e-9);nor=np.repeat(f,3,0)
    c=hexc(c) if isinstance(c,str) else np.asarray(c,float);c=np.broadcast_to(c,(n,3)) if c.ndim<2 else c
    p.pos.append(pos);p.nor.append(np.asarray(nor,float).reshape(-1,3));p.col.append(np.c_[c,np.full(n,emit)]);p.lay.append(np.full(n,layer));return p
def nappe(p,G,c,layer,ferme=False,flip=False,emit=0,smooth=True):
    """surface à partir d'une grille (a,b,3), normales lissées ; c couleur ou grille (a,b,3)"""
    G=np.asarray(G,float);a,b,_=G.shape;du=np.gradient(G,axis=1);dv=np.gradient(G,axis=0)
    if ferme: du=(np.roll(G,-1,1)-np.roll(G,1,1));du[:,0]=G[:,1]-G[:,-2];du[:,-1]=du[:,0]
    N=np.cross(du,dv);N/=np.maximum(np.linalg.norm(N,axis=2,keepdims=True),1e-9)
    if flip: N=-N
    C=np.broadcast_to(hexc(c),(a,b,3)) if isinstance(c,str) else np.asarray(c)
    i,j=np.mgrid[0:a-1,0:b-1];q=[(i,j),(i,j+1),(i+1,j+1),(i,j),(i+1,j+1),(i+1,j)]
    if flip: q=[q[k] for k in(0,2,1,3,5,4)]
    P_=np.stack([G[k] for k in q],2).reshape(-1,3);tri(p,P_,np.stack([C[k] for k in q],2).reshape(-1,3),layer,np.stack([N[k] for k in q],2).reshape(-1,3) if smooth else None,emit);return p
def var(c,G,amp=.16,seed=0,mousse=0,f=.7):
    """couleur vivante : taches + mousse vers le bas"""
    G=np.asarray(G);x,y,z=G[...,0]*f+seed,G[...,1]*f-seed,G[...,2]*f;v=(np.sin(x*1.7+z*2.1+seed)+np.sin(y*1.9-x*.7)+np.sin(z*2.7+x*1.3+y))/3;C=hexc(c)*(1+amp*v)[...,None]
    if mousse: m=np.clip(v*1.4-.3+mousse,0,1)[...,None];C=C*(1-m)+hexc('#6d7a3c')*m
    return np.clip(C,0,1)
class Site:
    def __init__(s,k,x,z,y,a=0): s.k,s.X,s.Y,s.Z,s.a=k,x,-z,y,a;s.g={l:P() for l in Pack.LOTS};s.ext,s.int,s.gros,s.petit=[s.g[l] for l in Pack.LOTS];s.ca,s.sa=math.cos(math.radians(a)),math.sin(math.radians(a))
    def w(s,x,y): return s.X+x*s.ca-y*s.sa,s.Y+x*s.sa+y*s.ca
    def cbox(s,x,y,hx,hy,z0,z1,da=0,fl=0): X,Y=s.w(x,y);s.k.box(X,Y,hx,hy,s.Z+z0,s.Z+z1,s.a+da,fl)
    def ccyl(s,x,y,r,z0,z1,fl=0): X,Y=s.w(x,y);s.k.cyl(X,Y,r,s.Z+z0,s.Z+z1,fl)
    def crampe(s,x0,y0,x1,y1,l,z0,z1,fl=0): a,b=s.w(x0,y0),s.w(x1,y1);s.k.rampe(*a,*b,l,s.Z+z0,s.Z+z1,fl)
    def lampe(s,x,y,z,f=60,c='#ffb066',nuit=0,**k): X,Y=s.w(x,y);s.k.lampe(X,Y,s.Z+z,f,c,nuit,**k)
    def ent(s,kind,x,y,z=0,yaw=0,**k): X,Y=s.w(x,y);s.k.ent(kind,X,Y,s.Z+z,round((s.a+yaw)%360,1),**k)
    def prop(s,lot,n,x,y,z=0,a=0,sc=1,**k): X,Y=s.w(x,y);s.k.prop(lot,n,X,Y,s.Z+z,s.a+a,sc,**k)
    def put(s,lot,p,x=0,y=0,z=0,a=0,sc=1): X,Y=s.w(x,y);s.k.put(lot,p,X,Y,s.Z+z,s.a+a,sc)
    def solid(s,lot,sx,sy,sz,x,y,z,c,layer=CONC,a=0,b=.05,fl=0,**kw): s.g[lot].box(sx,sy,sz,x,y,z,c,layer,b=b,rot=(0,0,a),**kw);s.cbox(x,y,sx/2,sy/2,z,z+sz,a,fl)
    def sol(s,x,y): X,Y=s.w(x,y);return float(T(X,-Y))-s.Z       # hauteur du terrain, repère local
    def fin(s):
        for l,g in s.g.items():
            if g.pos: s.k.put(l,g,s.X,s.Y,s.Z,s.a)
    def zone(s,id,nom,x0,y0,x1,y1,z0,z1,int_=1,amb=None): q=[s.w(x,y) for x in(x0,x1) for y in(y0,y1)];s.k.zone(id,nom,min(a for a,_ in q),min(b for _,b in q),max(a for a,_ in q),max(b for _,b in q),s.Z+z0,s.Z+z1,int_,amb)
def terrain_occ(k,x0,z0,x1,z1,pas=4,bas=.05):
    """le terrain réel fait de l'ombre dans la cuisson"""
    xs=np.arange(x0,x1+pas,pas);zs=np.arange(z0,z1+pas,pas);X,Z=np.meshgrid(xs,zs);Q=np.stack([X,-Z,T(X,Z)-bas],-1);i,j=np.mgrid[0:len(zs)-1,0:len(xs)-1];k.masque(np.stack([Q[i,j],Q[i+1,j],Q[i,j+1],Q[i,j+1],Q[i+1,j],Q[i+1,j+1]],2).reshape(-1,3))
rond=lambda w,d,r=.35,x=0,y=0:sg.box(x-w/2+r,y-d/2+r,x+w/2-r,y+d/2-r).buffer(r,quad_segs=4)
def toit(p,w,d,z0,h,c='#9a4a30',over=.55,sag=.22,x=0,y=0,layer=TUILE,axe='x',seed=0,mousse=0,nx=8,nv=5,ep=.16,kick=.22,faite=True,sous=BOISF):
    """toit à deux pentes : faîte creusé, égouts relevés, tranche et sous-face. w le long du faîte. Renvoie (demi-prof. au bord, z bord, z faîte)"""
    u=np.linspace(-1,1,nx+1);v=np.linspace(0,1,nv+1);D=d/2+over;L=w/2+over;pt=h/(d/2);zb=z0-pt*over*.75
    def surf(s_,dz,f=1.):
        U,V=np.meshgrid(u,v);X=U*L*f;Y=s_*V*D*f;z=z0+h-(z0+h-zb)*V+kick*(V**4-V)*1.-sag*(1-U**2)*(1-.55*V)+.10*np.abs(U)**3-dz;return np.stack([X,Y,z],-1)
    for s_ in(-1,1):
        A=surf(s_,0);B=surf(s_,ep);mv=lambda G:(np.stack([G[...,1]*0+x+G[...,0],y+G[...,1],G[...,2]],-1) if axe=='x' else np.stack([x-G[...,1],y+G[...,0],G[...,2]],-1))
        nappe(p,mv(A),var(c,A,.20,seed+s_,mousse),layer,flip=s_>0);nappe(p,mv(B),sous,WOOD,flip=s_<0)
        E=np.stack([A[-1],B[-1]]);nappe(p,mv(E),sous,WOOD,flip=s_>0)
        for q in(0,-1): E=np.stack([A[:,q],B[:,q]]);nappe(p,mv(E),sous,WOOD,flip=(s_>0)^(q==0)^True)
    if faite:
        n=max(6,int(w*1.6));pts=[];r=[]
        for i in range(n*2+1): U=-1+i/n;q=(U*(L+.04),0,z0+h-sag*(1-U**2)+.10*abs(U)**3+.02);pts.append((x+q[0],y+q[1],q[2]) if axe=='x' else (x,y+q[0],q[2]));r.append(.17 if i%2 else .125)
        p.tube(pts,r,'#7d3c28' if layer==TUILE else c,TUILE if layer==TUILE else layer,m=6)
    return D,zb,z0+h
def pignon(p,w,z0,h,x,y,ep,c,layer,axe='x',sag=.22):
    """triangle de mur sous un toit ; w = profondeur ; axe du faîte"""
    a=w/2;hh=h-.10;A=[(-a,0),(a,0),(0,hh)];P_=[]
    f=lambda t,e:((x+e,y+t[0],z0+t[1]) if axe=='x' else (x+t[0],y+e,z0+t[1]))
    for e,s_ in((ep/2,1),(-ep/2,-1)): q=[f(t,e) for t in A];P_+=q if (s_>0)==(axe=='x') else [q[0],q[2],q[1]]
    tri(p,P_,c,layer)
def ctoit(s,w,d,z0,h,over=.55,x=0,y=0,axe='x',plein=True,sag=.22):
    """collision d'un toit : 2 rampes (pleines dessous)"""
    D=d/2+over;zb=z0-h/(d/2)*over*.75;L=w+over*2;zt=z0+h-sag*.55
    for q in(-1,1):
        if axe=='x': s.crampe(x,y+q*D,x,y,L,zb,zt)
        else: s.crampe(x+q*D,y,x,y,L,zb,zt)
def fenetre(s,x,y,z,a=0,w=1.0,h=1.25,vol='#2f5c5b',lum=.55,fleurs=0,arc=True,lot='gros',vole=True,seed=0):
    """fenêtre saillante : cadre, vitre chaude, croisillons, volets, bac ; a : direction de la normale (0 = -y)"""
    p=P();W=w/2
    p.box(w+.22,.12,.09,0,-.05,z-.10,CRM,WOOD,b=0);p.box(w+.02,.05,h,0,-.01,z,'#ffcf8a',CLOTH,b=0,emit=lum)
    for q in(-1,1): p.box(.09,.12,h+.02,q*(W+.03),-.04,z,CRM,WOOD,b=0)
    if arc: p.tube([(-W-.05,-.05,z+h),(-W*.55,-.05,z+h+.14),(0,-.05,z+h+.19),(W*.55,-.05,z+h+.14),(W+.05,-.05,z+h)],.065,CRM,WOOD,m=4);tri(p,[(-W,-.035,z+h),(W*.55,-.035,z+h+.13),(-W*.55,-.035,z+h+.13),(-W,-.035,z+h),(W,-.035,z+h),(W*.55,-.035,z+h+.13)],'#ffcf8a',CLOTH,emit=lum)
    else: p.box(w+.2,.13,.10,0,-.05,z+h,CRM,WOOD,b=0)
    p.box(.05,.05,h,0,-.045,z,CRM,WOOD,b=0);p.box(w,.05,.05,0,-.045,z+h*.55,CRM,WOOD,b=0)
    if vole:
        for q in(-1,1): p.box(W+.06,.05,h+.06,q*(W+.10+W/2+.03),-.05,z-.03,vol,PLANCHE,b=0,rot=(0,0,q*7));p.box(W*.8,.02,.06,q*(W+.10+W/2+.03),-.085-.0,z+h*.25,BOISF,WOOD,b=0,rot=(0,0,q*7))
    if fleurs:
        p.box(w+.1,.26,.2,0,-.2,z-.32,WOD,PLANCHE,b=0);r=random.Random(seed+int(z*10))
        for i in range(3): p.sph(.17,-W+.16+i*(w-.32)/2,-.2+r.uniform(-.03,.03),z-.10,r.choice(['#5c7a3a','#6d8a45']),CLOTH,n=5);[p.lathe([(.055,0),(0,.06)],-W+.10+i*(w-.32)/2+u,-.33,z-.02+r.uniform(0,.10),r.choice([RED,OCR,CRM]),CLOTH,n=4,rot=(70,0,0)) for u in(0,.14)]
    s.g[lot].__dict__  # (lot local)
    d=placer(p.data(),x,y,0,a);g=s.g[lot];[l.append(v) for l,v in zip((g.pos,g.nor,g.col,g.lay),d)]
def coller(s,lot,p,x=0,y=0,z=0,a=0,sc=1):
    """ajoute un sous-objet dans le repère du site"""
    d=placer(p.data() if isinstance(p,P) else p,x,y,z,a,sc);g=s.g[lot];[l.append(v) for l,v in zip((g.pos,g.nor,g.col,g.lay),d)]
def porte(s,x,y,z=0,a=0,w=1.15,h=2.25,c='#8a4a2c',lot='gros',lampe=1,marche=True):
    p=P();W=w/2;p.box(w,.09,h*.86,0,-.03,z,c,PLANCHE,b=.02,seg=1)
    k=6;arc=[(W*math.cos(t),-.075,z+h*.86+h*.16*math.sin(t)) for t in np.linspace(0,math.pi,k+1)];tri(p,[q for i in range(k) for q in((0,-.075,z+h*.86),arc[i+1],arc[i])],c,PLANCHE)
    p.tube([(-W-.06,-.06,z),(-W-.06,-.06,z+h*.86)]+[(-(W+.06)*math.cos(t),-.06,z+h*.86+(h*.16+.05)*math.sin(t)) for t in np.linspace(.35,math.pi-.35,5)]+[(W+.06,-.06,z+h*.86),(W+.06,-.06,z)],.10,PIERRE,ROCHE,m=5)
    p.sph(.05,W*.7,-.11,z+1.02,YEL,METAL,n=6)
    for q in(.35,1.45): p.box(w*.75,.03,.09,-.08,-.085,z+q,DRK,METAL,b=0)
    if marche: p.box(w+.7,.75,.2,0,-.42,z-.2+.02,PIERRE2,ROCHE,b=.05,seg=1)
    if lampe: p.tube([(W+.45,0,z+2.35),(W+.45,-.28,z+2.42),(W+.45,-.32,z+2.28)],.025,DRK,m=4);p.lathe([(.03,.3),(.16,.12),(.12,.10),(0,.10)],W+.45,-.32,z+2.0,DRK,n=8);p.sph(.10,W+.45,-.32,z+2.05,'#ffd6a0',n=8,emit=.9)
    coller(s,lot,p,x,y,0,a)
    if lampe: A=math.radians(a);lx,ly=W+.45,-.55;s.lampe(x+lx*math.cos(A)-ly*math.sin(A),y+lx*math.sin(A)+ly*math.cos(A),z+1.95,55,'#ffb066',1)
def cheminee(s,x,y,z0,z1,w=.75,c='#8d6a55',lot='gros'):
    p=s.g[lot];p.box(w,w*.8,z1-z0,x,y,z0,c,BRICK,b=.05,seg=1,taper=.86);p.box(w*1.12,w*.95,.16,x,y,z1-.05,PIERRE,ROCHE,b=.05,seg=1);p.cyl(.13,.4,x-.15,y,z1+.08,'#9a4a30',n=8,b=0,r2=.10);p.cyl(.13,.3,x+.17,y,z1+.08,'#9a4a30',n=8,b=0,r2=.10);s.cbox(x,y,w/2,w*.4,z0,z1+.1);s.ent('fumee',x,y,z1+.5)
def pans(s,w,d,z0,z1,c=BOISF,lot='gros',ecart=1.5,croix=True,faces='avgd',jx=0,jy=0):
    """colombages sur les 4 faces, décalés de 3 cm du mur"""
    p=s.g[lot];h=z1-z0;t=.16
    for f in faces:
        L=w if f in'av' else d;n=max(2,int(round(L/ecart)));P0=lambda u,z:((jx+u,jy-d/2-.03,z) if f=='a' else (jx+u,jy+d/2+.03,z) if f=='v' else (jx-w/2-.03,jy+u,z) if f=='g' else (jx+w/2+.03,jy+u,z))
        rz=0 if f in'av' else 90
        for i in range(n+1): u=-L/2+.12+i*(L-.24)/n;p.box(t,.12,h,*P0(u,z0),c,WOOD,b=0,rot=(0,0,rz))
        for z in(z0,z1-t): p.box(L+.06,.13,t,*P0(0,z),c,WOOD,b=0,rot=(0,0,rz))
        if croix:
            for i in(0,n-1):
                u0=-L/2+.12+i*(L-.24)/n;u1=u0+(L-.24)/n;q=(u0,u1) if i==0 else(u1,u0);a,b=P0(q[0],z0+t),P0(q[1],z1-t);p.tube([a,b],.075,c,WOOD,m=4)
def cloture(s,pts,h=1.0,c=BOISC,lot='petit',pas=1.9,fl=3,lisses=2):
    """clôture de bois qui suit le terrain (points locaux)"""
    p=s.g[lot];r=random.Random(len(pts)*7+int(pts[0][0]*10))
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0);n=max(1,round(L/pas));q=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n+1)];Z=[s.sol(*t) for t in q]
        for i,(a,z) in enumerate(zip(q,Z)): p.cyl(.07,h+.4,a[0],a[1],z-.35,c,WOOD,b=0,n=6,r2=.055,rot=(r.uniform(-5,5),r.uniform(-5,5),0))
        for i in range(n):
            for k in range(lisses): zz=h*(.45+.42*k);p.tube([(*q[i],Z[i]+zz+r.uniform(-.05,.05)),(*q[i+1],Z[i+1]+zz+r.uniform(-.05,.05))],.045,c,WOOD,m=4)
        a=math.degrees(math.atan2(y1-y0,x1-x0));s.cbox((x0+x1)/2,(y0+y1)/2,L/2,.08,min(Z)-.2,max(Z)+h*.95,a,fl)
def muret(s,pts,h=.9,e=.5,c=PIERRE,lot='ext',fl=2):
    """muret de pierres sèches ondulant, posé sur le terrain"""
    p=s.g[lot]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        L=math.hypot(x1-x0,y1-y0);n=max(2,int(L/1.6));u=np.linspace(0,1,n+1);X=x0+(x1-x0)*u;Y=y0+(y1-y0)*u;nx,ny=-(y1-y0)/L,(x1-x0)/L;Z=np.array([s.sol(a,b) for a,b in zip(X,Y)]);zz=Z+h+.06*np.sin(u*L*1.7)
        pr=[(-e/2*1.15,None),(-e/2,-.12),(-e*.28,0.),(e*.28,0.),(e/2,-.12),(e/2*1.15,None)];G=np.stack([np.stack([X+nx*o,Y+ny*o,(Z-.4 if dz is None else zz+dz)],-1) for o,dz in pr]);nappe(p,G,var(c,G,.2,x0),ROCHE,flip=True)
        for q in(0,-1): E=G[:,q];tri(p,[v for i in range(1,5) for v in((E[0],E[i],E[i+1]) if q==0 else (E[0],E[i+1],E[i]))],c,ROCHE)
        s.cbox((x0+x1)/2,(y0+y1)/2,L/2,e/2,min(Z)-.3,float(zz.mean()),math.degrees(math.atan2(y1-y0,x1-x0)),fl)
def lampadaire(k,x,z,yaw=0,y=None,force=170,lot='gros'):
    """réverbère courbe de la vallée, 4,6 m"""
    y=float(T(x,z)) if y is None else y;s=Site(k,x,z,y,yaw);p=s.g[lot];p.lathe([(.22,-.3),(.22,.12),(.13,.22),(.09,.5),(.06,2.6),(.05,3.9)],c=PETD,n=8);p.tube([(0,0,3.8),(0,-.05,4.35),(0,-.5,4.62),(0,-1.0,4.5)],.045,PETD,m=6);p.lathe([(.05,.30),(.12,.26),(.34,.02),(.30,0),(0,.05)],0,-1.05,4.22,PETD,n=10);p.sph(.13,0,-1.05,4.25,'#ffd6a0',n=8,emit=1);s.ccyl(0,0,.13,-.3,4.5,2);s.lampe(0,-1.05,4.05,force,'#ffb066',1);s.fin()
def relais(k,x,z,y,yaw,id):
    """relais de 7 m, identique partout. La lentille mobile (objets.json) se pose en ent.lent"""
    s=Site(k,x,z,y,yaw);p=s.ext
    p.lathe([(2.3,-1.5),(2.3,.12),(2.15,.28),(1.75,.34),(1.7,.75),(1.5,.92),(.95,.98)],c=PIERRE,layer=CONC,n=28);p=s.gros
    p.lathe([(.95,.95),(.82,1.15),(.62,1.6),(.50,2.6),(.44,3.8),(.46,4.6),(.62,4.95),(.66,5.05),(.60,5.15)],c=PET,n=18)
    for z_,r in((1.35,.76),(2.4,.55),(3.9,.48)): p.tor(r,.05,0,0,z_,OCR if z_<3 else PETD,n=18,m=5)
    for i in range(3):
        a=math.radians(90+i*120);c,q=math.cos(a),math.sin(a);p.tube([(c*1.55,q*1.55,.6),(c*1.15,q*1.15,2.2),(c*.78,q*.78,4.2),(c*.98,q*.98,5.4),(c*.80,q*.80,6.5),(c*.12,q*.12,6.95)],[.13,.11,.09,.07,.055,.05],PETL,m=6)
    p.tor(.95,.05,0,0,5.3,PETD,n=22,m=5);p.tor(.86,.045,0,0,6.35,PETD,n=22,m=5);p.lathe([(.30,0),(.24,.12),(.05,.2),(.03,.75),(0,.8)],0,0,6.85,PETD,n=12);p.box(.6,.3,.8,0,-.95,.98,PETL,b=.05,seg=1);p.cyl(.06,.05,.12,-1.1,1.55,SOD,axis='y',n=8,b=0,emit=.8);p.cyl(.06,.05,-.12,-1.1,1.55,RED,axis='y',n=8,b=0,emit=.6)
    s.ccyl(0,0,2.2,-1.5,.3);s.ccyl(0,0,1.62,.3,.95);s.ccyl(0,0,.6,.95,5.15);s.ccyl(0,0,.95,5.15,6.9);X,Y=s.w(0,0);s.ent('relais',0,0,0,id=id,hl=5.85,lent=[round(X,2),round(y+5.85,2),round(-Y,2)])
    for i,t_ in enumerate((-60,-130)): u,v=4.4*math.cos(math.radians(t_)),4.4*math.sin(math.radians(t_));s.ent('spot',u,v,s.sol(u,v),t_+90,id='garde_relais_%s%d'%(id,i),type='garde')
    pt=[s.w(4.9*math.cos(math.radians(t_)),4.9*math.sin(math.radians(t_))) for t_ in range(0,360,60)];pt=[[round(a,1),round(float(T(a,-b)),2),round(-b,1)] for a,b in pt];pt.append(pt[0]);k.ent('patrouille',pt[0][0],-pt[0][2],pt[0][1],0,id='relais_'+id,pts=pt)
    s.lampe(0,0,5.85,260,'#ff9a3c',0,r=.6);s.fin()
def noye(k,x,z,id):
    """éclat posé 1 m au-dessus du fond"""
    h=float(T(x,z));assert h<-25.4,(id,h);k.ent('eclat',x,-z,min(h+1,-25),0,id=id)
_occ=[]
def cherche(x,z,r,R=30,m=1.):
    """emplacement plat et libre le plus proche de (x,z) (repère carte)"""
    from scipy.spatial import cKDTree
    if not _occ: _occ.append(cKDTree(np.array([q for v in T.J['routes'].values() for q in np.array(v['pts'])[:,[0,2]]])))
    a,b=[v.ravel() for v in np.meshgrid(np.arange(-R,R+1,1.5),np.arange(-R,R+1,1.5))];X,Z=x+a,z+b;ok=(a*a+b*b<=R*R)&(_occ[0].query(np.c_[X,Z])[0]>r+4.2)
    for n,q in PADS.items(): ok&=(n=='prison')|(np.hypot(q[0]-X,q[1]-Z)>r+q[2]*.8)
    for q in _occ[1:]: ok&=np.hypot(q[0]-X,q[1]-Z)>r+q[2]
    h=np.array([T(X+r*math.cos(t)*e,Z+r*math.sin(t)*e) for t in np.arange(0,6.28,.785) for e in(.5,1)]);c=(h.max(0)-h.min(0))*3+np.hypot(a,b)*.09*m+np.where(ok&(h.min(0)>-22.5),0,1e6);i=c.argmin();_occ.append((X[i],Z[i],r));return float(X[i]),float(Z[i])
def dresse(p):
    """couche un relief construit à plat : (u,v,h) -> (u,-h,v) ; la face du dessus devient la façade -y"""
    d=p.data();return [np.stack([d[0][:,0],-d[0][:,2],d[0][:,1]],1),np.stack([d[1][:,0],-d[1][:,2],d[1][:,1]],1),d[2],d[3]]
def plaque(poly,l,c,layer=METAL,b=.03,emit=0):
    """polygone extrudé, fermé des deux côtés, centré en épaisseur : renvoie un objet posable (déjà couché par dresse)"""
    p=P();p.slab(poly,0,l/2,c,layer,b=min(b,l*.4),emit=emit);d=p.data();R=lambda a:np.asarray(a).reshape(-1,3,np.asarray(a).shape[1] if np.asarray(a).ndim>1 else 1)[:,::-1].reshape(np.asarray(a).shape);m=np.array([1,1,-1.]);q=P();q.pos=[d[0],R(d[0]*m)];q.nor=[d[1],R(d[1]*m)];q.col=[d[2],R(d[2])];q.lay=[d[3],R(d[3])];return q
def ctube(k,pts,r,fl=0,pas=1.6):
    """collision d'un tuyau ou d'un câble : petites boîtes en marches (coordonnées Blender du monde)"""
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);L=math.hypot(b[0]-a[0],b[1]-a[1]);n=max(1,int(np.linalg.norm(b-a)/pas));da=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        for i in range(n): c=a+(b-a)*(i+.5)/n;dz=abs(b[2]-a[2])/n/2;k.box(c[0],c[1],max(L/n/2,r*.8),r,c[2]-r-dz,c[2]+r+dz*.0+(dz if L<.5 else 0),da,fl)
def treillis(p,a,b,w0,w1,pas,c,ep=.05,m=4,up=(0,0,1),barres=True):
    """poutre à quatre membrures croisillonnée"""
    a,b=np.array(a,float),np.array(b,float);t=(b-a)/np.linalg.norm(b-a);up=np.array(up,float);u=np.cross(t,up);u=u/np.linalg.norm(u) if np.linalg.norm(u)>.1 else np.array([1.,0,0]);v=np.cross(u,t);n=max(1,int(round(np.linalg.norm(b-a)/pas)))
    Q=[[a+(b-a)*i/n+(u*x+v*y)*(w0+(w1-w0)*i/n)/2 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))] for i in range(n+1)]
    for j in range(4): p.tube([Q[0][j],Q[n][j]],ep*1.35,c,METAL,m=m)
    for i in range(n):
        for j in range(4): q=(j+1)%4;p.tube([Q[i][j if i%2 else q],Q[i+1][q if i%2 else j]],ep*.75,c,METAL,m=3);barres and p.tube([Q[i+1][j],Q[i+1][q]],ep*.75,c,METAL,m=3)
def garde(p,pts,c=PETD,h=1.05,pas=2.2,ep=.035,lisses=2):
    """garde-corps le long de points 3D (Blender)"""
    pts=[np.array(q,float) for q in pts]
    for a,b in zip(pts,pts[1:]):
        n=max(1,int(round(np.linalg.norm(b-a)/pas)))
        for i in range(n+1): q=a+(b-a)*i/n;p.tube([q,q+[0,0,h]],ep,c,METAL,m=4)
        for l in range(lisses): dz=h*(1-l*.48);p.tube([a+[0,0,dz],b+[0,0,dz]],ep,c,METAL,m=4)
def passerelle(k,a,b,l=1.8,c=STL,lot='gros',rails=(1,1),layer=PLATE,ep=.12,poutre=True):
    """tablier praticable de a à b (points Blender du monde, dessus du sol), en pente si besoin"""
    p=k.g[lot];a,b=np.array(a,float),np.array(b,float);d=b-a;L=math.hypot(d[0],d[1]);t=np.array([d[0],d[1],0])/L;n=np.array([-t[1],t[0],0]);q=lambda s,o,dz:a+d*s+n*o*l/2+[0,0,dz]
    N=max(1,int(L/3));G=np.array([[q(i/N,o,0) for i in range(N+1)] for o in(-1,1)]);nappe(p,G,var(c,G,.12),layer);nappe(p,G-[0,0,ep],PETD,METAL,flip=True)
    for o,f in((-1,False),(1,True)): E=np.array([[q(i/N,o,dz) for i in range(N+1)] for dz in(0,-ep-.12)]);nappe(p,E,PETD,METAL,flip=not f)
    if poutre: [p.tube([q(0,o*.7,-ep-.1),q(1,o*.7,-ep-.1)],.08,PETD,m=4) for o in(-1,1)]
    A=math.degrees(math.atan2(d[1],d[0]))
    if abs(d[2])<.05: k.box(*(a+d/2)[:2],L/2,l/2,a[2]-ep-.2,a[2],A)
    else: lo,hi=(a,b) if d[2]>0 else (b,a);k.rampe(lo[0],lo[1],hi[0],hi[1],l,lo[2]-.02,hi[2])
    for o,r in zip((-1,1),rails):
        if r:
            garde(p,[q(0,o*.96,0),q(1,o*.96,0)]);n_=max(1,int(L/3)) if abs(d[2])>.05 else 1
            for i in range(n_): c_=q((i+.5)/n_,o*.96,0);dz=abs(d[2])/n_/2;k.box(c_[0],c_[1],L/n_/2,.05,c_[2]-dz,c_[2]+1.05+dz*.5,A,3)
def escalier(k,a,b,l=1.6,c=STL,lot='gros',rails=(1,1),marche=PLATE,plein=False):
    """volée de marches de a (bas) à b (haut) ; collision = rampe"""
    p=k.g[lot];a,b=np.array(a,float),np.array(b,float);d=b-a;L=math.hypot(d[0],d[1]);A=math.degrees(math.atan2(d[1],d[0]));t=np.array([d[0],d[1],0])/L;n=np.array([-t[1],t[0],0]);N=max(2,int(round(d[2]/.21)))
    for i in range(N): q=a+d*np.array([(i+.5)/N,(i+.5)/N,(i+1)/N]);p.box(L/N+.05,l,(.07 if not plein else d[2]*(i+1)/N+.3),q[0],q[1],q[2]-(.07 if not plein else d[2]*(i+1)/N+.3),c,marche,b=0,rot=(0,0,A))
    for o,r in zip((-1,1),rails):
        e=n*o*l/2
        if not plein: p.tube([a+e+[0,0,-.12],b+e+[0,0,-.12]],.09,PETD,METAL,m=4)
        if r:
            garde(p,[a+e,b+e],pas=2.5);m=max(1,int(L/1.6))
            for i in range(m): c_=a+e+d*(i+.5)/m;dz=d[2]/m/2;k.box(c_[0],c_[1],L/m/2,.05,c_[2]-dz,c_[2]+1.0+dz*.4,A,3)
    k.rampe(a[0],a[1],b[0],b[1],l,a[2],b[2])
def echelle(k,x,y,z0,z1,a=0,crin=True,lot='gros',c=YEL):
    """échelle à crinoline contre une paroi située côté +y local (décor : tout s'escalade)"""
    p=P()
    for q in(-.25,.25): p.tube([(q,0,z0),(q,0,z1)],.035,c,METAL,m=4)
    for i in range(int((z1-z0)/.45)): p.tube([(-.25,0,z0+.3+i*.45),(.25,0,z0+.3+i*.45)],.022,c,METAL,m=3)
    if crin:
        for i in range(int((z1-z0-2.4)/2.2)+1): p.tor(.42,.025,0,-.36,z0+2.4+i*2.2,c,n=12,m=3,a0=-215,a1=35)
        [p.tube([(math.cos(t)*.42,-.36+math.sin(t)*.42,z0+2.4),(math.cos(t)*.42,-.36+math.sin(t)*.42,z1)],.02,c,METAL,m=3) for t in(-2.6,-1.57,-.54)]
    k.put(lot,p,x,y,0,a)
def galerie(k,pts,larg,haut,c='#6f675c',sol='#5b4a3a',bois=4.,lot='int',layer=ROCHE,laysol=TERRE,ampl=.16,seed=0,cbois=BOISC,arche=True):
    """galerie creusée le long de pts (Blender : x,y,z du sol), largeurs par point ; roche irrégulière, collisions en morceaux de 2 m"""
    P0=np.array(pts,float);W=np.broadcast_to(np.array(larg,float),(len(P0),));Lg=np.r_[0,np.cumsum(np.hypot(*np.diff(P0[:,:2],axis=0).T))];n=max(2,int(Lg[-1]/1.5));s=np.unique(np.r_[np.linspace(0,Lg[-1],n+1),Lg]);C=np.stack([np.interp(s,Lg,P0[:,i]) for i in range(3)],1);w=np.interp(s,Lg,W);t=np.gradient(C[:,:2],axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);N=np.stack([-t[:,1],t[:,0]],1);p=k.g[lot];r=np.random.default_rng(seed)
    prof=[(-1,.0),(-1.04,.22),(-1.05,.5),(-.95,.72),(-.70,.90),(-.35,.985),(0,1.),(.35,.985),(.70,.90),(.95,.72),(1.05,.5),(1.04,.22),(1,.0)] if arche else [(-1,0),(-1,.33),(-1,.66),(-1,1),(-.5,1),(0,1),(.5,1),(1,1),(1,.66),(1,.33),(1,0)]
    G=np.array([[(*(C[i,:2]+N[i]*(u*w[i]/2+(r.uniform(0,1)*ampl*np.sign(u) if .1<v else 0))),C[i,2]-.05+v*haut+(r.uniform(0,1)*ampl if v>.8 else 0)) for u,v in prof] for i in range(len(s))]);nappe(p,G,var(c,G,.16,seed),layer,flip=False)
    F=np.array([[(*(C[i,:2]+N[i]*u*w[i]/2),C[i,2]+(.03*r.uniform(-1,1)*ampl*6 if abs(u)<.9 else 0)) for i in range(len(s))] for u in(-1.02,-.5,0,.5,1.02)]);nappe(p,F,var(sol,F,.14,seed+2),laysol)
    for a,b,wa,wb in zip(P0,P0[1:],W,W[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);A=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));nx,ny=-(b[1]-a[1])/L,(b[0]-a[0])/L;wm=max(wa,wb);dz=b[2]-a[2]
        if abs(dz)<.03: k.box((a[0]+b[0])/2,(a[1]+b[1])/2,L/2+.1,wm/2+.5,a[2]-1,a[2],A)
        else: lo,hi=(a,b) if dz>0 else (b,a);k.rampe(lo[0],lo[1],hi[0],hi[1],wm+1,lo[2],hi[2]);k.box((a[0]+b[0])/2,(a[1]+b[1])/2,L/2,wm/2+.5,lo[2]-1.2,lo[2]-.02,A)
        m=max(1,int(round(L/2.2)))
        for i in range(m):
            f=(i+.5)/m;c_=a+(b-a)*f;ww=wa+(wb-wa)*f;h2=abs(dz)/m/2
            for o in(-1,1): k.box(c_[0]+nx*o*(ww/2+.45),c_[1]+ny*o*(ww/2+.45),L/m/2+.06,.45,c_[2]-h2-.6,c_[2]+haut+.7+h2,A)
            k.box(c_[0],c_[1],L/m/2+.06,ww/2+.5,c_[2]+haut-h2*.0,c_[2]+haut+1.0+h2,A)
    if bois:
        for d in np.arange(bois*.6,Lg[-1]-.6,bois):
            i=int(np.argmin(np.abs(s-d)));q=C[i];n_=N[i];hw=w[i]/2-.12
            for o in(-1,1): p.cyl(.12,haut*.88,q[0]+n_[0]*o*hw,q[1]+n_[1]*o*hw,q[2]-.05,cbois,WOOD,n=6,b=0,rot=(r.uniform(-2,2),r.uniform(-2,2),0))
            p.tube([(*(q[:2]-n_*(hw+.25)),q[2]+haut*.86),(*(q[:2]+n_*(hw+.25)),q[2]+haut*.86)],.14,cbois,WOOD,m=6)
    return C,N
def portail(k,x,z,y,dr,w,h,c=PIERRE,layer=ROCHE,larg=5.,sup=2.2,prof=2.9,av=.5,lot='ext',arc=True):
    """tête de tunnel : mur de soutènement percé d'une arche, qui couvre le trou du terrain. dr : sens d'entrée ('x+'...)"""
    a={'z-':180,'z+':0,'x+':90,'x-':-90}[dr]+180;W=w/2;H_=h+sup;o=sg.box(-W,-2,W,h*.62) if arc else sg.box(-W,-2,W,h)
    if arc: o=o.union(sa.scale(sg.Point(0,h*.62).buffer(1,quad_segs=6),W,h*.38))
    m=sg.Polygon([(-W-larg/2,-2),(W+larg/2,-2),(W+larg/2*.92,H_*.86),(W+.8,H_),(-W-.8,H_),(-W-larg/2*.92,H_*.86)]).difference(o);p=P();p.slab(m,0,prof,c,layer,b=.10);d=dresse(p);s=Site(k,x,z,y,a);coller(s,lot,d,0,prof-av,0)
    q=P();n=11
    for i in range(n):
        t=math.pi*i/(n-1)
        if arc: q.box(.5,.42,.62,(W+.22)*math.cos(t),-av-.05,h*.62+(h*.38+.22)*math.sin(t)-.31*0,var(c,np.zeros(3),.0)[...] if 0 else PIERRE2,layer,b=.05,seg=1,rot=(0,90-math.degrees(t),0))
    q.box(w+1.9,.7,.3,0,-av+.25,H_-.12,PIERRE2,layer,b=.06,seg=1);coller(s,lot,q)
    for o_ in(-1,1): s.cbox(o_*(W+larg/4),prof/2-av,larg/4,prof/2,-2,H_*.9)
    s.cbox(0,prof/2-av,W,prof/2,h,H_);s.fin();return s
def banc(s,x,y,a=0): s.prop('petit','banc',x,y,s.sol(x,y),a)
# décors intérieurs allégés : chanfreins à un segment
_bx=P.box
def _box1(s,*a,**k):
    if len(a)<9 and k.get('seg',2)>1: k['seg']=1
    if min(a[:3])<.05: k['b']=0
    return _bx(s,*a,**k)
P.box=_box1
_mk=props.make
def _leger(n):
    """les décors de props.py avec moitié moins de facettes (vus de 3 à 70 m)"""
    o={m:getattr(P,m) for m in('cyl','sph','tor','tube','lathe')};q=lambda v,lo,f=.6:max(lo,int(math.ceil(v*f)))
    P.cyl=lambda s,r,h,*a,**k:o['cyl'](s,r,h,*a,**{**k,'n':q(k.get('n',18),5),'b':0 if r<.12 else k.get('b',.02),'seg':1});P.sph=lambda s,r,*a,**k:o['sph'](s,r,*a,**{**k,'n':q(k.get('n',16),5,.55)});P.tor=lambda s,R,r,*a,**k:o['tor'](s,R,r,*a,**{**k,'n':q(k.get('n',24),6,.6),'m':4})
    def tb(s,p,r,c='#888888',layer=METAL,m=8,closed=False,emit=0,M=None,bend=0): return o['tube'](s,p,r,c,layer,q(m,4,.55),closed,emit,M,0 if bend<.09 else bend)
    P.tube=tb;P.lathe=lambda s,p,*a,**k:o['lathe'](s,p,*a,**{**k,'n':q(k.get('n',24),6,.6)})
    try: return _mk(n)
    finally: [setattr(P,m,f) for m,f in o.items()]
props.make=_leger
def bilan(k):
    for l,g in k.g.items():
        if g.pos: print('   ',l,sum(len(a) for a in g.pos)//3,end='')
    print('  col',{c:len(v) for c,v in k.col.items()})
def alleger(f=.7):
    """moins de facettes sur les rondeurs d'un lieu trop lourd (cumulable une seule fois)"""
    if getattr(P,'_al',0): return
    P._al=1
    for m,c,lo in(('tor','n',8),('tor','m',3),('sph','n',5),('cyl','n',5),('tube','m',3),('lathe','n',8)):
        def g(m=m,c=c,lo=lo):
            o=getattr(P,m)
            def h(s,*a,**k):
                if c in k and k[c]>lo: k[c]=max(lo,int(round(k[c]*f)))
                return o(s,*a,**k)
            setattr(P,m,h)
        g()
def fusion(base,cx=80.,cy=400.):
    """regroupe les morceaux d'un lot exporté en grandes tuiles (moins d'appels de dessin)"""
    J=json.load(open(base+'.json'));b=bytearray(open(base+'.bin','rb').read())
    for l,L in J['lots'].items():
        I=np.frombuffer(b,'<u4',L['ni'],L['i']).reshape(-1,3).copy();p=np.stack([np.frombuffer(b,'<f4',L['n']*L['stride']//4,L['v']).reshape(L['n'],-1)[:,j] for j in range(3)],1);c=p[I].mean(1);o=c.min(0);ex=np.maximum(np.ceil((c.max(0)-o)/[cx,cy,cx]),1);cell=np.zeros(len(I),int)
        for j in range(3): cell=cell*64+np.minimum(((c[:,j]-o[j])/max(1e-6,(c[:,j].max()-o[j]))*ex[j]).astype(int),int(ex[j])-1)
        od=np.argsort(cell,kind='stable');I=I[od];cell=cell[od];cut=np.flatnonzero(np.diff(cell))+1;ch=[]
        for s0,s1 in zip(np.r_[0,cut],np.r_[cut,len(I)]): q=p[I[s0:s1]].reshape(-1,3);lo,hi=q.min(0),q.max(0);ch.append([int(s0)*3,int(s1-s0)*3,*[round(float(v),2) for v in (lo+hi)/2],round(float(np.linalg.norm(hi-lo)/2),2)])
        b[L['i']:L['i']+L['ni']*4]=I.astype('<u4').tobytes();L['chunks']=ch
    open(base+'.bin','wb').write(b);json.dump(J,open(base+'.json','w'),separators=(',',':'),ensure_ascii=False)
    print('  tuiles',{l:len(L['chunks']) for l,L in J['lots'].items()},'triangles',sum(L['ni'] for L in J['lots'].values())//3)
QUAL=dict(b=(12,12),n=(28,32),f=(56,56))[os.environ.get('Q','n')]
def livrer(k,res=1024):
    bilan(k)
    if os.environ.get('SEC')=='1': return
    if os.environ.get('SEC'):      # aperçu géométrique sans cuisson (fichiers x_*)
        k.UV={l:np.zeros((sum(len(a) for a in k.g[l].pos),2)) for l in('ext','int')};k.VC={(l,p):np.full((sum(len(a) for a in k.g[l].pos),3),v) for l in('gros','petit') for p,v in(('Lamp',0.),('Ciel',.9))};n=k.nom;k.nom='x_'+n;k.export();import pack as _pk;fusion(_pk.OUT+k.nom)
        if os.environ['SEC']=='3':     # version provisoire publiée : lumière neutre
            import pack,shutil
            Image.new('RGBA',(8,8),(0,0,0,225)).save(pack.OUT+n+'_lm.webp.tmp','WEBP',lossless=True,exact=True);os.replace(pack.OUT+n+'_lm.webp.tmp',pack.OUT+n+'_lm.webp')
            for e in('.bin','.json'): os.replace(pack.OUT+'x_'+n+e,pack.OUT+n+e)
        return
    import pack;D=pack.OUT;pack.OUT='/tmp/claude-0/s/695267905587/scratchpad/vallee/pub_';k.cuire(res,*QUAL);k.export();fusion(pack.OUT+k.nom);pack.OUT=D
    import shutil
    for e in('.bin','_lm.webp','.json'):
        f='/tmp/claude-0/s/695267905587/scratchpad/vallee/pub_'+k.nom+e
        if os.path.exists(f): shutil.copy(f,D+k.nom+e+'.tmp');os.replace(D+k.nom+e+'.tmp',D+k.nom+e)
    for e in('.bin','.json','_lm.webp'):
        if os.path.exists(D+'x_'+k.nom+e): os.remove(D+'x_'+k.nom+e)
    L=sorted(f[:-5] for f in os.listdir(D) if f.endswith('.json') and not f.startswith(('index','terrain','nature','objets','anciens','essai','nav')) and os.path.exists(D+f[:-5]+'.bin'));json.dump(dict(lots=L,nature=os.path.exists(D+'nature.json')),open(D+'index.json.tmp','w'),separators=(',',':'));os.replace(D+'index.json.tmp',D+'index.json')
