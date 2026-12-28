"""Carrière + galerie, forêt, antenne, pont. python lieux.py [carriere|foret|antenne|pont]"""
from outils import *
from hameau import face
RT='#9a5432'
def hutte(k,x,z,y,yaw,w,d,H,cm,lay,ct,ctl,id,nom,meubles=(),chem=True,hr=None,amb='a_maison',over=.75,porche=0,pilo=0,lum='#ffbe7a',vol=PETD,mousse=0,seed=1):
    """cabane à une pièce, praticable : porte de 1,7 m ouverte au centre de la façade, vraie charpente"""
    s=Site(k,x,z,y,yaw);hr=hr or d*.52;e=.24;X=rond(w,d,.22);V=rond(w-2*e,d-2*e,.12);tr=sg.box(-.85,-d/2-1,.85,-d/2+.8)
    s.ext.slab(rond(w+.5,d+.5,.35),-1.8,.1,PIERRE,ROCHE,b=.08);s.ext.slab(X.difference(V).difference(tr),.1,2.62,cm,lay,b=0);s.ext.slab(X.difference(V),2.62,H,cm,lay,b=0)
    s.int.slab(V.buffer(.06),.0,.14,'#8f6743',PLANCHE,b=0);v2=rond(w-2*e-.02,d-2*e-.02,.12);v3=rond(w-2*e-.14,d-2*e-.14,.1);s.int.slab(v2.difference(v3).difference(tr),.14,2.62,'#b79a72',PLANCHE,b=0);s.int.slab(v2.difference(v3),2.62,H,'#b79a72',PLANCHE,b=0)
    nappe(s.int,[[(-w/2+e,-d/2+e,H-.02),(w/2-e,-d/2+e,H-.02)],[(-w/2+e,d/2-e,H-.02),(w/2-e,d/2-e,H-.02)]],'#7d5c3c',PLANCHE,flip=True)
    for i in range(max(2,int(w/1.5))): s.int.box(.18,d-.55,.2,-w/2+.8+i*(w-1.6)/max(1,int(w/1.5)-1),0,H-.24,BOISF,WOOD,b=0)
    toit(s.ext,w,d,H,hr,ct,over=over,sag=.22,layer=ctl,seed=seed,mousse=mousse,nx=6,nv=4);ctoit(s,w,d,H,hr,over=over)
    for q in(-1,1):
        pignon(s.ext,d,H,hr,q*(w/2-.1),0,.18,cm if lay!=ROCHE else '#8d6240',lay if lay!=ROCHE else PLANCHE);fenetre(s,q*(w/2+.01),.1,1.2,90*q,.95,1.05,vol,lum=.6);fenetre(s,q*(w/2-e-.09),.1,1.2,-90*q,.9,1.0,vole=False,lum=.4,lot='petit')
        if w>4.6: fenetre(s,q*(w/2-.95-.1),-d/2-.02,1.2,0,.7,1.0,vole=False,lum=.7)
    p=s.gros;p.tube([(-.93,-d/2-.02,0),(-.93,-d/2-.02,2.5),(-.5,-d/2-.02,2.78),(.5,-d/2-.02,2.78),(.93,-d/2-.02,2.5),(.93,-d/2-.02,0)],.12,BOISF,WOOD,m=5)
    q=P();q.box(1.5,.08,2.4,.76,0,.14,vol,PLANCHE,b=.02,seg=1);[q.box(1.2,.03,.09,.72,-.05,zz,DRK,METAL,b=0) for zz in(.5,1.9)];coller(s,'petit',q,-.8,-d/2+.3,0,86)
    s.cbox(0,0,w/2+.2,d/2+.2,-1.8,.14);s.cbox(0,d/2-e/2,w/2,e/2,0,H)
    for q in(-1,1): s.cbox(q*(w/2-e/2),0,e/2,d/2,0,H);s.cbox(q*(w/2+.85)/2,-d/2+e/2,(w/2-.85)/2,e/2,0,H)
    s.cbox(0,-d/2+e/2,.85,e/2,2.62,H);s.cbox(0,0,w/2,d/2,H-.04,H+.02)
    if chem: cheminee(s,w*.28,d*.2,H+.2,H+hr+.9,w=.62)
    s.prop('petit','suspension',0,.2,.3);s.lampe(0,.2,2.35,60,lum,0);s.lampe(0,-d/2-1.1,2.3,55,'#ffb066',1);p.sph(.11,1.2,-d/2-.25,2.3,'#ffd6a0',n=7,emit=.9);p.cyl(.15,.07,1.2,-d/2-.25,2.4,DRK,n=7,b=0)
    for m,a,b,r in meubles: s.prop('petit',m,a,b,.14,r)
    s.zone(id,nom,-w/2+.2,-d/2+.2,w/2-.2,d/2-.2,-.3,H,1,amb);s.w_,s.d_,s.H,s.hr=w,d,H,hr;return s
def tas(s,x,y,r,h,c='#8d857a',layer=ROCHE,seed=0,lot='ext'):
    """tas conique irrégulier ; collision en gradins"""
    z=s.sol(x,y);n=14;rn=np.random.default_rng(seed);f=1+.12*np.sin(np.linspace(0,2*math.pi,n+1)*3+seed)+.0;G=np.array([[(x+r*u*f[j]*math.cos(t),y+r*u*f[j]*math.sin(t),z+h*(1-u)**.9*(1+.05*math.sin(j*2.1+u*9))-.25*u) for j,t in enumerate(np.linspace(0,2*math.pi,n+1))] for u in(1.,.8,.58,.36,.16,.02)]);nappe(s.g[lot],G,var(c,G,.18,seed),layer,ferme=True)
    for i in range(4): u=1-(i+.5)/4;s.ccyl(x,y,r*u,z-.4,z+h*(1-u)**.9)
def bloc(s,x,y,sx,sy,sz,a=0,c='#a39a8b',z=None,lot='ext'):
    z=s.sol(x,y)-.12 if z is None else z;s.g[lot].box(sx,sy,sz,x,y,z,c,ROCHE,b=.09,seg=1,rot=(0,0,a));s.cbox(x,y,sx/2,sy/2,z,z+sz,a);return z+sz
def wagonnet(p,x,y,z,a,plein=True):
    q=P();G=np.array([[(u*w_,v*l_,zz) for u,v in((-1,-.7),(-.7,-1),(.7,-1),(1,-.7),(1,.7),(.7,1),(-.7,1),(-1,.7),(-1,-.7))] for w_,l_,zz in((.34,.62,.42),(.5,.8,.6),(.68,.98,1.32),(.72,1.02,1.34))]);nappe(q,G,var(RT,G,.18),PLATE,ferme=True);G=G[::-1]*[.94,.95,1];nappe(q,G,'#5b3a28',PLATE,ferme=True,flip=False)
    q.box(.9,1.5,.12,0,0,.32,DRK,b=0)
    for u in(-.45,.45):
        for v in(-.45,.45): q.cyl(.2,.09,u,v,.2,DRK,axis='x',n=9,b=0)
    if plein:
        for i in range(6): q.box(.42,.42,.32,(-.3,.3,0,-.28,.3,0)[i],(-.6,-.45,-.05,.3,.5,.7)[i],.98+.06*(i%3),'#a39a8b',ROCHE,b=.05,seg=1,rot=(9*i,12*i-20,33*i))
    d=placer(q.data(),x,y,z,a);[l.append(v) for l,v in zip((p.pos,p.nor,p.col,p.lay),d)]
def rails(p,pts,ec=.9,pas=1.1,layer=METAL):
    pts=np.array(pts,float);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];f=lambda s:np.array([np.interp(s,L,pts[:,i]) for i in range(3)]);S=np.linspace(0,L[-1],max(3,int(L[-1]/2.2)));C=np.array([f(s) for s in S]);t=np.gradient(C[:,:2],axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True)
    for o in(-1,1): p.tube(np.c_[C[:,0]-t[:,1]*o*ec/2,C[:,1]+t[:,0]*o*ec/2,C[:,2]+.13],.05,RST,METAL,m=4)
    for s in np.arange(.4,L[-1],pas): c=f(s);d=f(min(s+.3,L[-1]))-f(max(s-.3,0));p.box(ec+.55,.2,.12,c[0],c[1],c[2]-.02,BOISF,WOOD,b=0,rot=(0,0,math.degrees(math.atan2(d[1],d[0]))+90))
def coll_chemin(k,pts,r=1.1): pass
def zpos(x,z,dy=0): return (x,-z,float(T(x,z))+dy)
# ------------------------------------------------------------------ carrière
def carriere():
    k=Pack('vallee_carriere');terrain_occ(k,200,-262,350,-76,4);s=Site(k,282,-186,6,0);p=s.gros;W=lambda x,z:(x-282,-(z+186))
    # grue à tour
    gx,gy=W(299,-197);H=41.;p=s.gros;s.solid('ext',5.2,5.2,1.1,gx,gy,-.4,CON,CONC,a=12,b=.15);treillis(p,(gx,gy,.6),(gx,gy,H),1.7,1.5,2.7,YEL,.075,m=4);s.cbox(gx,gy,.85,.85,.6,H)
    a=math.radians(-158);cx,cy=math.cos(a),math.sin(a);J=lambda t,dz=0,o=0:(gx+cx*t-cy*o,gy+cy*t+cx*o,H+dz)
    p.cyl(1.5,.5,gx,gy,H-.1,DRK,n=16,b=.04);treillis(p,J(1,.9),J(35,.9),1.3,.9,2.8,YEL,.06,m=4);treillis(p,J(-1,.9),J(-12,.9),1.3,1.2,2.8,YEL,.06,m=4);treillis(p,(gx,gy,H+.4),(gx,gy,H+7.5),1.2,.3,2.4,YEL,.07,m=4);s.ccyl(gx,gy,.6,H,H+7.5)
    for t,dz in((33,1.5),(19,1.5),(-11,1.5)): p.tube([(gx,gy,H+7.4),J(t,dz)],.05,DRK,m=4)
    G=np.array([[J(t,1.62,o) for t in np.linspace(1.5,34.8,8)] for o in(-.55,.55)]);nappe(p,G,STL,PLATE,flip=False);nappe(p,G-[0,0,.05],STL,PLATE,flip=True);A=math.degrees(a)
    m_=J(18.2);s.cbox(m_[0],m_[1],17,.6,H+.2,H+1.64,A);m_=J(-6.4);s.cbox(m_[0],m_[1],6,.62,H+.2,H+1.64,A)
    for i in range(3): m_=J(-9-i*1.1);p.box(.95,2.3,2.4,m_[0],m_[1],H-1.5,CON,CONC,b=.08,seg=1,rot=(0,0,A))
    m_=J(-10.1);s.cbox(m_[0],m_[1],1.6,1.15,H-1.5,H+1,A)
    c=J(1.6,-1.9,1.75);p.lathe([(.75,0),(1.05,.25),(1.1,1.5),(.9,2.1),(.3,2.3),(0,2.32)],*c,YEL,n=12);p.lathe([(1.12,.75),(1.13,1.6)],*c,'#bfe6da',n=12,emit=.25);s.ccyl(c[0],c[1],1.05,c[2],c[2]+2.3)
    g=J(26);p.box(1.2,1.2,.4,g[0],g[1],H+.1,DRK,b=.04,seg=1,rot=(0,0,A));zb=9.;[p.tube([(g[0]+o,g[1],H+.1),(g[0]+o*.5,g[1],zb+3.6)],.03,DRK,m=3) for o in(-.3,.3)];p.sph(.35,g[0],g[1],zb+3.4,RED,n=9);p.tor(.24,.07,g[0],g[1],zb+2.9,DRK,rot=(90,0,0),n=10,m=4)
    for u,v in((-1.1,-.8),(1.1,-.8),(1.1,.8),(-1.1,.8)): p.tube([(g[0],g[1],zb+2.8),(g[0]+u,g[1]+v,zb+1.55)],.035,DRK,m=3)
    s.ext.box(2.7,2.,1.6,g[0],g[1],zb,'#b5ab9a',ROCHE,b=.1,seg=1,rot=(0,0,14));s.cbox(g[0],g[1],1.35,1.,zb,zb+1.6,14);s.ent('eclat',g[0]+.8,g[1],zb+2.6,0,id='bloc_pendu');m_=J(34);s.ent('eclat',m_[0],m_[1],H+2.8,0,id='fleche_grue');p.sph(.2,m_[0],m_[1],H+1.9,RED,n=8,emit=1);p.sph(.22,gx,gy,H+7.8,RED,n=8,emit=1);s.lampe(gx,gy-1.5,H-2,160,'#ffb066',1)
    # concasseur
    c=Site(k,263,-201,6,28);p=c.gros;c.ext.slab(rond(8.4,6.6,.6),-1.5,1.2,CON,CONC,b=.12);c.cbox(0,0,4.2,3.3,-1.5,1.2);c.ext.slab(rond(5.2,4.6,.5),1.2,7.2,'#8f5a3c',PLATE,b=.08);c.cbox(0,0,2.6,2.3,1.2,7.2)
    for zz in(2.9,5.2): p.slab(rond(5.45,4.85,.6),zz,zz+.22,RT,METAL,b=.03)
    t=np.linspace(0,math.pi,9);G=np.array([[(-2.9*math.cos(a_),yy,7.15+1.7*math.sin(a_)) for a_ in t] for yy in(-2.7,0,2.7)]);nappe(c.ext,G,var('#4f7d74',G,.2),PLATE)
    for yy,sg_ in((-2.6,-1),(2.6,1)): Q=[(-2.85*math.cos(a_),yy,7.15+1.66*math.sin(a_)) for a_ in t];tri(c.ext,[q for j in range(8) for q in((Q[0],Q[j+1],Q[j]) if sg_>0 else (Q[0],Q[j],Q[j+1]))],'#8f5a3c',PLATE)
    c.cbox(0,0,2.1,2.6,7.2,8.3);c.cbox(0,0,1.1,2.6,8.3,8.8);p.lathe([(.7,0),(1.0,.4),(2.3,2.3),(2.5,2.35),(2.5,2.5),(2.2,2.5),(.8,.5)],4.6,.4,4.4,RT,PLATE,n=10);c.ccyl(4.6,.4,2.2,5.6,6.9);c.ccyl(4.6,.4,1.1,4.4,5.6);[p.tube([(4.6+1.9*math.cos(a_),.4+1.9*math.sin(a_),5.9),(4.6+2.2*math.cos(a_),.4+2.2*math.sin(a_),-.3)],.12,PETD,m=5) for a_ in(.8,2.3,3.9,5.5)];p.tube([(3.7,.4,4.7),(2.4,.2,4.0)],.55,RT,PLATE,m=8)
    p.tor(1.45,.16,-.6,-2.75,3.9,PETD,rot=(90,0,0),n=22,m=6);p.cyl(.28,.5,-.6,-2.75,3.9,DRK,axis='y',n=10,b=0);[p.tube([(-.6,-2.75,3.9),(-.6+1.4*math.cos(a_),-2.75,3.9+1.4*math.sin(a_))],.07,PETL,m=4) for a_ in np.arange(0,6.2,1.047)]
    q0,q1=np.array([-2.2,.3,3.6]),np.array([-13.,1.6,8.2]);treillis(p,q0-[0,0,.5],q1-[0,0,.5],1.1,1.1,2.4,YEL,.05,m=3);a0,b0=c.w(*q0[:2]),c.w(*q1[:2]);passerelle(k,(*a0,q0[2]+6),(*b0,q1[2]+6),1.2,'#3a3833',rails=(0,0),layer=CLOTH,poutre=False)
    for f in(.45,.92): q=q0+(q1-q0)*f;zz=c.sol(q[0],q[1])-.3;[p.tube([(q[0],q[1]+o*.55,q[2]-.6),(q[0]+.2,q[1]+o*1.5,zz)],.1,PETD,m=5) for o in(-1,1)]
    p.cyl(.38,1.4,q1[0],q1[1],q1[2]-.1,DRK,axis='y',n=10,b=0);tas(c,-14.3,1.8,4.6,4.6,'#a39a8b',seed=3);c.ent('eclat',0,0,9.9,0,id='concasseur');c.ent('eclat',-14.3,1.8,c.sol(-14.3,1.8)+5.6,0,id='tas_gravier');c.lampe(-2.5,-3.4,6.4,130,'#ffb066',1);p.sph(.16,-2.5,-2.9,6.5,'#ffd6a0',n=7,emit=1);porte(c,1.3,-2.32,1.2,0,1.0,1.9,PETD,lampe=0);c.fin()
    # voie ferrée, wagonnets, galerie
    V=[(*W(290,-151),0),(*W(289.6,-160),0),(*W(287,-170),0),(*W(281,-180),0),(*W(274,-190),0),(*W(270,-196.5),0)];C=catmull(V,1.6);rails(s.gros,np.c_[C,np.full(len(C),.0)])
    for x_,z_,a_ in((288.4,-165,-15),(279.6,-181.8,-36),(277.9,-184.2,-37)): X,Y=W(x_,z_);wagonnet(s.petit,X,Y,0,a_);s.cbox(X,Y,.72,1.05,0,1.35,a_)
    Q=[(290,152.6,6),(290,146,6),(288.8,136,8.4),(291,127,10.4),(291,118,10.4),(289.2,107,14.4),(290,95,18.7),(290,87.4,19)];galerie(k,Q,[3.6,3.6,3.6,8,8,3.6,3.6,3.6],3.7,'#8a7f70','#6b5a48',3.8,seed=21);q_=k.gros;R_=catmull([q[:2] for q in Q],2.);L_=[np.interp(-r[1],[-q[1] for q in Q],[q[2] for q in Q]) for r in R_];rails(q_,np.c_[R_,L_])
    portail(k,290,-152,6,'z+',3.5,3.6,'#a39a8b',larg=5,sup=2.6,prof=3.,av=.6);portail(k,290,-88,19,'z-',3.5,3.6,'#a39a8b',larg=5,sup=2.2,prof=3.,av=.6)
    for x_,y_,z_ in((288.9,142,9.3),(288.0,132,12.4),(292.6,122.5,13.3),(288.5,110,16.3),(289.2,97,21.2)): k.gros.sph(.13,x_,y_,z_-.25,'#ffd6a0',n=7,emit=1);k.gros.box(.26,.26,.1,x_,y_,z_-.12,DRK,b=0);k.lampe(x_,y_,z_-.55,60,'#ffb066',0)
    for n_,x_,y_,a_ in(('caisse',293.8,125.4,10),('caisse',294,119.6,-8),('baril',293.4,121.2,0),('etagere',288.0,119.0,90),('gravats',288.2,126.0,0)): k.prop('petit',n_,x_,y_,10.4,a_)
    wagonnet(k.petit,290.7,119.6,10.4,4);k.box(290.7,119.6,.72,1.05,10.4,11.75,4);k.ent('spot',293.6,122.9,10.4,90,id='bobine_carriere',type='bobine');k.ent('eclat',289.2,107,16,0,id='galerie');k.zone('galerie','La galerie',286,152,296,88,5,25,1,'a_tunnel')
    # cabane du contremaître, blocs débités, treuil
    h=hutte(k,303.5,-172,6,-90+0,5.6,4.6,2.95,'#8a6a4a',PLANCHE,'#4f7d74',PLATE,'contremaitre','La cabane du contremaître',(('bureau',1.4,1.4,0),('tabouret',1.3,.5,0),('lit_simple',-1.7,.9,0),('armoire_med',.0,1.85,0)),vol=RST,seed=4);h.ent('spot',.2,-.4,.14,0,id='rep_carriere',nom='Le poste du carrier',type='repaire');h.ent('carnet',1.4,1.3,.95,0,id='carriere');h.fin()
    r=random.Random(5)
    for x_,z_,sx,sy,sz,a_ in((285,-207,3.2,2.2,1.9,10),(289,-207.5,2.8,2.1,1.8,-6),(287,-207.3,3.,2.,1.7,4),(279.5,-208,2.4,2.0,1.6,30),(306,-184,2.6,2.2,2.0,-20),(305,-187.5,2.3,1.9,1.4,12),(268,-164,2.8,2.0,1.8,40),(271.5,-162.5,2.2,1.8,1.5,-12),(294.5,-179,2.4,1.8,1.6,64)): X,Y=W(x_,z_);bloc(s,X,Y,sx,sy,sz,a_,r.choice(['#a39a8b','#b5ab9a','#968c7e']),z=1.78 if (x_,z_)==(287,-207.3) else None)
    X,Y=W(266,-176);s.ent('spot',X,Y,.05,-60,id='jeep_carriere',type='jeep');X,Y=W(276,-172);s.ent('spot',X,Y,.05,150,id='garde_carriere',type='garde')
    for x_,z_,t_ in((298,-186,'caisse'),(299.4,-185.4,'caisse'),(273.5,-203,'baril'),(274.6,-202.4,'baril'),(296,-168,'caisse')): X,Y=W(x_,z_);s.ent(t_,X,Y,.02)
    k.ent('patrouille',286,190,6,0,id='carriere',pts=[[286,6.02,-190],[298,6.02,-189],[298,6.02,-176],[286,6.02,-162],[273,6.02,-170],[270,6.02,-186]]);x,z=310,-222;k.ent('eclat',x,-z,float(T(x,z))+1.1,0,id='gradin_haut');lampadaire(k,267,-181,120,6.);lampadaire(k,294,-160,-120,6.);k.zone('carriere','La carrière',226,250,330,130,0,90,0,'a_carriere')
    x,z,_,y,_=PADS['relais_c'];relais(k,x,z,y,70,'carriere');s.fin();livrer(k,1024)
# ------------------------------------------------------------------ forêt
def menhir(p,h,w,e,seed,c='#8b8f86'):
    r=np.random.default_rng(seed);n=9;U=np.linspace(0,1,7);f=r.uniform(0,6.28,4);t=np.linspace(0,2*math.pi,n+1)
    G=np.array([[(math.copysign(abs(math.cos(a))**.7,math.cos(a))*w/2*(1-.42*u**2.2)*(1+.07*math.sin(a*3+f[0]+u*4))+.16*u*math.sin(f[1])*h*.3,math.copysign(abs(math.sin(a))**.7,math.sin(a))*e/2*(1-.45*u**2)*(1+.08*math.sin(a*2+f[2]+u*5)),-.8+u*(h+.8)+.18*math.cos(a+f[3])*u) for a in t] for u in U]);G[:,-1]=G[:,0];T_=G[-1].mean(0)+[0,0,.12];G=np.concatenate([G,np.broadcast_to(T_,(1,n+1,3))+(G[-1:]-T_)*.05]);nappe(p,G,var(c,G,.2,seed,.10),ROCHE,ferme=True);return G
def couronne(p,ms,cx,cl,L,seed=3):
    """feuillage de nature.py dans un lot (repère Blender, deux faces)"""
    import nature as nt
    g=nt.G();r=np.random.default_rng(seed);f=lambda c:np.array([c[0],c[2],-c[1]]);ctr=np.mean([f(m[0]) for m in ms],0)
    for c,rr,k in ms: nt.coeur(g,f(c),np.array(rr)*.78,nt.hx(cx)*.5,0,7,2);nt.feuilles(g,f(c),rr,k,L,L*.6,nt.hx(cx),nt.hx(cl),r,ctr)
    V,T_=g.data();b=lambda q:np.stack([q[:,0],-q[:,2],q[:,1]],1);P_,N,C=b(V[:,:3])[T_.ravel()],b(V[:,3:6])[T_.ravel()],V[:,6:9][T_.ravel()]
    tri(p,P_,C,HERBE,N);R=lambda a:a.reshape(-1,3,3)[:,::-1].reshape(-1,3);n=len(ms)*28*3;m=np.repeat(np.array([True]*len(T_)),3);tri(p,R(P_),R(C),HERBE,R(N))
def foret():
    k=Pack('vallee_foret');terrain_occ(k,190,60,360,250,4)
    # cabane de Soline
    x,z,_,y,_=PADS['cabane'];h=hutte(k,x,z,y,205,6.2,5.2,2.95,'#7a5638',PLANCHE,'#5f7a3c',TERRE,'cabane','La cabane de Soline',(('lit_simple',-1.9,1.3,0),('table_ronde',1.4,.9,0),('fauteuil',.2,1.7,10),('etagere',2.45,-.9,-90)),hr=3.2,mousse=.55,vol='#8a3f34',seed=6)
    h.ent('spot',1.4,.9,.9,0,id='boite_a_musique',type='boite');k.ents.insert(0,k.ents.pop());h.ent('spot',-.4,-.3,.14,180,id='rep_foret',nom='La cabane de Soline',type='repaire');h.ent('carnet',2.4,-1.0,1.25,0,id='foret');h.ent('eclat',0,0,h.H+h.hr+1.,0,id='faite_cabane')
    p=h.gros
    for q in(-2.6,2.6): p.tube([(q,-4.3,-.4),(q*.98,-4.25,1.4),(q*1.02,-4.2,2.35)],[.13,.11,.10],BOISF,WOOD,m=6);h.ccyl(q,-4.25,.12,-.4,2.4)
    G=np.array([[(-3.2+6.4*i/6,-4.6+1.95*j/3,2.42+.62*j/3-.08*math.sin(math.pi*i/6)) for i in range(7)] for j in range(4)]);nappe(h.ext,G,var('#5f7a3c',G,.2,2,.4),TERRE);nappe(h.ext,G-[0,0,.12],BOISF,WOOD,flip=True);[nappe(h.ext,np.array([Q_,Q_-[0,0,.12]]),BOISF,WOOD,flip=f_) for Q_,f_ in((G[0],True),(G[:,0],False),(G[:,-1],True))];h.ext.slab(rond(6.2,2.1,.2,0,-3.65),-1.2,.08,'#8d6240',PLANCHE,b=.02);h.cbox(0,-3.65,3.1,1.05,-1.2,.08);h.crampe(0,-4.5,0,-2.6,6.2,2.42,3.05)
    p.tube([(2.6,-4.2,2.2),(-2.6,-4.2,2.2)],.05,BOISF,WOOD,m=4)      # carillon de bouteilles et de clés
    for i in range(9): u=-2.1+i*.52;L=.35+.25*((i*7)%4)/3;p.tube([(u,-4.2,2.2),(u,-4.2,2.2-L)],.01,CRM,CLOTH,m=3);p.lathe([(.0,0),(.06,.02),(.065,.16),(.025,.22),(.025,.3)],u,-4.2,1.92-L,('#4f8f86','#8a5a2c','#7fae6a')[i%3],n=6,emit=.12)
    h.prop('petit','banc',-1.7,-3.4,.08,0);[h.petit.cyl(.14,.6,3.6+.0,-1.+(i%5)*.3+(i//5%2)*.15,.12+(i//5)*.26,('#a9794a','#8d6240')[i%2],WOOD,axis='x',n=6,b=0) for i in range(14)];h.cbox(3.6,-.35,.35,.85,-.3,.9)
    cloture(h,[(4.6,-6.5),(6.4,-3),(6.4,2.5),(3.2,5.6),(-3,5.6)]);cloture(h,[(-4.8,4.6),(-6.4,1),(-5.6,-5.4),(-2.2,-7.6)])
    r=random.Random(8)
    for i in range(26): t=r.uniform(0,6.28);d=r.uniform(4.2,5.4);u,v=d*math.cos(t),d*math.sin(t)*.95;(abs(u)<1.6 and v<0) or h.petit.sph(.16+.1*r.random(),u,v,h.sol(u,v)+.1,r.choice(['#c96a4a','#d9b04a','#8a6aa8','#6f8f4e','#5c7a3a']),CLOTH,n=5)
    h.fin()
    # le cercle : neuf pierres
    x,z,_,y,_=PADS['clairiere'];s=Site(k,x,z,y,0);R=9.5
    for i in range(9):
        a=math.radians(90+i*40);hh=(3.4,2.9,3.8,3.1,4.6,3.3,3.9,2.8,1.9)[i];q=P();G=menhir(q,hh,1.5+.25*(i%3),.85,30+i,('#8b8f86','#7f857c','#979a8e')[i%3])
        n=22;sp=[(.05+.36*(j/n))*np.array([math.cos(j*.62),0,math.sin(j*.62)])+[.02,-.52,1.55] for j in range(n)]
        sp=[(u[0],-(.47-.06*(u[2]-1.)),u[2]) for u in sp];q.tube(sp,.035,'#58f5c6',CLOTH,m=3,emit=1. if i==8 else .55)
        X,Y=R*math.cos(a),R*math.sin(a);coller(s,'ext' if 0 else 'gros',q,X,Y,s.sol(X,Y),math.degrees(a)-90+(8*math.sin(i*3)));s.cbox(X,Y,.72+.1*(i%3),.42,-.8,hh+s.sol(X,Y),math.degrees(a)-90)
        if i in(4,2): s.ent('eclat',X,Y,hh+s.sol(X,Y)+1.,0,id='pierre%d'%i)
    a=math.radians(90+8*40);s.ent('spot',(R-1.6)*math.cos(a),(R-1.6)*math.sin(a),s.sol((R-1.6)*math.cos(a),(R-1.6)*math.sin(a)),math.degrees(a)+90,id='pierres_neuvieme',type='pierres')
    s.gros.lathe([(1.9,-.4),(1.9,.32),(1.65,.42),(1.55,.36),(0,.30)],0,0,s.sol(0,0),'#7f857c',ROCHE,n=22);s.gros.tor(1.2,.035,0,0,s.sol(0,0)+.36,'#58f5c6',CLOTH,n=26,m=3,emit=.7);s.ccyl(0,0,1.8,-.4,s.sol(0,0)+.36);s.lampe(0,0,1.6,90,'#58f5c6',1,r=.6)
    for i in range(14): a=i*2.4;d=3.2+(i%5)*.95;u,v=d*math.cos(a),d*math.sin(a);s.petit.lathe([(.03,0),(.035,.16),(.13,.2),(.09,.3),(0,.33)],u,v,s.sol(u,v),('#d8c9a8','#c96a4a')[i%2],CLOTH,n=6,emit=.15)
    s.zone('cercle','Le cercle des neuf pierres',-14,-14,14,14,-4,12,0,'a_foret');s.fin()
    # tour de guet : quatre fûts cintrés, deux volées, cabine octogonale
    x,z,_,y,_=PADS['guet'];s=Site(k,x,z,y,20);p=s.gros;Ht=13.4
    for a in(-1,1):
        for b in(-1,1): zz=s.sol(a*2.9,b*2.9)-.5;q=[(a*2.9,b*2.9,zz),(a*2.35,b*2.35,5),(a*2.1,b*2.1,9.5),(a*2.25,b*2.25,Ht)];p.tube(q,[.26,.22,.2,.19],BOISF,WOOD,m=7);ctube(k,[(*s.w(*u[:2]),u[2]+s.Z) for u in q],.2,0,2.4)
    for zz,w in((4.2,2.44),(8.6,2.14)):
        for i in range(4): c1,c2=[((-1,-1),(1,-1),(1,1),(-1,1))[j%4] for j in(i,i+1)];p.tube([(c1[0]*w,c1[1]*w,zz),(c2[0]*w,c2[1]*w,zz)],.1,BOISF,WOOD,m=5);p.tube([(c1[0]*w,c1[1]*w,zz),(c2[0]*w*.95,c2[1]*w*.95,zz+4.0)],.08,BOISC,WOOD,m=4)
    Z=s.Z;f=lambda u,v,h_:(*s.w(u,v),Z+h_)
    escalier(k,f(-1.2,-6.2,s.sol(-1.2,-6.2)),f(-1.2,1.1,4.3),1.3,BOISC,marche=PLANCHE);p.box(4.4,1.5,.14,0,1.75,4.16,BOISC,PLANCHE,b=0);s.cbox(0,1.75,2.2,.75,4.0,4.3);escalier(k,f(1.2,1.1,4.3),f(1.2,-5.6,8.8),1.3,BOISC,marche=PLANCHE);p.box(4.0,1.4,.14,0,-6.2,8.66,BOISC,PLANCHE,b=0);s.cbox(0,-6.2,2.0,.7,8.5,8.8);[p.tube([(q,-6.2,8.6),(q*.9,-2.2,6.2)],.09,BOISF,WOOD,m=4) for q in(-1.7,1.7)]
    escalier(k,f(-1.2,-5.6,8.8),f(-1.2,-3.2,Ht+.0),1.3,BOISC,marche=PLANCHE);O=sg.Point(0,0).buffer(3.6,quad_segs=2);p.slab(O,Ht-.16,Ht,BOISC,PLANCHE,b=0);s.ccyl(0,0,3.45,Ht-.3,Ht)
    n=8;V_=[(3.45*math.cos(i*math.pi/4),3.45*math.sin(i*math.pi/4)) for i in range(9)]
    for i in range(8):
        a,b=V_[i],V_[i+1];m_=((a[0]+b[0])/2,(a[1]+b[1])/2);p.tube([(*a,Ht),(a[0]*.92,a[1]*.92,Ht+2.7)],.09,BOISF,WOOD,m=5)
        if i==5: continue
        A=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));L=math.hypot(b[0]-a[0],b[1]-a[1]);p.box(L,.08,.95,*m_,Ht,('#6b7f4a','#7a5638')[i%2],PLANCHE,b=0,rot=(0,0,A));p.box(L+.1,.2,.08,*m_,Ht+.95,BOISF,WOOD,b=0,rot=(0,0,A));s.cbox(*m_,L/2,.06,Ht,Ht+1.,A,2)
    Q=np.array([[(rr*math.cos(t),rr*math.sin(t),zz) for t in np.linspace(0,2*math.pi,17)] for rr,zz in((4.5,Ht+2.35),(3.4,Ht+2.95),(2.,Ht+4.1),(.8,Ht+5.5),(.05,Ht+6.7))]);nappe(s.ext,Q,var('#6b7a45',Q,.2,2,.3),PLANCHE,ferme=True);nappe(s.ext,Q-[0,0,.1],BOISF,PLANCHE,ferme=True,flip=True);s.ccyl(0,0,3.6,Ht+2.7,Ht+3.0);s.ccyl(0,0,2.1,Ht+3.,Ht+4.2);s.ccyl(0,0,.8,Ht+4.2,Ht+6.4)
    s.ent('eclat',0,0,Ht+7.6,0,id='tour_guet');s.ent('spot',0,.6,Ht,0,id='guetteur',type='garde');s.lampe(0,0,Ht+2.4,110,'#ffc98a',1);p.sph(.14,0,0,Ht+2.45,'#ffd6a0',n=8,emit=1);s.prop('petit','tabouret',1.6,1.2,Ht,0);s.ent('spot',1.9,-.2,Ht,90,id='vue_foret',type='vue');s.fin()
    # cabane dans l'arbre et sa passerelle de corde
    x,z,_=S_['cabane_arbre'];y=float(T(x,z));s=Site(k,x,z,y,0);p=s.gros;p.tube([(0,0,-.8),(.1,0,3),(-.1,.15,7),(.1,0,11.5)],[1.15,.85,.75,.5],'#6b4e39',ECORCE,m=10);s.ccyl(0,0,.85,-.8,11.5)
    for a in range(5): t=a*1.257+.3;p.tube([(0,0,.5),(1.1*math.cos(t),1.1*math.sin(t),.1),(2.1*math.cos(t),2.1*math.sin(t),-.5)],[.45,.3,.1],'#6b4e39',ECORCE,m=6);p.tube([(0,0,9.5+a*.35),(1.9*math.cos(t),1.9*math.sin(t),11+a*.3),(3.3*math.cos(t),3.3*math.sin(t),11.6+a*.35)],[.32,.2,.08],'#6b4e39',ECORCE,m=5)
    couronne(p,[((2.9*math.cos(a*.9) if a else 0,2.9*math.sin(a*.9) if a else 0,12.3+.6*math.sin(a*2.) if a else 14.),(1.9,1.35,1.9) if a else (2.5,1.7,2.5),62) for a in range(8)],'#3c5228','#7f9a4a',.62)
    s.ccyl(0,0,3.8,11.6,14);Pt=sg.Point(0,0).buffer(3.1,quad_segs=3);p.slab(Pt,5.4,5.55,BOISC,PLANCHE,b=0);D_=[(3.1*math.cos(t),3.1*math.sin(t),5.4) for t in np.linspace(0,2*math.pi,13)];tri(p,[v for i in range(12) for v in((0,0,5.4),D_[i+1],D_[i])],BOISF,PLANCHE);s.ccyl(0,0,3.0,5.35,5.55);[p.tube([(2.7*math.cos(t),2.7*math.sin(t),5.4),(.7*math.cos(t),.7*math.sin(t),3.2)],.1,BOISF,WOOD,m=5) for t in np.arange(0,6.2,1.047)]
    for i in range(9): t=-1.2+i*.62;q=(2.95*math.cos(t),2.95*math.sin(t));p.tube([(*q,5.5),(*q,6.5)],.05,BOISF,WOOD,m=4)
    p.tube([(2.95*math.cos(-1.2+i*.31),2.95*math.sin(-1.2+i*.31),6.45) for i in range(17)],.04,CRM,CLOTH,m=4);Q=np.array([[(rr*math.cos(t),rr*math.sin(t),zz) for t in np.linspace(0,2*math.pi,13)] for rr,zz in((3.2,8.0),(1.9,8.9),(.6,10.0))]);nappe(p,Q,'#a5603a',CLOTH,ferme=True);nappe(p,Q-[0,0,.03],'#7d4630',CLOTH,ferme=True,flip=True);[p.tube([(1.6,.9+i*0,-.2+.45*i),(2.3,.9,-.2+.45*i)],.035,BOISC,WOOD,m=4) for i in range(13)];[p.tube([(q,.9,-.6),(q,.9,5.5)],.03,CRM,CLOTH,m=3) for q in(1.65,2.25)];s.ent('eclat',1.6,-1.2,6.5,0,id='arbre');s.ent('spot',-1.7,.6,5.55,0,id='cabane_haute',type='vue');s.lampe(0,-1.4,7.5,60,'#ffb066',1);s.fin()
    x,z,_,y,_=PADS['parking_f'];s=Site(k,x,z,y,0);[bloc(s,u,v,.5,2.4,.45,a,BOISC) for u,v,a in((5.6,1.5,8),(4.4,-4,-50),(-1.,6.2,85))];s.ent('spot',1.5,.5,.05,120,id='jeep_foret',type='jeep');s.ent('spot',-3,2.5,s.sol(-3,2.5),200,id='garde_foret',type='garde');s.ent('caisse',3.6,3.6,s.sol(3.6,3.6));s.ent('caisse',4.6,3.2,s.sol(4.6,3.2));s.ent('baril',2.7,4.6,s.sol(2.7,4.6));s.fin();lampadaire(k,x-5.5,z-4,-45)
    k.zone('foret','La forêt des Sourds',180,-70,360,-260,0,90,0,'a_foret');x,z,_,y,_=PADS['relais_f'];relais(k,x,z,y,-110,'foret');livrer(k,1024)
# ------------------------------------------------------------------ antenne
def antenne():
    k=Pack('vallee_antenne');terrain_occ(k,-20,-460,110,-350,4);x,z,_,y,_=PADS['antenne'];s=Site(k,x,z,y,0);p=s.gros;Lm=[]
    for i in range(3):
        a=math.radians(90+i*120);c,q=math.cos(a),math.sin(a);pr=[(7.2,-.6),(6.6,1.2),(4.4,6.5),(2.6,13.),(1.45,20.),(1.0,27.),(.72,33.6)];pts=[(c*r,q*r,h) for r,h in pr];p.tube(pts,[.52,.46,.38,.32,.26,.2,.16],PET if i else PETL,m=9,bend=0);ctube(k,[(*s.w(*u[:2]),u[2]+s.Z) for u in pts],.34,0,1.6);s.ext.lathe([(1.5,-1.4),(1.5,.35),(1.2,.6),(.6,.7),(0,.7)],c*7.1,q*7.1,0,CON,CONC,n=14);s.ccyl(c*7.1,q*7.1,1.4,-1.4,.65)
        b=math.radians(90+(i+1)*120);c2,q2=math.cos(b),math.sin(b)
        for (r0,h0),(r1,h1) in zip(pr[1:],pr[2:]):
            hm=(h0+h1)/2;p.tube([(c*r0,q*r0,h0),(c2*r1,q2*r1,h1)],.075,PETD,m=4);p.tube([(c2*r0,q2*r0,h0),(c*r1,q*r1,h1)],.075,PETD,m=4);p.tube([(c*r1,q*r1,h1),(c2*r1,q2*r1,h1)],.07,PETD,m=4)
        # haubans
        t=a+math.radians(60);e=(16.5*math.cos(t),16.5*math.sin(t));zz=s.sol(*e);p.tube([(math.cos(t)*.6,math.sin(t)*.6,27.),(*e,zz+.2)],.035,DRK,m=3);p.tube([(math.cos(t)*1.,math.sin(t)*1.,20.),(e[0]*.86,e[1]*.86,s.sol(e[0]*.86,e[1]*.86)+.2)],.035,DRK,m=3);[p.box(.9,.9,.7,e[0]*f,e[1]*f,s.sol(e[0]*f,e[1]*f)-.35,CON,CONC,b=.08,seg=1) for f in(1,.86)]
    # plates-formes rondes, garde-corps, échelle
    for zz,R in((13.,5.2),(26.8,3.0)):
        O=sg.Point(0,0).buffer(R,quad_segs=6).difference(sg.box(-.7,-R+.5,.7,-R+2.0) if R>4 else sg.box(-.6,-R+.35,.6,-R+1.45));p.slab(O,zz-.12,zz,STL,PLATE,b=0);p.tor(R,.13,0,0,zz-.08,OCR,n=26,m=4);s.ccyl(0,0,R,zz-.2,zz);n=16;[p.tube([(R*.97*math.cos(t),R*.97*math.sin(t),zz),(R*.97*math.cos(t),R*.97*math.sin(t),zz+1.05)],.035,PETD,m=4) for t in np.linspace(0,2*math.pi,n+1)[:-1]];[p.tor(R*.97,.035,0,0,zz+h_,PETD,n=26,m=4) for h_ in(.55,1.05)]
        k.arc_col(*s.w(0,0),R*.95,R*.99,-70,250,zz+s.Z,zz+s.Z+1.05,3,20);[p.tube([(R*.85*math.cos(t),R*.85*math.sin(t),zz-.1),(R*.42*math.cos(t),R*.42*math.sin(t),zz-R*.55)],.07,PETD,m=4) for t in np.arange(.5,6.5,1.047)]
    echelle(k,*s.w(0,-4.0),s.Z,s.Z+14.2,180);echelle(k,*s.w(0,-1.95),s.Z+13,s.Z+27.9,180)
    # paraboles, cornets, tête
    def para(h,a,R,inc,c,d):
        q=P();u=np.linspace(0,1,5);q.lathe([(0,.32*R)]+[(R*v,.32*R*v*v) for v in u[1:]][0:0]+[(R*v,.32*R*v*v) for v in u[::-1]],0,0,0,c,METAL,n=22);q.lathe([(R*v,.32*R*v*v-.05) for v in u]+[(R*1.03,.32*R)],0,0,0,'#b9b2a0',METAL,n=22);[q.tube([(R*.8*math.cos(t),R*.8*math.sin(t),.2*R),(0,0,.85*R)],.03,DRK,m=3) for t in(0,2.09,4.19)];q.sph(.1*R+.06,0,0,.85*R,OCR,n=8)
        D=q.data();E=np.array(Euler((math.radians(90-inc),0,0)).to_matrix());D[0]=D[0]@E.T;D[1]=D[1]@E.T;t=math.radians(a-90);coller(s,'gros',D,d*math.cos(t),d*math.sin(t),h,a);p.tube([(d*math.cos(t),d*math.sin(t),h),(.6*math.cos(t),.6*math.sin(t),h-.2)],.12,PETD,m=5);s.ccyl((d+.4*R)*math.cos(t),(d+.4*R)*math.sin(t),R*.75,h-R*.8,h+R*.8)
    para(17.2,15,2.5,12,CRM,2.6);para(17.8,150,1.8,5,'#dfe6e0',2.4);para(22.6,-95,1.5,20,CRM,2.0);para(30.2,60,1.15,0,'#dfe6e0',1.3);para(30.4,-150,1.0,10,CRM,1.3)
    p.lathe([(.95,33.4),(1.05,33.6),(1.05,33.8),(.4,33.95),(.14,34.4),(.10,38.5),(0,38.6)],0,0,0,PETD,n=12);s.ccyl(0,0,1.05,33.3,33.85);s.ccyl(0,0,.12,33.85,38.5,2);p.sph(.24,0,0,38.7,RED,n=9,emit=1);p.sph(.18,0,-1.05,33.9,RED,n=8,emit=1);s.lampe(0,0,38.7,220,'#ff5a3c',1);s.ent('spot',0,-.55,33.85,0,id='cerf_volant',type='cerf');k.ents.insert(0,k.ents.pop())
    for i in range(7): t=.2+i*.13;p.box(.32,.03,.22,.35+.55*i,-.6-.12*i,33.6-1.1*i-.4*math.sin(i*1.9),(OCR,CRM,RED)[i%3],CLOTH,b=0,rot=(0,20*math.sin(i),30*i))
    p.tube([(.2,-.55,34.),(1.2,-.8,32.6),(2.6,-1.1,30.2),(4.2,-1.4,27.6)],.015,CRM,CLOTH,m=3)
    s.ent('eclat',2.6,2.6,14.1,0,id='plateforme');s.ent('eclat',0,2.2,27.9,0,id='plateforme_haute');s.lampe(0,-3,16,150,'#ffb066',1)
    # aire d'hélicoptère
    G=np.array([[(7.5+r*math.cos(t),9.5+r*math.sin(t),.12-.0*r) for t in np.linspace(0,2*math.pi,33)] for r in(0,3.2,3.7,4.6,5.2)]);C=np.array([[hexc('#7d827b' if i in(0,3) else (OCR if i in(1,) else '#7d827b')) for j in range(33)] for i in range(5)]);[nappe(s.ext,G[i:i+2],np.repeat(C[i:i+1],2,0),ROUTE,flip=True) for i in range(4)];s.ext.lathe([(5.5,-2.2),(5.5,.05),(5.2,.12)],7.5,9.5,0,CON,CONC,n=30);s.ccyl(7.5,9.5,5.3,-2.2,.12);[s.gros.sph(.13,7.5+5.3*math.cos(t),9.5+5.3*math.sin(t),.2,'#58f5c6',n=6,emit=1) for t in np.arange(0,6.2,.785)];s.lampe(7.5,9.5,2.5,60,'#58f5c6',1)
    # refuge
    h=hutte(k,24.5,-392.5,y,face(24.5,-392.5,40,-400),6.4,5.2,3.0,'#8d8778',ROCHE,'#4b5a5e',TUILE,'refuge','Le refuge',(('lit_simple',-2.0,1.2,0),('lit_simple',2.0,1.2,180),('table_ronde',0,1.1,0),('casier',-2.4,-1.2,90),('caisse',2.3,-1.3,12)),hr=3.6,vol=RED,seed=9,over=.6);h.ent('spot',0,-.6,.14,0,id='rep_antenne',nom="Le refuge de l'antenne",type='repaire');h.ent('carnet',0,1.1,.9,0,id='antenne');h.fin();h.ent('eclat',0,0,h.H+h.hr+1,0,id='refuge');h.ent('baril',4.6,-2.2,h.sol(4.6,-2.2));h.ent('caisse',4.4,-.8,h.sol(4.4,-.8))
    # passerelle du vide, belvédère suspendu
    a,b=(22.5,402.,150),(3.0,407.5,150.6);passerelle(k,a,b,1.9,STL,layer=PLATE);d=np.array(b)-a
    for f in(.35,.7): q=np.array(a)+d*f;g=float(T(q[0],-q[1]));treillis(k.gros,(q[0],q[1],g-.5),(q[0],q[1],q[2]-.3),1.5,.9,2.6,'#a65a34',.05,m=3);k.box(q[0],q[1],.55,.55,g-.5,q[2]-.3)
    O=sg.Point(b[0]-2.6,b[1]+.7).buffer(3.2,quad_segs=5);k.gros.slab(O,150.45,150.6,STL,PLATE,b=0);k.cyl(b[0]-2.6,b[1]+.7,3.1,150.3,150.6);c=(b[0]-2.6,b[1]+.7);g=float(T(c[0],-c[1]));k.gros.lathe([(.9,g-1),(.55,g+4),(.5,148),(2.6,150.4)],c[0],c[1],0,CON,CONC,n=12);k.cyl(c[0],c[1],.6,g-1,150.3);ts=np.linspace(math.radians(5),math.radians(325),15);garde(k.gros,[(c[0]+3.05*math.cos(t),c[1]+3.05*math.sin(t),150.6) for t in ts],pas=9);k.arc_col(c[0],c[1],3.0,3.12,5,325,150.6,151.65,3,20)
    q=P();q.lathe([(.05,-.5),(.12,.0),(.3,.9),(.75,1.5),(.8,1.52),(.3,1.0),(0,.2)],0,0,1.6,YEL,n=14,rot=(-75,0,90));q.cyl(.07,1.6,0,0,0,DRK,n=6,b=0);k.put('gros',q,c[0]-1.4,c[1]+.6,150.6,0);k.ent('eclat',c[0],c[1],148.9-3.4,0,id='sous_belvedere');k.ent('spot',c[0]-.6,c[1]-1,150.6,90,id='vue_antenne',type='vue')
    # escalier et mains courantes vers le relais
    P1=[(57.,394.5),(60.5,392.6),(64.5,390.2)];pt=[(u,v,float(T(u,-v))+.05) for u,v in P1];garde(k.gros,[(u+1.2,v+1.3,float(T(u+1.2,-v-1.3))) for u,v in P1],c='#a65a34')
    s.ent('spot',-4,-9,s.sol(-4,-9),200,id='garde_antenne',type='garde');s.ent('spot',9,-6,s.sol(9,-6),200,id='garde_antenne2',type='garde');k.ent('patrouille',34,390,y,0,id='antenne',pts=[[u,round(float(T(u,v)),2)+.02,v] for u,v in((32,-391),(48,-391),(51,-400),(33,-409),(29,-401))]);s.ent('caisse',11,1,s.sol(11,1));s.ent('caisse',10.2,2.1,s.sol(10.2,2.1));s.ent('baril',-10,-8,s.sol(-10,-8));lampadaire(k,34,-387,20);lampadaire(k,53,-404,-70)
    k.zone('antenne',"L'antenne",-10,450,95,360,100,260,0,'a_vent');s.fin();x,z,_,y,_=PADS['relais_a'];relais(k,x,z,y,-60,'antenne');livrer(k,1024)
# ------------------------------------------------------------------ pont, poste-frontière, tunnel
def pont():
    k=Pack('vallee_pont');terrain_occ(k,-300,360,-70,480,4);Y=-421.;x0,x1=-205.,-115.;xa,xb=-196.,-124.;zt=9.06;zd=lambda x:zt+1.1*math.sin(math.pi*min(1,max(0,(x-x0)/(x1-x0))));p=k.gros
    X=np.linspace(x0,x1,19);pr=[(-3.9,.16),(-3.0,.16),(-2.95,.0),(0,.05),(2.95,.0),(3.0,.16),(3.9,.16)];G=np.array([[(x,Y+o,zd(x)+h) for x in X] for o,h in pr]);C=np.array([[hexc('#8d857a' if i in(0,5,1) else '#6f6c66') for x in X] for i in range(7)]);nappe(k.ext,G[:2],var('#a08a68',G[:2],.1),PLANCHE);nappe(k.ext,G[2:5],var('#77736b',G[2:5],.12),ROUTE);nappe(k.ext,G[5:],var('#a08a68',G[5:],.1),PLANCHE);nappe(k.ext,G[1:3],'#8d857a',CONC);nappe(k.ext,G[4:6],'#8d857a',CONC)
    B=G[[0,6]]*1.;B[:,:,2]-=.75;nappe(k.ext,B,'#4d5a55',PLATE,flip=True)
    for o,f in((-3.9,False),(3.9,True)): E=np.array([[(x,Y+o,zd(x)+h) for x in X] for h in(.16,-.6)]);nappe(k.ext,E,RT,PLATE,flip=not f);garde(p,[(x,Y+o*.985,zd(x)+.16) for x in X],pas=5.2)
    for a,b in zip(X,X[1:]):
        lo,hi=((a,zd(a)),(b,zd(b))) if zd(b)>zd(a) else ((b,zd(b)),(a,zd(a)));k.rampe(lo[0],Y,hi[0],Y,7.8,lo[1],hi[1]+.001);m=(a+b)/2;k.box(m,Y,(b-a)/2,3.9,lo[1]-.75,lo[1]-.01)
        for o in(-1,1): k.box(m,Y+o*3.85,(b-a)/2,.06,lo[1],hi[1]+1.15,0,3);k.box(m,Y+o*3.45,(b-a)/2,.45,lo[1]-.2,lo[1]+.16)
    for x in X[1:-1:2]: p.box(.25,7.4,.4,x,Y,zd(x)-1.1,'#4d5a55',METAL,b=0);p.tube([(x,Y-3.6,zd(x)-.8),(x,Y,zd(x)-2.0),(x,Y+3.6,zd(x)-.8)],.08,'#4d5a55',METAL,m=4)
    # pylônes de pierre
    H=20.
    for xp in(xa,xb):
        s=Site(k,xp,-Y,9.,0)
        for o in(-1,1): z0=min(s.sol(0,o*4.9),s.sol(2,o*4.9),s.sol(-2,o*4.9))-2;s.ext.slab(rond(4.4,2.9,.5,0,o*5.5),z0,1.4,PIERRE,ROCHE,b=.15);s.ext.box(3.2,2.0,H-1.4,0,o*5.4,1.4,'#a89a80',ROCHE,b=.22,seg=1,taper=.72);s.cbox(0,o*5.5,2.2,1.45,z0,1.4);s.cbox(0,o*5.4,1.5,.95,1.4,H*.5);s.cbox(0,o*5.4,1.25,.8,H*.5,H);s.gros.lathe([(1.5,0),(1.6,.35),(1.2,.6),(.8,1.6),(.2,2.6),(0,2.7)],0,o*5.4,H-.1,'#2f6f68',PLATE,n=12);s.ccyl(0,o*5.4,1.2,H,H+1.);s.ccyl(0,o*5.4,.6,H+1,H+2.4);p.sph(.26,xp,Y+o*5.4,9+H+2.8,'#ffd6a0',n=8,emit=.8)
        A=sg.box(-5.4,H-6.4,5.4,H-1.2).difference(sa.scale(sg.Point(0,H-6.4).buffer(1,quad_segs=8),4.3,3.6));d=dresse(plaque(A,1.5,'#a89a80',ROCHE,b=.08));coller(s,'ext',d,0,0,0,90);s.cbox(0,0,.75,4.8,H-3.0,H-1.2);coller(s,'gros',dresse(plaque(sg.Point(0,0).buffer(1.1,quad_segs=6),1.72,OCR,METAL,b=.05)),0,0,H-2.3,90);s.lampe(0,0,6.5,160,'#ffb066',1);s.fin()
    # câbles et suspentes
    zc=lambda x:9+H-.6-(9+H-.6-(zt+3.0))*(1-((x-(xa+xb)/2)/((xb-xa)/2))**2)
    for o in(-5.4,5.4):
        c=[(x,Y+o*(1-.24*(1-((x-(xa+xb)/2)/36.)**2)),zc(x)) for x in np.linspace(xa,xb,17)];p.tube([(xa-19,Y+o*1.12,float(T(xa-19,-Y-o*1.12))+.3)]+c+[(xb+17,Y+o*1.12,float(T(xb+17,-Y-o*1.12))+.3)],.17,RT,m=6)
        ctube(k,c,.2,0,2.4)
        for x in np.linspace(xa,xb,17)[1:-1]: u=(x-(xa+xb)/2)/36.;yy=Y+o*(1-.24*(1-u*u));p.tube([(x,yy,zc(x)),(x,Y+math.copysign(3.9,o),zd(x)+.1)],.04,DRK,m=3)
        for x in(xa-19,xb+17): g=float(T(x,-Y-o*1.12));k.ext.box(2.6,2.,2.2,x,Y+o*1.12,g-1.2,CON,CONC,b=.15,seg=1);k.box(x,Y+o*1.12,1.3,1.,g-1.2,g+1.)
    for i,x in enumerate(np.linspace(-190,-130,5)): k.gros.lathe([(.10,0),(.10,.9),(.06,1.1),(.05,3.0)],x,Y+(3.75 if i%2 else -3.75),zd(x)+.1,PETD,n=6);k.gros.sph(.2,x,Y+(3.75 if i%2 else -3.75),zd(x)+3.2,'#ffd6a0',n=8,emit=1);k.lampe(x,Y+(3.0 if i%2 else -3.0),zd(x)+3.1,150,'#ffb066',1)
    k.ent('eclat',(xa+xb)/2,Y,7.1,0,id='sous_pont');k.ent('eclat',xa,Y+5.4,9+H+3.9,0,id='pylone_ouest');k.ent('eclat',xb,Y-5.4,9+H+3.9,0,id='pylone_est');k.ent('eclat',(xa+xb)/2,Y-4.2,14.2,0,id='cable');noye(k,-162,424,'riviere');k.zone('pont','Le pont',-205,-400,-112,-442,-40,60,0,'a_vent');k.ent('spot',-150,Y+3.4,zd(-150)+.16,0,id='vue_pont',type='vue')
    # poste-frontière
    x,z,_,y,_=PADS['poste'];s=Site(k,x,z,y,0);p=s.gros
    h=hutte(k,x-2.5,z-8.6,y,0,6.6,4.8,3.1,'#b9a585',CONC,'#8a4630',TUILE,'poste','Le poste-frontière',(('bureau',1.9,1.3,0),('tabouret',1.8,.4,0),('console',-1.8,1.6,0),('armoire_med',2.7,-1.0,-90),('extincteur',-2.95,-1.,90)),hr=2.9,vol=PET,seed=12);h.ent('spot',0,-.3,.14,0,id='rep_pont',nom='Le poste-frontière',type='repaire');h.ent('carnet',1.9,1.3,.95,0,id='pont');h.ent('eclat',0,0,h.H+h.hr+1,0,id='toit_poste');h.fin()
    # auvent en aile au-dessus de la route
    U=np.linspace(-1,1,11);G=np.array([[(-2.5+xx,yy*5.6,5.4+1.5*abs(yy)**1.8-.25*(xx/3.4)**2) for yy in U] for xx in(-3.4,-1.6,0,1.6,3.4)]);nappe(s.ext,G,var('#2f6f68',G,.2),PLATE,flip=True);nappe(s.ext,G-[0,0,.18],'#c9b58a',PLANCHE)
    for q in(0,-1): E=np.array([G[q],G[q]-[0,0,.18]]);nappe(s.ext,E,OCR,METAL,flip=q!=0)
    for i in range(10): a_,b_=U[i]*5.6,U[i+1]*5.6;zl,zh=sorted((5.4+1.5*abs(U[i])**1.8,5.4+1.5*abs(U[i+1])**1.8));s.cbox(-2.5,(a_+b_)/2,3.4,.56,zl-.35,(zl+zh)/2)
    for a in(-1,1):
        for b in(-1,1): p.tube([(-2.5+a*2.,b*4.3,-.5),(-2.5+a*2.,b*4.3,3.6),(-2.5+a*2.2,b*4.7,6.0)],[.24,.2,.13],PETD,m=7);s.ccyl(-2.5+a*2.,b*4.3,.22,-.5,6)
        s.lampe(-2.5+a*1.5,0,4.9,130,'#ffc98a',1);p.sph(.2,-2.5+a*1.5,0,5.05,'#ffd6a0',sc=(1,1,.5),n=8,emit=1)
    # barrière levée
    for q,o in((1,3.6),(-1,-3.6)):
        p.box(.6,.6,1.1,4.4,o,0,OCR,METAL,b=.06,seg=1);s.cbox(4.4,o,.3,.3,0,1.1);A=math.radians(62);n=6
        for i in range(n): u0,u1=.2+i*.85,.2+(i+1)*.85;p.tube([(4.4,o-q*u0*math.cos(A),1.0+u0*math.sin(A)),(4.4,o-q*u1*math.cos(A),1.0+u1*math.sin(A))],.075,(RED,CRM)[i%2],m=5)
    for i,(u,v) in enumerate(((8.5,5.2),(9.3,-5.),(-8.5,5.4))): s.gros.box(1.6,.7,.9,u,v,s.sol(u,v)-.05,'#b9b2a0',CONC,b=.12,seg=1,taper=.8,rot=(0,0,20*i));s.cbox(u,v,.8,.35,-.1,.85,20*i)
    s.ent('spot',2.2,-5.6,s.sol(2.2,-5.6),0,id='douanier1',type='garde');s.ent('spot',-6,4.9,s.sol(-6,4.9),180,id='douanier2',type='garde');s.ent('spot',-8,-8.2,s.sol(-8,-8.2),90,id='jeep_pont',type='jeep');s.ent('caisse',2.6,8.6,s.sol(2.6,8.6));s.ent('caisse',3.6,8.2,s.sol(3.6,8.2));s.ent('baril',3.2,-7.4,s.sol(3.2,-7.4));k.ent('patrouille',-206,-418.8,9.1,0,id='pont',pts=[[-208,9.1,418.7],[-190,round(zd(-190)+.02,2),419],[-160,round(zd(-160)+.02,2),419],[-128,round(zd(-128)+.02,2),419]])
    for x_,a_ in((-240,0),(-256,180)): lampadaire(k,x_,421+(4.6 if a_ else -4.6)*1,a_)
    s.fin()
    # tunnel de sortie : tête monumentale, voûte, herse
    portail(k,-276,421,9,'x-',7.4,5.6,'#a89a80',larg=8,sup=3.4,prof=3.2,av=.6);galerie(k,[(-275.6,-421,9),(-286,-421,9),(-295,-421,9)],7.4,5.8,'#8f897c','#6f6c66',0,laysol=ROUTE,layer=BRICK,ampl=.03,seed=4)
    for i in range(9): yy=-424.6+i*.9;k.gros.tube([(-291,yy,9),(-291,yy,14.6)],.07,PETD,m=5)
    for zz in(10,11.6,13.2): k.gros.tube([(-291,-424.7,zz),(-291,-417.3,zz)],.08,PETD,m=5)
    k.box(-291,-421,.12,3.7,9,14.8,0,5);nappe(k.int,[[(-294.6,-425,8.9),(-294.6,-417,8.9)],[(-294.6,-425,15),(-294.6,-417,15)]],'#1c1d1c',CONC);k.box(-295,-421,.4,4,9,15);k.lampe(-281,-421,14,140,'#ffb066',0);k.lampe(-288.5,-421,14,90,'#ff7a4a',0);[k.gros.sph(.18,xx,-421,14.35,'#ffd6a0',n=8,emit=1) for xx in(-281,-288.5)];k.zone('sortie','Le tunnel de la frontière',-296,-428,-277,-414,8,16,1,'a_tunnel');k.ent('spot',-288.5,-421,9,90,id='sortie_frontiere',type='sortie');k.ent('eclat',-276.5,-421,19.6,0,id='portail_sortie')
    livrer(k,1024)
if __name__=='__main__':
    for f in sys.argv[1:] or('carriere','foret','antenne','pont'): globals()[f]()
