"""Mobilier des routes, petites surprises entre les lieux, courses. python routes.py"""
from lieux import *
def car(q,pts,l,c,layer=METAL,b=.08,y=0,arr=.12,**kw):
    """profil (x,z) extrudé sur la largeur l, coins arrondis : carrosseries"""
    P_=sg.Polygon(pts);P_=P_.buffer(-arr).buffer(arr,quad_segs=3) if arr else P_;d=dresse(plaque(P_,l,c,layer,b));d[0]=d[0]+[0,y,0];[a.append(v) for a,v in zip((q.pos,q.nor,q.col,q.lay),d)]
def roue(q,x,y,z,r=.45,w=.26,a=0): q.cyl(r,w,x,y,z,'#23231f',CLOTH,axis='y',n=14,b=.04);q.cyl(r*.55,w+.03,x,y,z,'#b9b2a0',METAL,axis='y',n=10,b=0)
def bache(q,x0,x1,w,z0,h,c,layer=CLOTH):
    t=np.linspace(0,math.pi,9);G=np.array([[(x,-w/2*math.cos(a),z0+h*math.sin(a)**.7+.04*math.sin(x*5)) for a in t] for x in np.linspace(x0,x1,5)]);nappe(q,G,var(c,G,.18),layer);nappe(q,G-[0,0,.04],c,layer,flip=True)
def ici(k,n,a=0,dy=0): x,z,_=S_[n];return Site(k,x,z,float(T(x,z))+dy,a)
def barque(p,c='#7d5a3c',c2=PET):
    u=np.linspace(-1,1,9);v=np.linspace(-1,1,7);G=np.array([[(1.95*a,(1-abs(a)**2.6*.93)*.72*b*(1-.0*abs(b)),.62*abs(b)**2.2+.10+.28*abs(a)**3) for b in v] for a in u]);nappe(p,G,var(c2,G,.15),PLANCHE,flip=True);nappe(p,G+[0,0,.05],c,PLANCHE)
    for q in(0,-1): p.tube([(g[0],g[1],g[2]+.05) for g in G[:,q]],.05,c,WOOD,m=4)
    for x in(-.7,.5): p.box(.28,1.2,.05,x,0,.42,c,PLANCHE,b=0)
    for q in(-1,1): p.tube([(-.2,q*.55,.72),(.6,q*1.0,.55),(1.4,q*1.5,.30)],.03,BOISC,WOOD,m=4)
def surprises(k):
    E=lambda s,x,y,z,id:s.ent('eclat',x,y,z,0,id=id)
    s=ici(k,'camion',25);q=P();car(q,[(-3.4,.55),(1.0,.55),(1.0,.8),(-3.4,.8)],1.9,DRK);car(q,[(1.05,.45),(3.2,.45),(3.25,1.15),(2.5,1.3),(2.2,2.2),(1.05,2.25)],1.95,'#a8643c',METAL);car(q,[(1.3,1.35),(2.35,1.35),(2.1,2.05),(1.3,2.05)],2.0,'#9ec6c0',METAL,b=.02);bache(q,-3.4,.95,2.1,1.0,1.4,'#8b9d7a');[roue(q,x,y,.45) for x in(-2.4,2.4) for y in(-.85,.85)];coller(s,'gros',q);s.cbox(-1.2,0,2.2,1.05,.3,2.3);s.cbox(2.1,0,1.1,1.,.3,2.2);E(s,-1.2,0,3.4,'camion');s.ent('caisse',-4.4,.6,s.sol(-4.4,.6));s.ent('caisse',-4.7,-.6,s.sol(-4.7,-.6));s.fin()
    s=ici(k,'balancoire',-30);p=s.gros;[p.tube([(x,-1.2,-.4),(x*.94,0,3.4),(x,1.2,-.4)],.09,BOISC,WOOD,m=5) for x in(-1.7,1.7)];p.tube([(-1.9,0,3.35),(1.9,0,3.35)],.1,BOISC,WOOD,m=6);[p.tube([(x,0,3.3),(x*.95,.35,.62)],.018,CRM,CLOTH,m=3) for x in(-.3,.3)];p.box(.75,.26,.05,0,.35,.6,RED,PLANCHE,b=0);[s.ccyl(x,0,.15,-.3,3.4,2) for x in(-1.7,1.7)];s.fin()
    s=ici(k,'tombe',160);p=s.gros;G=np.array([[(1.1*r*math.cos(t),.6*r*math.sin(t),.32*(1-r*r)) for t in np.linspace(0,2*math.pi,13)] for r in(1,.6,.02)]);nappe(p,G,'#6d6a45',TERRE,ferme=True);menhir(p,1.25,.8,.3,77);[p.lathe([(.02,0),(.02,.25),(.07,.28),(0,.33)],-.6+.3*i,-.5+.1*(i%2),.02,(OCR,CRM,'#8a6aa8')[i%3],CLOTH,n=5) for i in range(5)];s.ent('spot',0,-1.4,0,0,id='stele',type='vue');s.fin()
    s=ici(k,'arbre_creux',40);p=s.gros;t=np.linspace(math.radians(-55),math.radians(235),15);prof=[(2.6,-.7),(2.0,.4),(1.65,1.6),(1.5,3.2),(1.45,5.),(1.5,6.4)];G=np.array([[((r+.12*math.sin(a*5))*math.cos(a),(r+.12*math.sin(a*5))*math.sin(a),z+(.9*math.sin(a*3.)+.5*math.sin(a*7) if z>6 else 0)) for a in t] for r,z in prof]);nappe(p,G,var('#6b4e39',G,.2),ECORCE);G2=G*[.78,.78,1];nappe(p,G2,'#4a3324',WOOD,flip=True)
    for q in(0,-1): nappe(p,np.stack([G[:,q],G2[:,q]]),'#8d6240',WOOD,flip=q==0)
    nappe(p,np.stack([G[-1],G2[-1]]),'#b98a58',WOOD);k.arc_col(*s.w(0,0),1.3,1.75,-55+40,235+40,s.Z-.6,s.Z+6,0,30);E(s,0,0,1.,'arbre_creux');[p.sph(.2,.7*math.cos(a),.7*math.sin(a),.1,'#58f5c6',CLOTH,sc=(1,1,.6),n=6,emit=.5) for a in(.5,2.2,3.6)];s.lampe(0,0,1.6,25,'#58f5c6',0);s.fin()
    x,z,_=S_['barque'];s=Site(k,x,z,EAU-.12,35);barque(s.gros);s.cbox(0,0,1.7,.6,-.1,.3);noye(k,x+2,z+3,'sous_barque');s.fin()
    s=ici(k,'cerfvolant',10);p=s.gros;p.tube([(0,0,-.4),(.1,0,3.2)],[.09,.06],BOISC,WOOD,m=5);p.tube([(.1,0,3.2),(1.2,.3,4.6),(2.4,.5,5.1)],.012,CRM,CLOTH,m=3);tri(p,[(2.4,.5,5.1),(3.2,.4,5.9),(2.5,.5,6.7),(2.4,.5,5.1),(2.5,.5,6.7),(1.7,.6,5.8)],OCR,CLOTH);tri(p,[(2.5,.5,6.7),(3.2,.4,5.9),(2.4,.5,5.1),(1.7,.6,5.8),(2.5,.5,6.7),(2.4,.5,5.1)],OCR,CLOTH);s.fin()
    s=ici(k,'chute',0);p=s.gros;t=np.linspace(0,2*math.pi,17);G=np.array([[(-1.5+3.4*r*math.cos(a),3.4*r*math.sin(a),s.sol(-1.5,0)+.9*(1-r**2)+.18*abs(math.sin(a*4))*r) for a in t] for r in(1,.75,.4,.05)]);C=np.array([[hexc(OCR if (j//2)%2 else CRM) for j in range(17)] for i in range(4)]);nappe(p,G,C,CLOTH,ferme=True);p.box(1.1,1.1,1.0,3.2,.4,s.sol(3.2,.4)-.1,'#6b7f4a',PLANCHE,b=.06,seg=1,rot=(6,4,20));s.cbox(3.2,.4,.55,.55,s.sol(3.2,.4)-.1,s.sol(3.2,.4)+.95,20);[p.tube([(3.2,.4,s.sol(3.2,.4)+.9),(1.7*math.cos(a)-0,1.9*math.sin(a),s.sol(1,0)+.3)],.012,CRM,CLOTH,m=3) for a in(-.8,0,.8)];E(s,3.2,.4,s.sol(3.2,.4)+2,'parachute');s.fin()
    s=ici(k,'avion',55);p=s.gros;q=P();q.lathe([(0,-4.4),(.5,-4.2),(.85,-3.2),(.95,-1.2),(.9,.8),(.75,1.2)],0,0,0,'#c9b58a',METAL,n=16);q.lathe([(.0,-4.75),(.22,-4.5),(.24,-4.3)],0,0,0,RED,n=8);[q.box(.16,1.5,.05,.75*math.cos(a),.75*math.sin(a),-4.55,BOISF,WOOD,b=0,rot=(0,0,math.degrees(a)+90)) for a in(.4,3.5)];D=q.data();M_=np.array(Euler((math.radians(-83),0,0)).to_matrix());D[0]=D[0]@M_.T+[0,0,.75];D[1]=D[1]@M_.T;coller(s,'gros',D)
    [a.append(v+0 if i else v+[0,0,1.65]) for i,(a,v) in enumerate(zip((p.pos,p.nor,p.col,p.lay),plaque(sg.Polygon([(-5.6,-2.1),(5.2,-2.4),(5.4,-1.0),(-5.5,-.6)]).buffer(.3),.2,'#a8643c',METAL,b=.05).data()))];s.cbox(-.1,-1.5,5.6,1.,1.4,1.78);s.cbox(0,-1.6,.85,2.9,-.3,1.6);[p.tube([(x,-1.6,.6),(x*2.1,-1.6,1.55)],.05,DRK,m=4) for x in(-.9,.9)];q=P();q.lathe([(.7,0),(.55,2),(.25,4.4),(.1,4.8)],0,0,0,'#c9b58a',METAL,n=12,rot=(-80,0,18));q.slab(sg.Polygon([(-1.6,3.6),(1.2,3.6),(1.,4.6),(-1.4,4.6)]).buffer(.15),.2,.3,'#a8643c',METAL,b=.02);coller(s,'gros',q,1.0,2.6,.3,0);s.cbox(.6,4.6,.6,2.2,-.2,1.0);E(s,-4.8,-1.5,2.8,'avion');s.ent('spot',2.4,-.4,s.sol(2.4,-.4),30,id='epave_avion',type='vue');s.fin()
    s=ici(k,'autobus',70);q=P();car(q,[(-4.4,.5),(4.3,.5),(4.45,1.5),(4.1,2.9),(-4.2,2.95),(-4.5,1.4)],2.35,'#c98f3a',METAL,b=.14,arr=.3);[q.box(1.05,2.42,.75,-3.4+i*1.3,0,1.65,'#24302e' if i%3 else '#9ec6c0',METAL,b=0) for i in range(6)];car(q,[(-4.46,1.25),(4.42,1.25),(4.42,1.42),(-4.46,1.42)],2.44,RED,b=.02,arr=.05);[roue(q,x,y,.45,.5) for x,y in((-2.9,-1.0),(-2.9,1.0),(3.,1.0))];coller(s,'gros',q,0,0,0);s.cbox(0,0,4.35,1.2,.2,2.95);E(s,-3.2,0,4.,'autobus');s.ent('caisse',5.6,.8,s.sol(5.6,.8));s.ent('spot',1,-2.4,s.sol(1,-2.4),0,id='arret',type='banc');s.fin()
    s=ici(k,'epouvantail',0);p=s.gros
    for i in range(6):
        x=-8+i*3.1;V=np.linspace(-9,9,8);G=np.array([[(x+u*.7,v,s.sol(x+u*.7,v)+.2*(1-u*u)+.02) for v in V] for u in(-1,-.3,.3,1)]);nappe(s.petit,G,'#5b4330',TERRE,flip=True)
        for j in range(8): v=-8.2+j*2.3+.3*(i%2);zz=s.sol(x,v)+.2;(i==2 and j==3) or s.petit.lathe([(.05,0),(.30,.12),(.36,.32),(.22,.52),(0,.56)],x,v,zz-.05,('#7f9450','#c96a2c','#6f8f4e')[i%3],CLOTH,n=7)
    zz=s.sol(-1.8,-1);p.tube([(-1.8,-1,zz-.4),(-1.8,-1,zz+2.3)],.06,BOISC,WOOD,m=5);p.tube([(-2.9,-1,zz+1.7),(-.7,-1,zz+1.65)],.05,BOISC,WOOD,m=5);p.lathe([(.55,.75),(.42,1.3),(.16,1.85),(0,1.9)],-1.8,-1,zz,'#8a3f34',CLOTH,n=9);p.sph(.24,-1.8,-1,zz+2.15,'#d8b98a',CLOTH,n=8);p.lathe([(.5,0),(.22,.06),(.2,.34),(0,.38)],-1.8,-1,zz+2.3,YEL,CLOTH,n=10);s.ccyl(-1.8,-1,.18,-.3,zz+2.3,2);E(s,-1.8,-1,zz+3.4,'epouvantail');s.fin()
    # télécabine morte entre deux pylônes
    H_=[]
    for n,a,h in(('telep1',160,7.5),('telep2',-20,8.5)):
        s=ici(k,n,a);p=s.gros;p.tube([(0,0,-.8),(0,0,h)],[.45,.28],PETD,m=9);p.tube([(-1.9,0,h),(0,0,h+.35),(1.9,0,h)],.16,PETD,m=6);[p.cyl(.4,.12,x,0,h+.1,OCR,axis='y' if 0 else 'x',n=12,b=0) for x in(-1.7,1.7)];s.ccyl(0,0,.4,-.8,h);s.cbox(0,0,2.,.3,h-.1,h+.45);H_.append([(*s.w(x,0),s.Z+h+.3) for x in(-1.7,1.7)]);E(s,0,0,h+1.6,n);s.fin()
    for a,b in((H_[0][0],H_[1][1]),(H_[0][1],H_[1][0])):
        a,b=np.array(a),np.array(b);c=[a+(b-a)*u-[0,0,5.5*math.sin(math.pi*u)] for u in np.linspace(0,1,13)];k.gros.tube(c,.05,DRK,m=4);ctube(k,c,.12,0,3.)
    m=c[4];q=P();q.lathe([(0,-2.9),(.7,-2.85),(.95,-2.2),(.95,-1.2),(.7,-.6),(.15,-.45),(.06,0)],0,0,0,RED,METAL,n=10);q.cyl(.97,.75,0,0,-2.05,'#9ec6c0',n=10,b=0);k.put('gros',q,m[0],m[1],m[2],0);k.cyl(m[0],m[1],.95,m[2]-2.9,m[2]-.5);k.ent('eclat',m[0],m[1],m[2]-3.9,0,id='cabine')
    s=ici(k,'chaise',-90);p=s.gros;p.box(.5,.5,.06,0,0,.45,RED,PLANCHE,b=0);p.box(.5,.05,.6,0,.24,.5,RED,PLANCHE,b=0);[p.cyl(.03,.46,x,y,0,BOISF,WOOD,n=5,b=0) for x in(-.2,.2) for y in(-.2,.2)];p.tube([(.9,.3,-.3),(.85,.2,2.4)],.035,BOISC,WOOD,m=5);p.lathe([(1.5,2.0),(1.0,2.35),(0,2.6)],.85,.2,0,[CRM,OCR][1],CLOTH,n=12);s.cbox(0,0,.25,.25,0,.5,0,2);s.ent('spot',0,0,.5,0,id='chaise_seule',type='banc');E(s,1.6,-.6,1.1,'chaise');s.fin()
    s=ici(k,'tracteur',110);q=P();car(q,[(-1.3,.8),(1.7,.75),(1.75,1.45),(.2,1.55),(-.1,1.15),(-1.3,1.15)],.85,'#5c7a3a',METAL,b=.1);[roue(q,-.95,y,.78,.78,.34) for y in(-.75,.75)];[roue(q,1.35,y,.42,.42,.2) for y in(-.65,.65)];q.box(.5,.55,.08,-.75,0,1.35,DRK,b=0);q.box(.08,.55,.5,-1.0,0,1.4,DRK,b=0);q.tor(.24,.03,-.1,0,1.65,DRK,rot=(0,60,0),n=12,m=4);q.cyl(.05,.9,1.1,.2,1.45,DRK,n=6,b=0);coller(s,'gros',q);s.cbox(.1,0,1.6,.95,0,1.5);s.fin()
    # l'œil de pierre, sur son pic
    s=ici(k,'statue',60);p=s.gros;p.lathe([(3.4,-1.5),(3.3,.3),(2.7,.5),(1.7,1.0),(1.2,3.2),(1.1,5.2),(1.7,6.0),(1.3,6.4)],0,0,0,'#8b8f86',ROCHE,n=18);p.sph(2.6,0,0,8.6,'#979a8e',ROCHE,n=22);p.sph(1.35,0,-1.65,8.6,'#c9d6cf',ROCHE,n=16);p.sph(.72,0,-2.5,8.6,'#1c2422',METAL,n=12);p.tor(1.3,.12,0,-1.95,8.6,'#58f5c6',CLOTH,rot=(90,0,0),n=22,m=4,emit=.6);[p.tube([(2.4*math.cos(a),-.6,8.6+2.4*math.sin(a)),(3.6*math.cos(a),-.4,8.6+3.6*math.sin(a))],[.3,.06],'#8b8f86',ROCHE,m=5) for a in np.linspace(.35,2.8,7)]
    s.ccyl(0,0,3.3,-1.5,.4);s.ccyl(0,0,1.4,.4,6.2);s.ccyl(0,0,2.5,7.,10.6);s.ccyl(0,0,1.5,10.6,11.3);E(s,0,0,12.6,'oeil_pierre');s.lampe(0,-4,7.5,60,'#58f5c6',1);s.ent('spot',0,-4.6,s.sol(0,-4.6),180,id='vue_oeil',type='vue');s.fin()
    s=ici(k,'pierre',0);menhir(s.gros,2.6,1.4,.6,91);s.cbox(0,0,.65,.35,-.5,2.6);[s.gros.tor(.18+.14*i,.025,0,-.30+.03*i,1.5,'#58f5c6',CLOTH,rot=(90,0,0),n=14,m=3,emit=.6) for i in range(3)];E(s,0,1.2,1.,'pierre_gravee');s.fin()
    s=ici(k,'tour_eau',0);p=s.gros;Hh=9.;[p.tube([(2.3*c,2.3*q,-.6),(1.5*c,1.5*q,Hh)],.14,BOISF,WOOD,m=6) for c,q in((1,1),(-1,1),(1,-1),(-1,-1))];[p.tube([(1.95*a[0],1.95*a[1],3.5),(1.95*b[0],1.95*b[1],3.5)],.08,BOISF,WOOD,m=4) for a,b in(((1,1),(-1,1)),((-1,1),(-1,-1)),((-1,-1),(1,-1)),((1,-1),(1,1)))];p.lathe([(0,Hh),(2.2,Hh),(2.3,Hh+.2),(2.2,Hh+3),(0,Hh+3)],0,0,0,'#8d6240',PLANCHE,n=20);[p.tor(2.27,.05,0,0,Hh+z_,RST,n=20,m=4) for z_ in(.5,1.5,2.5)];p.lathe([(2.6,Hh+2.9),(1.3,Hh+3.9),(0,Hh+4.6)],0,0,0,RT,METAL,n=16)
    [s.ccyl(1.9*c,1.9*q,.4,-.6,Hh) for c,q in((1,1),(-1,1),(1,-1),(-1,-1))];s.ccyl(0,0,2.25,Hh,Hh+3.1);s.ccyl(0,0,1.3,Hh+3.1,Hh+4.1);E(s,0,0,Hh+5.7,'chateau_eau');s.fin()
    s=ici(k,'caravane',-60);q=P();car(q,[(-2.2,.55),(2.0,.55),(2.3,1.3),(2.0,2.2),(1.2,2.55),(-1.4,2.55),(-2.2,2.0),(-2.4,1.2)],2.0,CRM,METAL,b=.16,arr=.35);car(q,[(-2.38,1.05),(2.3,1.05),(2.3,1.3),(-2.38,1.3)],2.06,PETL,b=.02,arr=.05);[q.box(.9,2.06,.55,x,0,1.5,'#ffcf8a',CLOTH,b=0,emit=.4) for x in(-1.3,1.2)];q.box(.75,2.05,1.55,-.05,0,.7,OCR,METAL,b=0);[roue(q,-.2,y,.35,.36,.2) for y in(-.95,.95)];q.tube([(2.2,0,.6),(3.4,0,.45),(3.5,0,-.1)],.06,DRK,m=4);coller(s,'gros',q);s.cbox(0,0,2.3,1.05,.2,2.5);[s.gros.tube([(x,-1.05,2.35),(x,-3.,2.0),(x,-3.02,-.1)],.03,BOISC,WOOD,m=4) for x in(-1.5,1.5)];G=np.array([[(-1.6+.4*i,-1.05-1.95*j/2,2.38-.35*j/2) for i in range(9)] for j in range(3)]);C=np.array([[hexc(OCR if i%2 else CRM) for i in range(9)] for j in range(3)]);nappe(s.gros,G,C,CLOTH);nappe(s.gros,G-[0,0,.02],C*.7,CLOTH,flip=True);s.lampe(0,-1.8,1.9,50,'#ffb066',1);s.ent('spot',-.6,-2.2,s.sol(-.6,-2.2),0,id='rep_caravane',nom='La caravane du verger',type='repaire');E(s,0,0,3.6,'caravane');s.fin()
    s=ici(k,'piano',200);q=P();car(q,[(-.75,0),(.75,0),(.75,1.25),(-.75,1.25)],.55,'#5d3a26',PLANCHE,b=.04,y=.2,arr=.06);q.box(1.45,.35,.09,0,-.2,.68,CRM,b=0);[q.box(.05,.2,.05,-.62+i*.105,-.14,.77,DRK,b=0) for i in range(13) if i%7 not in(2,6)];[q.box(.09,.3,.68,x,-.2,0,'#5d3a26',PLANCHE,b=0) for x in(-.68,.68)];coller(s,'gros',q);s.cbox(0,.05,.75,.45,0,1.25);s.prop('petit','tabouret',0,-1.,0,0);s.ent('spot',0,-1.,.1,180,id='piano_perdu',type='vue');E(s,0,.2,2.3,'piano');s.fin()
    # campement (pad), tipi de l'ermite, chalet perdu, puits, éolienne, belvédère, balise
    def tente(s,x,y,a,c,h=2.3,r=1.9):
        n=9;q=P();t=np.linspace(math.radians(-65),math.radians(245),n+1);G=np.array([[(r*u*math.cos(b)*(1+.06*math.sin(b*n)),r*u*math.sin(b)*(1+.06*math.sin(b*n)),h*(1-u)**1.15) for b in t] for u in(1,.6,.28,.05)]);nappe(q,G,var(c,G,.15),CLOTH);nappe(q,G*[.98,.98,.985],'#8d7a5c',CLOTH,flip=True);[q.tube([(r*.98*math.cos(b),r*.98*math.sin(b),-.1),(-.12*r*math.cos(b),-.12*r*math.sin(b),h*1.12)],.035,BOISC,WOOD,m=4) for b in t[::3]];coller(s,'gros',q,x,y,s.sol(x,y),a);s.ccyl(x,y,.25,-.2,h,2)
    def feu(s,x,y):
        zz=s.sol(x,y);[s.gros.sph(.17,x+.55*math.cos(a),y+.55*math.sin(a),zz+.05,PIERRE,ROCHE,n=5) for a in np.arange(0,6.2,.785)];[s.gros.tube([(x+.4*math.cos(a),y+.4*math.sin(a),zz+.05),(x,y,zz+.4)],.06,BOISF,WOOD,m=4) for a in(.3,2.4,4.5)];s.gros.lathe([(.22,.1),(.16,.4),(.04,.85),(0,.9)],x,y,zz,'#ff8a3c',CLOTH,n=6,emit=1);s.lampe(x,y,zz+.9,90,'#ff8a3c',0,r=.3)
    x,z,_,y,_=PADS['camp'];s=Site(k,x,z,y,120);tente(s,-2.8,2.,20,OCR);tente(s,2.8,2.2,-15,'#8b9d7a');feu(s,0,-1.2);[s.gros.cyl(.2,1.8,x_,y_,s.sol(x_,y_)+.18,BOISC,WOOD,axis=ax,n=7,b=0) for x_,y_,ax in((-2.,-1.4,'y'),(2.,-1.4,'y'),(0,-3.2,'x'))];s.ent('spot',-1.4,-2.4,s.sol(-1.4,-2.4),40,id='rep_camp',nom='Le bivouac',type='repaire');s.ent('caisse',4.4,-1,s.sol(4.4,-1));E(s,-2.8,2.,3.4,'bivouac');s.fin()
    s=ici(k,'hutte',150);tente(s,0,0,0,'#b98a58',4.2,2.7);feu(s,0,-4.2);E(s,0,.6,1.,'ermite');s.ent('spot',1.6,-3.8,s.sol(1.6,-3.8),0,id='rep_ermite',nom="Le tipi de l'ermite",type='repaire');s.fin()
    x,z,_,y,_=PADS['chalet'];h=hutte(k,x,z,y,60,6.,5.,2.95,'#7a5638',PLANCHE,'#8a4630',TUILE,'chalet','Le chalet perdu',(('lit_simple',-1.9,1.2,0),('etagere',1.6,1.9,0),('caisse',2.2,-1.3,8)),hr=3.4,vol=OCR,seed=14);h.ent('spot',0,-.3,.14,0,id='rep_chalet',nom='Le chalet perdu',type='repaire');h.ent('eclat',0,0,h.H+h.hr+1,0,id='chalet');cloture(h,[(-5,-5),(-6,1),(-5,5.4)]);h.fin()
    x,z,_,y,_=PADS['puits'];s=Site(k,x,z,y,0);p=s.gros;p.lathe([(1.15,-.5),(1.15,.75),(1.2,.9),(.85,.9),(.85,-.4)],0,0,0,PIERRE,ROCHE,n=18);p.cyl(.86,.02,0,0,.05,'#1f4a50',CLOTH,n=16,b=0);[p.tube([(x_,0,0),(x_,0,2.4)],.09,BOISF,WOOD,m=5) for x_ in(-1.05,1.05)];p.tube([(-1.1,0,1.9),(1.1,0,1.9)],.1,BOISC,WOOD,m=6);toit(p,2.4,1.9,2.3,.9,'#9a4a30',over=.3,sag=.05,nx=4,nv=2,faite=False);s.ccyl(0,0,1.15,-.5,.9);s.cbox(0,0,1.4,1.1,2.3,2.9);E(s,0,0,4.3,'puits');s.fin()
    x,z,_,y,_=PADS['eolienne'];s=Site(k,x,z,y,0);p=s.gros;treillis(p,(0,0,-.5),(0,0,11.),2.4,.6,2.3,RT,.06,m=4);s.ccyl(0,0,.75,-.5,11.);q=P();[q.box(.55,.05,1.9,1.45*math.sin(a),0,1.45*math.cos(a)-.95,(CRM,'#b9c4bd')[i%2],METAL,b=0,rot=(0,math.degrees(a),18)) for i,a in enumerate(np.arange(0,6.28,.524))];q.tor(2.35,.04,0,0,0,DRK,rot=(90,0,0),n=22,m=4);q.sph(.25,0,-.05,0,OCR,n=8);q.tube([(0,0,0),(0,2.6,0)],.06,DRK,m=5);q.box(.05,1.3,.9,0,2.9,-.45,RED,METAL,b=0);coller(s,'gros',q,0,-.6,11.6,25);p.lathe([(1.5,-.4),(1.5,.6),(1.4,.62),(1.38,.4),(0,.4)],2.6,-1.6,s.sol(2.6,-1.6),'#8d6240',PLANCHE,n=14);s.ccyl(2.6,-1.6,1.5,-.5,s.sol(2.6,-1.6)+.6);E(s,0,1.4,14.6,'eolienne');s.fin()
    x,z,_,y,_=PADS['belvedere'];s=Site(k,x,z,y,-60);p=s.gros;p.lathe([(4.3,-2),(4.3,.10),(4.1,.16),(0,.16)],0,0,0,PIERRE2,ROCHE,n=24);s.ccyl(0,0,4.2,-2,.16)
    t=np.linspace(0,2*math.pi,19);V=np.linspace(0,1,5);G=np.array([[(4.*math.cos(v*math.pi/2)**.8*math.cos(a) if v<1 else 0,4.*math.cos(v*math.pi/2)**.8*math.sin(a) if v<1 else 0,3.2+1.9*math.sin(v*math.pi/2)) for a in t] for v in V]);nappe(p,G,var('#2f6f68',G,.2),METAL,ferme=True);nappe(p,G-[0,0,.08],'#c9b58a',PLANCHE,ferme=True,flip=True);[p.tube([(3.6*math.cos(a),3.6*math.sin(a),.1),(3.6*math.cos(a),3.6*math.sin(a),3.3)],.13,CRM,CONC,m=7) for a in np.arange(.26,6.3,1.047)];[s.ccyl(3.6*math.cos(a),3.6*math.sin(a),.16,0,3.3) for a in np.arange(.26,6.3,1.047)];s.ccyl(0,0,3.7,3.2,4.2);s.ccyl(0,0,2.2,4.2,5.0);p.tube([(0,-2.4,.1),(0,-2.4,1.3)],.07,PETD,m=6);p.tube([(0,-1.9,1.25),(0,-3.,1.55)],[.09,.15],YEL,m=8);s.ccyl(0,-2.4,.2,0,1.5,2);s.prop('petit','banc',0,1.8,.16,0);E(s,0,0,6.2,'belvedere');s.ent('spot',0,-1.4,.16,180,id='vue_belvedere',type='vue');s.lampe(0,0,2.9,80,'#ffb066',1);s.fin()
    x,z,_=S_['balise1'];s=Site(k,x,z,max(EAU,float(T(x,z))),0);p=s.gros;p.lathe([(0,-.4),(.9,-.35),(1.05,.0),(.9,.4),(.3,.6),(.22,2.2),(0,2.3)],0,0,0,RED,METAL,n=14);p.tor(1.02,.09,0,0,.05,CRM,n=16,m=4);p.sph(.2,0,0,2.45,'#ffb066',n=8,emit=1);s.ccyl(0,0,.95,-.4,.45);s.ccyl(0,0,.25,.45,2.5);s.fin()
def mobilier(k):
    R=T.J['routes'];r=random.Random(3);oc=[(q[0],q[1],q[2]) for n,q in PADS.items()];lib=lambda x,z,m=0:all(math.hypot(x-a,z-b)>c+m for a,b,c in oc) and math.hypot(x,z)>140
    vus=[]
    for n,v in R.items():
        if v['sentier']: continue
        q=np.array(v['pts']);L=np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,[0,2]],axis=0).T))];f=lambda s:np.array([np.interp(s,L,q[:,i]) for i in range(3)]);w=v['l']/2
        def pt(s,o): a,b=f(max(0,s-1.5)),f(min(L[-1],s+1.5));t=(b-a)[[0,2]];t/=np.linalg.norm(t);c=f(s);return c[0]-t[1]*o,c[2]+t[0]*o,math.degrees(math.atan2(t[0],t[1]))
        s=6.;i=0
        while s<L[-1]-4:
            o=(w+.75)*(1 if i%2 else -1);x,z,a=pt(s,o)
            if lib(x,z) and not(-206<x<-112 and 412<z<430) and all(math.hypot(x-c,z-d)>9 for c,d in vus):
                vus.append((x,z));p=Site(k,x,z,float(T(x,z)),a);p.petit.lathe([(.14,-.3),(.14,.55),(.09,.78),(0,.80)],0,0,0,CRM,CONC,n=7);p.petit.cyl(.145,.1,0,0,.48,RED if o>0 else PET,n=7,b=0,emit=.25);p.ccyl(0,0,.14,-.3,.8,2);p.fin()
            s+=17;i+=1
        if n in('sud','pont','garages','barrage','carriere'):
            s=14. if n!='barrage' else 30.
            while s<L[-1]-6:
                x,z,a=pt(s,w+1.5);
                if lib(x,z,2) and not(-206<x<-100): lampadaire(k,x,z,a-90,None,170)
                s+=44 if n in('sud','pont') else 86
        # glissières de bois côté vide
        for o in(-1,1):
            s=2.;run=[]
            while s<L[-1]-2:
                x,z,a=pt(s,o*(w+1.1));x2,z2,_=pt(s,o*(w+7.));dr=float(T(x,z))-float(T(x2,z2));ok=dr>3.0 and lib(x,z) and not(-212<x<-106 and z>405)
                if ok: run.append((x,float(T(x,z)),z))
                if (not ok or s+3>=L[-1]-2) and run:
                    if len(run)>=3:
                        for j,c in enumerate(run): j%2 or k.petit.cyl(.1,1.05,c[0],-c[2],c[1]-.3,BOISF,WOOD,n=5,b=0)
                        for hh in(.62,): k.petit.tube([(c[0],-c[2],c[1]+hh) for c in run],.11,BOISC,WOOD,m=5)
                        for a_,b_ in zip(run[::2],run[2::2]): A=math.degrees(math.atan2(-(b_[2]-a_[2]),b_[0]-a_[0]));k.box((a_[0]+b_[0])/2,-(a_[2]+b_[2])/2,math.hypot(b_[0]-a_[0],b_[2]-a_[2])/2,.1,min(a_[1],b_[1])-.2,max(a_[1],b_[1])+.72,A,2)
                    run=[]
                s+=3.
    # poteaux indicateurs aux carrefours
    for x,z,D in((-14,190,((-40,212),(-6,165),(6,228))),(1,160,((76,164),(0,140),(-10,195))),(44,314,((36,331),(84,329),(50,300))),(176,100,((190,102),(164,110),(182,62))),(-134,220,((-138,180),(-176,208),(-84,206))),(114,-130,((138,-150),(98,-98),(132,-160))),(-250,172,((-268,186),(-250,160),(-214,186)))):
        s=Site(k,x,z,float(T(x,z)),0);p=s.gros;p.tube([(0,0,-.4),(0,0,3.0)],.09,BOISF,WOOD,m=6);p.lathe([(.14,3.),(.1,3.12),(0,3.2)],0,0,0,OCR,n=6)
        for i,(a,b) in enumerate(D): d=dresse(plaque(sg.Polygon([(.05,-.16),(1.25,-.16),(1.5,0),(1.25,.16),(.05,.16)]),.06,(CRM,OCR,PETL)[i],PLANCHE,b=0));coller(s,'gros',d,0,-.1,2.65-i*.4,math.degrees(math.atan2(-(b-z),a-x)))
        s.ccyl(0,0,.1,-.3,3.,2);s.fin()
def cascade(k):
    x,z=CASCADE;best=None
    for a in np.arange(0,360,15):
        c,s=math.cos(math.radians(a)),math.sin(math.radians(a));d=float(T(x+c*14,z+s*14))-float(T(x-c*14,z-s*14))
        if best is None or d>best[0]: best=(d,a)
    d,a=best;c,s=math.cos(math.radians(a)),math.sin(math.radians(a));U=np.arange(18,-20,-1.);H=np.array([float(T(x+c*u,z+s*u)) for u in U]);print('  cascade',round(d,1),a,H[[0,10,19,28,-1]].round(1));H=np.maximum(H,EAU);G=np.array([[(x+c*u-s*o*(2.2+.05*j),-(z+s*u+c*o*(2.2+.05*j)),h+.35+.25*math.cos(o*1.5)+.1*math.sin(j+o*3)) for o in np.linspace(-1,1,6)] for j,(u,h) in enumerate(zip(U,H))]);C=np.array([[hexc('#dff1ee')*(.72+.3*abs(math.sin(j*1.3+i*2.1))) for i in range(6)] for j in range(len(U))])
    if a is not None: f=np.cross(G[1,0]-G[0,0],G[0,1]-G[0,0])[2]>0;nappe(k.gros,G,C,CLOTH,flip=bool(f),emit=.14)
def courses(k):
    R=T.J['routes'];ch=lambda n:[(q[0],q[2]) for q in R[n]['pts']]
    def pose(id,nom,P_,n,yf=None):
        q=np.array(P_,float);L=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];o=[]
        for s in np.linspace(0,L[-1],n): x,z=np.interp(s,L,q[:,0]),np.interp(s,L,q[:,1]);y=float(T(x,z));y=yf(x,z,y) if yf else y;o.append([round(x,1),round(y+.05,2),round(z,1)])
        k.ent('course',o[0][0],-o[0][2],o[0][1],0,id=id,nom=nom,pts=o);print('  course',id,round(L[-1]),'m',n,'points, y',o[0][1],o[-1][1])
    arc=[(BAR['cx']+62*math.cos(math.radians(a)),BAR['cz']-62*math.sin(math.radians(a))) for a in np.linspace(42,132,14)];b=ch('barrage');crete=lambda x,z,y:max(y,7.) if abs(math.hypot(x-BAR['cx'],z-BAR['cz'])-62)<3.5 and z<200 else y
    pose('crete','La crête du barrage',b[len(b)//3:-3]+[q for q in arc],16,crete)
    pose('gardiens','Le tour des gardiens',ch('sud')[-18:]+[(47,322),(44,338),(56,350),(74,342),(84,331)]+ch('garages')[4:-3]+ch('relais_h')[2:],14)
    pose('sourds','Le sentier des Sourds',ch('cabane')+ch('guet')[1:],15)  # tracé retouché dans vallee_routes.json : il contourne la cabane par l'est, points [[243.5, 13.04, 123], [247.5, 13, 131.5], [250.5, 16.82, 139.5]]
    an=ch('antenne')[::-1];pose('descente','La descente de l\'antenne',an[6:int(len(an)*.86)],18)
if __name__=='__main__':
    k=Pack('vallee_routes');terrain_occ(k,-440,-440,440,440,8);surprises(k);mobilier(k);cascade(k);courses(k)
    x=[e for e in k.ents if e['k']=='eclat'];print('  éclats',len(x));fusion_=fusion;import outils;outils.fusion=lambda b:fusion_(b,170.);livrer(k,512)
