"""Hameau des gardiens. python hameau.py [a|b]  a : place + maisons côté nord/est ; b : côté sud, chapelle, garages"""
from outils import *
PX,PZ=60,330
def face(x,z,tx=PX,tz=PZ): return math.degrees(math.atan2(tx-x,tz-z))
def lucarne(s,x,y0,z,c,toitc,w=1.5,sgn=-1):
    """petite lucarne sur le versant (sgn -1 : façade)"""
    p=s.gros;y=y0*1.0;p.box(w,1.5,1.35,x,y,z,CREPI,CONC,b=.05,seg=1);q=P();toit(q,1.7,w,1.35,.85,toitc,over=.22,sag=.04,axe='y',nx=3,nv=2,ep=.08,kick=.05,faite=False);pignon(q,w,1.35,.85,0,-.70,.06,CREPI,CONC,axe='y');coller(s,'gros',q,x,y,z,0 if sgn<0 else 180)
    fenetre(s,x,y+sgn*.76,z+.35,0 if sgn<0 else 180,.62,.7,vole=False,arc=False,lum=.7);s.cbox(x,y,w/2,.75,z-1,z+1.35);s.crampe(x-w/2-.2,y,x,y,1.8,z+1.2,z+2.2);s.crampe(x+w/2+.2,y,x,y,1.8,z+1.2,z+2.2)
def meubler(s,n,w,d):
    """intérieurs : trois ambiances"""
    r=random.Random(n)
    A=dict(cuisine=[('table_ronde',-.8,.2,0),('cuisiniere',w/2-1.3,d/2-.75,0),('lavabo',w/2-2.6,d/2-.55,0),('etagere',-w/2+.65,1.2,90),('banc',-w/2+.6,-1.4,90),('sac',w/2-.7,-d/2+1.2,0)],
      radio=[('bureau',-w/2+.9,.6,90),('console',w/2-1.1,d/2-.75,0),('classeur',w/2-.7,-.6,-90),('lit_simple',-w/2+1.4,d/2-.8,0),('fauteuil',.4,.5,200),('pile_dossiers',-w/2+.9,-1.6,0)],
      chambre=[('lit_simple',w/2-1.4,d/2-.8,180),('fauteuil',-1.2,d/2-1.2,20),('rayon',-w/2+.55,.4,90),('table_ronde',.3,-.2,0),('caisse',w/2-.8,-d/2+1.0,8),('casier',w/2-.55,.5,-90)])[('cuisine','radio','chambre')[n%3]]
    for m,x,y,a in A: s.prop('petit',m,x,y,.12,a)
def maison(k,nom,w,d,et,cm,ct,seed,entre=None,pans_=True,luc=1,tour=0,appentis=0,balcon=0,cx=None,ecart=1.5,vol=PET,yaw=None):
    x,z,_,y,_=PADS[nom] if isinstance(nom,str) else (*nom[1:3],0,nom[3],0);s=Site(k,x,z,y,(face(x,z) if yaw is None else yaw)+((seed*37)%17-8)*.9*(yaw is None));nom=nom if isinstance(nom,str) else nom[0];r=random.Random(seed);H1=3.55;xd=(-w*.22 if seed%2 else w*.2)
    # soubassement de moellons
    G=lambda e,z:rond(w+e,d+e,.45);s.ext.slab(G(.34,0),-1.6,.42,PIERRE,ROCHE,b=.10) if not entre else s.ext.slab(G(.34,0).difference(sg.box(xd-.85,-d/2-1,xd+.85,-d/2+.6)),-1.6,.42,PIERRE,ROCHE,b=.10)
    mur=rond(w,d,.4)
    if entre is None: s.ext.slab(mur,.3,H1,cm,CONC,b=.02)
    else:
        vide=rond(w-.7,d-.7,.2);trou=sg.box(xd-.8,-d/2-1,xd+.8,-d/2+.8);s.ext.slab(mur.difference(vide).difference(trou),.0,2.62,cm,CONC,b=0);s.ext.slab(mur.difference(vide),2.62,H1,cm,CONC,b=0)
        # peau intérieure, plancher, plafond à poutres
        i2=rond(w-.72,d-.72,.2);i3=rond(w-.84,d-.84,.15);s.int.slab(i2.difference(i3).difference(trou),.12,2.62,'#c9b58a',CONC,b=0);s.int.slab(i2.difference(i3),2.62,3.5,'#c9b58a',CONC,b=0);q=rond(w-.4,d-.4,.2);s.int.slab(q,-.1,.12,'#9a6f47',PLANCHE,b=0);s.int.box(1.6,.9,.22,xd,-d/2+.1,-.1,PIERRE2,ROCHE,b=.02,seg=1)
        nappe(s.int,[[(-w/2+.3,-d/2+.3,3.5),(w/2-.3,-d/2+.3,3.5)],[(-w/2+.3,d/2-.3,3.5),(w/2-.3,d/2-.3,3.5)]],'#8a6a48',PLANCHE,flip=True)
        for i in range(int(w/1.4)): s.int.box(.2,d-.8,.22,-w/2+1.1+i*1.4,0,3.29,BOISF,WOOD,b=.02,seg=1)
        s.int.box(1.5,.5,1.25,-w/2+1.7,d/2-.58,.12,PIERRE,BRICK,b=.05,seg=1);s.int.box(.9,.1,.7,-w/2+1.7,d/2-.84,.3,'#1a1210',CONC,b=.02,seg=1);s.int.sph(.2,-w/2+1.7,d/2-.86,.42,'#ff8a3c',CLOTH,sc=(1.5,.5,1),n=8,emit=1);s.int.box(1.1,.42,2.2,-w/2+1.7,d/2-.56,1.35,'#a39a86',CONC,b=.05,seg=1,taper=.7);s.cbox(-w/2+1.7,d/2-.58,.75,.27,0,3.4);s.lampe(-w/2+1.7,d/2-1.3,.6,45,'#ff8a3c',0,r=.25)
        s.prop('petit','suspension',0,-.2,.45);s.lampe(0,-.2,2.75,70,'#ffbe7a',0);meubler(s,entre-1,w-.8,d-.8)
        # battant ouvert, rabattu à l'intérieur
        q=P();q.box(1.45,.08,2.45,.74,0,.12,vol,PLANCHE,b=.02,seg=1);[q.box(1.2,.03,.09,.72,-.05,zz,DRK,METAL,b=0) for zz in(.5,1.9)];coller(s,'petit',q,xd-.78,-d/2+.42,0,82)
        s.gros.tube([(xd-.86,-d/2-.03,0),(xd-.86,-d/2-.03,2.6),(xd-.5,-d/2-.03,2.84),(xd+.5,-d/2-.03,2.84),(xd+.86,-d/2-.03,2.6),(xd+.86,-d/2-.03,0)],.12,PIERRE,ROCHE,m=6);s.zone(nom,'Une maison du hameau',-w/2+.3,-d/2+.3,w/2-.3,d/2-.3,-.3,3.6,1,'a_maison');s.ent('spot',0,.9,.12,180,id=nom+'_in',type='villageois');nom=='m4' and s.ent('spot',.6,-.4,.12,180,id='rep_hameau',nom='Le refuge du hameau',type='repaire')
    # collisions
    if entre is None: s.cbox(0,0,w/2,d/2,-1.6,H1);s.cbox(0,0,w/2+.15,d/2+.15,-1.6,.4,0,4)
    else:
        s.cbox(0,0,w/2+.15,d/2+.15,-1.6,.12);s.cbox(0,d/2-.18,w/2,.18,0,H1)
        for q in(-1,1): s.cbox(q*(w/2-.18),0,.18,d/2,0,H1)
        a,b=-w/2,xd-.8;s.cbox((a+b)/2,-d/2+.18,(b-a)/2,.18,0,H1);a,b=xd+.8,w/2;s.cbox((a+b)/2,-d/2+.18,(b-a)/2,.18,0,H1);s.cbox(xd,-d/2+.18,.8,.18,2.62,H1);s.cbox(0,0,w/2,d/2,3.45,H1)
    # étage en encorbellement
    W2,D2=(w+.6,d+.5) if et>1 else (w,d);ze=H1
    if et>1:
        ze=H1+2.75;s.ext.slab(rond(W2,D2,.18),H1,ze,cm if seed%3 else CRM,CONC,b=.03);s.cbox(0,0,W2/2,D2/2,H1,ze)
        for i in range(int(w/1.1)+1): s.gros.box(.17,D2+.24,.2,-w/2+.2+i*(w-.4)/int(w/1.1),0,H1-.18,BOISF,WOOD,b=.02,seg=1)
        if pans_: pans(s,W2,D2,H1,ze,ecart=ecart)
        for i in range(max(2,int(W2/2.6))):
            n=max(2,int(W2/2.6));xx=-W2/2+W2*(i+.5)/n;fenetre(s,xx,-D2/2-.05,H1+.85,0,.95,1.15,vol,fleurs=(i+seed)%2,seed=seed+i,lum=(.75,.25,.6)[(i+seed)%3]);fenetre(s,xx,D2/2+.05,H1+.85,180,.95,1.15,vol,lum=(.15,.6,.3)[(i+seed)%3])
        for q in(-90,90): fenetre(s,(W2/2+.05)*(1 if q>0 else -1),0,H1+.85,q,.9,1.1,vol,lum=.4)
    elif pans_: pans(s,w,d,.42,H1,ecart=ecart,croix=True,faces='vgd')
    # rez-de-chaussée
    if entre is None: porte(s,xd,-d/2-.02,.18,0,c=(RST,PET,'#6b3f28',OCR)[seed%4])
    for xx in np.linspace(-w/2+1.3,w/2-1.3,max(2,int(w/2.6))):
        if abs(xx-xd)>1.75: fenetre(s,xx,-d/2-.04,1.15,0,.95,1.2,vol,fleurs=1,seed=seed,lum=.6)
    fenetre(s,w*.18,d/2+.04,1.15,180,.95,1.2,vol,lum=.35)
    if not appentis: fenetre(s,w/2+.04,-.6,1.15,90,.95,1.2,vol,lum=.5)
    # toit
    hr=D2/2*1.24;toit(s.ext,W2,D2,ze,hr,ct,sag=.26+.04*(seed%3),seed=seed,mousse=.08*(seed%3));ctoit(s,W2,D2,ze,hr,sag=.26)
    for q in(-1,1):
        pignon(s.ext,D2,ze,hr,q*(W2/2-.12),0,.2,cm if seed%2 else '#8d6240',CONC if seed%2 else PLANCHE,sag=.26)
        fenetre(s,q*(W2/2+.0),0,ze+.7,90*q,.7,.8,vole=False,lum=.5)
        s.gros.tube([(q*(W2/2+.50),-D2/2-.45,ze-.42),(q*(W2/2+.52),0,ze+hr+.02),(q*(W2/2+.50),D2/2+.45,ze-.42)],.075,BOISF,WOOD,m=5)
    cxx=cx if cx is not None else (w*.27 if seed%2 else -w*.27);cheminee(s,cxx,D2*.17,ze+.2,ze+hr+1.15)
    if luc: 
        for i in range(luc): lucarne(s,(i-(luc-1)/2)*2.7+(0 if luc>1 else -cxx*.6),-D2*.27,ze+.62,cm,ct)
    if tour:   # tourelle ronde au toit en éteignoir
        tx,ty=-w/2+.1,-d/2+.2;R=1.75;zt=ze+1.6;s.ext.lathe([(R+.2,-1.6),(R+.2,.4),(R,.5),(R,zt-1.9),(R+.18,zt-1.7),(R+.18,zt)],tx,ty,0,cm,CONC,n=20);nT=20;Q=np.array([[(tx+rr*math.cos(t),ty+rr*math.sin(t),zz) for t in np.linspace(0,2*math.pi,nT+1)] for rr,zz in((2.42,zt-.35),(2.0,zt+.35),(1.35,zt+1.7),(.75,zt+3.1),(.28,zt+4.3),(.02,zt+5.1))]);nappe(s.ext,Q,var(ct,Q,.2,seed),TUILE,ferme=True);p=s.gros;p.cyl(2.38,.1,tx,ty,zt-.4,BOISF,WOOD,n=20,b=0);p.cyl(.03,1.1,tx,ty,zt+4.9,DRK,n=5,b=0);p.box(.7,.03,.28,tx+.3,ty,zt+5.6,YEL,METAL,b=0)
        for a in(-90,-150,-30): fenetre(s,tx+(R+.03)*math.cos(math.radians(a)),ty+(R+.03)*math.sin(math.radians(a)),zt-2.6 if a!=-90 else 1.4,a+90,.6,1.1,vole=False,lum=.65)
        s.ccyl(tx,ty,R+.1,-1.6,zt);s.ccyl(tx,ty,1.5,zt,zt+1.6);s.ccyl(tx,ty,.8,zt+1.6,zt+3.2);s.ccyl(tx,ty,.3,zt+3.2,zt+5)
    if appentis:
        ax_=w/2+1.45;s.ext.slab(rond(2.9,d*.7,.2,ax_,.4),-1.6,2.3,'#8d6240',PLANCHE,b=.02);s.cbox(ax_,.4,1.45,d*.35,-1.6,2.3);u=np.linspace(0,1,4);v=np.linspace(-1,1,5);G=np.array([[(w/2+3.35*a,.4+b*(d*.35+.35),3.42-1.15*a+.12*a*a-.05*(1-b*b)) for b in v] for a in u]);nappe(s.ext,G,var(ct,G,.2,seed+3,.2),TUILE,flip=True);nappe(s.ext,G-[0,0,.12],BOISF,WOOD);s.crampe(w/2+3.35,.4,w/2,.4,d*.7+.7,2.3,3.42)
        G2=G[-1];nappe(s.ext,np.stack([G2,G2-[0,0,.12]]),BOISF,WOOD,flip=True);p=P();porte(s,ax_,.4-d*.35-.02,.1,0,1.0,1.8,PETD,lampe=0)
        for i in range(26): a,b=i%7,i//7;s.petit.cyl(.12,.55,w/2+3.05,-.9+a*.27+(b%2)*.13,.12+b*.23,random.Random(i).choice(['#a9794a','#b98a58','#8d6240']),WOOD,axis='x',n=7,b=0)
    if balcon:
        s.gros.box(w*.62,1.15,.12,0,-D2/2-.55,H1+.02,WOD,PLANCHE,b=.02,seg=1);s.cbox(0,-D2/2-.55,w*.31,.58,H1-.05,H1+.14);p=s.gros
        for xx in np.linspace(-w*.3,w*.3,9): p.box(.07,.05,.85,xx,-D2/2-1.08,H1+.14,BOISF,WOOD,b=0)
        p.box(w*.62,.12,.09,0,-D2/2-1.08,H1+.97,BOISF,WOOD,b=.02,seg=1);s.cbox(0,-D2/2-1.08,w*.31,.05,H1+.1,H1+1.02,0,3)
        for xx in(-w*.28,w*.28): p.tube([(xx,-d/2-.05,H1-1.),(xx,-D2/2-.95,H1)],.08,BOISF,WOOD,m=5)
    s.ent('spot',xd,-d/2-1.4,s.sol(xd,-d/2-1.4),0,id=nom,type='villageois')
    if seed%3==0: s.prop('petit','baril_bleu',w/2+.6 if not appentis else -w/2-.6,-d/2+.6,s.sol(w/2+.6,-d/2+.6))
    s.xd=xd;s.w_,s.d_,s.ze,s.hr=w,d,ze,hr;return s
def place(k):
    s=Site(k,PX,PZ,12,0);R=16.6;n=60;rr=[0,2.9,3.3,6.3,6.7,10.2,10.6,14.6,15.2,R];C1,C2,C3=hexc('#a89c86'),hexc('#968a77'),hexc('#8f5f45')
    G=np.array([[(r*math.cos(t),r*math.sin(t),.07+.05*(1-(r/R)**2)) for t in np.linspace(0,2*math.pi,n+1)] for r in rr]);rnd=np.random.default_rng(3);cc=np.zeros(G.shape)
    for i,r in enumerate(rr): cc[i]=(C1 if (i//2)%2 else C2)*(1+.12*rnd.uniform(-1,1,(n+1,1)))
    cc[:,-1]=cc[:,0]
    for a in range(9): cc[a]=cc[a]
    [nappe(s.ext,G[i:i+2],np.repeat((cc[i:i+1] if i not in(1,3,5,7) else C3*np.ones_like(cc[i:i+1])*(1+.0*cc[i:i+1])),2,0),ROUTE,flip=True) for i in range(len(rr)-1)];E=np.array([[(R*math.cos(t),R*math.sin(t),z) for t in np.linspace(0,2*math.pi,n+1)] for z in(.07,-.6)]);nappe(s.ext,E,PIERRE2,ROCHE);E=np.array([[(r*math.cos(t),r*math.sin(t),z) for t in np.linspace(0,2*math.pi,n+1)] for r,z in((R-.45,.07),(R-.40,.17),(R-.05,.17),(R,.07))]);nappe(s.ext,E,PIERRE,ROCHE,flip=True)
    s.ccyl(0,0,R,-.6,.09)
    # fontaine : trois vasques et l'œil de pierre
    p=s.ext;p.lathe([(3.25,-.3),(3.25,.18),(3.0,.24),(2.75,.30),(2.7,.82),(2.95,.92),(2.95,1.05),(2.55,1.06),(2.5,.45),(0,.40)],c=PIERRE,layer=ROCHE,n=36);p.lathe([(.55,.4),(.40,.9),(.34,1.7),(.5,1.9),(1.35,2.15),(1.42,2.28),(1.28,2.27),(.3,2.08),(.24,2.9),(.34,3.05),(.75,3.2),(.80,3.3),(.68,3.28),(0,3.12)],c=PIERRE,layer=ROCHE,n=24)
    p=s.gros;p.cyl(2.52,.02,0,0,.84,'#2f6d78',METAL,n=30,b=0);p.cyl(1.30,.02,0,0,2.24,'#3d8590',METAL,n=20,b=0);p.sph(.42,0,0,3.72,PIERRE,ROCHE,n=16);p.sph(.24,0,-.27,3.75,'#c9d6cf',ROCHE,n=12);p.sph(.12,0,-.47,3.76,DRK,ROCHE,n=8)
    for a in range(6): t=a*math.pi/3+.3;c,q=math.cos(t),math.sin(t);p.tube([(c*1.36,q*1.36,2.28),(c*1.62,q*1.62,2.12),(c*1.78,q*1.78,1.5),(c*1.82,q*1.82,.86)],[.05,.05,.035,.05],'#bfe3e2',CLOTH,m=4,emit=.12)
    s.ccyl(0,0,2.95,-.3,1.05);s.ccyl(0,0,.5,1.05,2.2);s.ccyl(0,0,1.4,2.1,2.3);s.ccyl(0,0,.45,2.3,4.1);s.lampe(0,-2,1.3,40,'#8fe0ff',1)
    for i,a in enumerate((35,100,155,215,265,320)): t=math.radians(a);x,y=10.6*math.cos(t),10.6*math.sin(t);s.prop('petit','banc',x,y,.09,a+90);s.ent('spot',x*.93,y*.93,.1,a+90,id='banc%d'%i,type='banc')
    for i,a in enumerate((8,68,128,188,248,300)):
        t=math.radians(a);X,Y=s.w(15.4*math.cos(t),15.4*math.sin(t));lampadaire(k,X,-Y,a-90,12.05,230)
    # arbre de la place dans son bac, étals
    for a,f in((78,1),(238,0)):
        t=math.radians(a);x,y=8.3*math.cos(t),8.3*math.sin(t);p=s.gros;p.box(2.6,1.3,.09,x,y,.95,WOD,PLANCHE,b=.02,seg=1,rot=(0,0,a+90));s.cbox(x,y,1.3,.65,0,1.04,a+90,2);q=P()
        for u in(-1.2,1.2):
            for v in(-.55,.55): q.cyl(.05,2.5 if v<0 else 2.9,u,v,.0,BOISF,WOOD,n=6,b=0)
        G=np.array([[(-1.5+3.*i/8,-.95+1.7*j/4,2.42+.42*j/4+.07*math.sin(i*1.57)) for i in range(9)] for j in range(5)]);cc=np.array([[hexc(OCR if (i//1)%2 else CRM) for i in range(9)] for j in range(5)]);nappe(q,G,cc,CLOTH);nappe(q,G-[0,0,.03],cc*.7,CLOTH,flip=True)
        rn=random.Random(a)
        for i in range(16): q.sph(.09,-1.05+(i%8)*.3,-.25+(i//8)*.4,1.09,rn.choice([RED,OCR,'#7d9a46',YEL]) if f else rn.choice([CRM,WOD]),CLOTH,n=5)
        coller(s,'gros',q,x,y,.05,a+90);s.ent('spot',x*.86,y*.86,.1,a-90,id='etal%d'%f,type='villageois')
    s.fin()
def potager(k,x,z,a):
    x,z=cherche(x,z,4.2)
    s=Site(k,x,z,float(T(x,z)),a)
    for i in range(4):
        cloture(s,[(3.6,-3.2),(-3.4,-3.2),(-3.4,3.4),(3.6,3.4)]) if i==0 else 0
        x0=-2.4+i*1.6;G=np.array([[(x0+u*.5,v,max(s.sol(x0+u*.5,v),-1.5)+.16*(1-u*u)+.02) for v in np.linspace(-2.6,2.6,7)] for u in(-1,-.4,.4,1)]);nappe(s.petit,G,'#5b4330',TERRE,flip=True)
        for j in range(8): v=-2.3+j*.66;zz=s.sol(x0,v)+.2;s.petit.sph(.2,x0,v,zz,('#6f8f4e','#87a35a','#5c7a3a','#9a6a86')[i],CLOTH,sc=(1,1,.8),n=5)
    s.fin()
def linge(k,x,z,a,L=6):
    x,z=cherche(x,z,3.2)
    s=Site(k,x,z,float(T(x,z)),a);p=s.petit
    for u in(-L/2,L/2): zz=s.sol(u,0);p.cyl(.06,2.3+.3,u,0,zz-.3,BOISC,WOOD,n=6,b=0);p.tube([(u,-.5,zz+2.2),(u,.5,zz+2.2)],.04,BOISC,WOOD,m=4);s.ccyl(u,0,.08,zz-.3,zz+2.3,2)
    z0,z1=s.sol(-L/2,0)+2.2,s.sol(L/2,0)+2.2;f=lambda t:z0+(z1-z0)*t-.35*math.sin(math.pi*t);r=random.Random(int(x))
    for y in(-.4,.4):
        p.tube([(-L/2+L*t,y,f(t)) for t in np.linspace(0,1,7)],.012,CRM,CLOTH,m=3);t=.1
        while t<.85:
            w=r.uniform(.6,1.5)/L;h=r.uniform(.7,1.4);c=r.choice([WHT,CRM,OCR,PETL,'#8b9d7a']);G=np.array([[(-L/2+L*(t+w*i/4),y+.10*j*math.sin(i*1.7+t*9)*.6,f(t+w*i/4)-h*j/3) for i in range(5)] for j in range(4)]);nappe(p,G,c,CLOTH);nappe(p,G-[0,.012,0],c,CLOTH,flip=True);t+=w+.05
    s.fin()
def chapelle(k):
    x,z,_,y,_=PADS['chapelle'];s=Site(k,x,z+2,y,face(x,z)+0);w,d,H=8.4,13.5,5.6;cm='#cfc3a6';ct='#4b5a5e';y0=2.2  # nef centrée en y0 (fond), clocher en façade
    e=.6;N=rond(w,d,.3,0,y0+2.6);V=sg.box(-w/2+e,y0+2.6-d/2+e,w/2-e,y0+2.6+d/2-e);f0=y0+2.6-d/2;f1=y0+2.6+d/2;TW=4.8;ty=f0-TW/2+.5;arche=sg.box(-1.1,ty-TW/2-1,1.1,f0+1.2)
    s.ext.slab(unary_union([N,rond(TW,TW,.25,0,ty)]).buffer(.22).difference(arche),-2.2,.35,PIERRE,ROCHE,b=.08);murs=N.difference(V).difference(sg.box(-1.1,f0-.2,1.1,f0+.8));s.ext.slab(murs,.0,3.3,cm,CONC,b=0);s.ext.slab(N.difference(V),3.3,H,cm,CONC,b=0)
    s.int.slab(V.buffer(.05),-.2,.14,'#a89c86',TILE,b=0);s.int.slab(V.buffer(.02).difference(V.buffer(-.10)).difference(arche),.14,3.3,'#d8ccae',CONC,b=0);s.int.slab(V.buffer(.02).difference(V.buffer(-.10)),3.3,H,'#d8ccae',CONC,b=0)
    # voûte lambrissée en carène
    t=np.linspace(0,math.pi,11);Wv=w/2-e+.02;G=np.array([[(-Wv*math.cos(a),yy,H-.05+3.4*math.sin(a)**.8) for a in t] for yy in np.linspace(f0+e,f1-e,6)]);nappe(s.int,G,var('#8a6242',G,.1),PLANCHE,flip=True)
    for yy in np.linspace(f0+e+.1,f1-e-.1,5): s.int.tube([(-Wv*.985*math.cos(a),yy,H-.05+3.35*math.sin(a)**.8) for a in t],.10,BOISF,WOOD,m=5);s.int.tube([(-Wv,yy,H-.05),(Wv,yy,H-.05)],.10,BOISF,WOOD,m=5)
    for yy,sg_ in((f0+e+.04,1),(f1-e-.04,-1)): Q=[(-Wv*math.cos(a),yy,H-.05+3.4*math.sin(a)**.8) for a in t];tri(s.int,[q for i in range(10) for q in((Q[0],Q[i+1],Q[i]) if sg_<0 else (Q[0],Q[i],Q[i+1]))],'#d8ccae',CONC)
    hr=w/2*1.55;toit(s.ext,d,w,H,hr,ct,over=.5,sag=.18,y=y0+2.6,axe='y',seed=9);ctoit(s,d,w,H,hr,over=.5,y=y0+2.6,axe='y');pignon(s.ext,w,H,hr,0,f1-.25,.3,cm,CONC,axe='y')
    # vitraux ronds, contreforts, bancs, autel
    for i,yy in enumerate(np.linspace(f0+2.2,f1-2.2,4)):
        for q in(-1,1):
            s.gros.box(.75,.7,3.7,q*(w/2+.25),yy-1.45,-.8,PIERRE,ROCHE,b=.08,seg=1,taper=.72)
            for xx,rz,lt in((q*(w/2+.02),90*q,'gros'),(q*(w/2-e-.11),-90*q,'petit')):
                p=P();p.lathe([(.62,0),(.62,.03),(0,.03)],0,0,3.35,['#c8672e','#2f7a72','#c9a23a','#8a4a6a'][i],CLOTH,n=16,rot=(90,0,0),emit=.75);p.tor(.66,.09,0,0,3.35,PIERRE,ROCHE,rot=(90,0,0),n=18,m=5);[p.tube([(math.cos(a)*.62,-.05,3.35+math.sin(a)*.62),(-math.cos(a)*.62,-.05,3.35-math.sin(a)*.62)],.022,DRK,m=3) for a in(0,1.047,2.094)];coller(s,lt,p,xx,yy,0,rz)
            s.cbox(q*(w/2+.25),yy-1.45,.36,.33,-1,2.7)
    for i in range(4):
        for q in(-1,1): s.prop('petit','banc',q*1.95,f0+2.6+i*1.75,.14,0,1)
    p=s.gros;p=s.petit;p.box(2.2,.9,1.0,0,f1-2.0,.14,PIERRE,ROCHE,b=.06,seg=1);p.box(2.4,.7,.05,0,f1-2.0,1.15,CRM,CLOTH,b=.01,seg=1);s.cbox(0,f1-2.0,1.1,.45,0,1.2);[p.cyl(.04,.28,xx,f1-2.0,1.2,CRM,n=6,b=0) or p.sph(.035,xx,f1-2.0,1.53,'#ffcf8a',n=5,emit=1) for xx in(-.8,-.6,.6,.8)];p.tor(.9,.09,0,f1-.85,3.6,YEL,rot=(90,0,0),n=24,m=6);p.sph(.35,0,f1-.8,3.6,'#ffe2b8',METAL,sc=(1,.4,1),n=14,emit=.8)
    s.lampe(0,f1-2.4,3.2,80,'#ffc98a',0);s.lampe(0,f0+4,4.6,70,'#ffb066',0);s.ent('carnet',.55,f1-2.0,1.22,0,id='chapelle')
    # collisions nef
    s.cbox(0,y0+2.6,w/2+.2,d/2+.2,-2.2,.14)
    for q in(-1,1): s.cbox(q*(w/2-e/2),y0+2.6,e/2,d/2,0,H);s.cbox(q*(w/2+1.1)/2*1.0,f0+e/2,(w/2-1.1)/2,e/2,0,H)
    s.cbox(0,f0+e/2,1.1,e/2,3.3,H);s.cbox(0,f1-e/2,w/2,e/2,0,H);s.cbox(0,y0+2.6,w/2,d/2,H-.05,H)
    # clocher : porche, fût, chambre des cloches ouverte, flèche d'ardoise
    X=rond(TW,TW,.25,0,ty);V2=sg.box(-1.5,ty-1.5,1.5,ty+2.5).union(arche);zc=14.2;s.ext.slab(X.difference(arche),0,3.3,cm,CONC,b=0);s.ext.slab(X,3.3,zc,cm,CONC,b=.05)
    tri(s.ext,[(-1.1,ty-TW/2,3.29),(1.1,f0+.7,3.29),(1.1,ty-TW/2,3.29),(-1.1,ty-TW/2,3.29),(-1.1,f0+.7,3.29),(1.1,f0+.7,3.29)],'#8a6242',PLANCHE);s.ext.slab(sg.box(-1.1,ty-TW/2-.3,1.1,f0+.7),-.3,.14,PIERRE2,TILE,b=0)
    for q in(-1,1): s.cbox(q*(TW/2+1.1)/2,ty,(TW/2-1.1)/2,TW/2,0,zc)
    s.cbox(0,ty,1.1,TW/2,3.3,zc);s.cbox(0,ty-.2,1.15,TW/2+.3,-.5,.14)
    for z_ in(6.5,10.4): s.gros.box(TW+.3,TW+.3,.25,0,ty,z_,PIERRE,ROCHE,b=.08,seg=1)
    s.gros.tube([(-1.2,ty-TW/2-.05,0),(-1.2,ty-TW/2-.05,3.0),(-.7,ty-TW/2-.05,3.5),(0,ty-TW/2-.05,3.72),(.7,ty-TW/2-.05,3.5),(1.2,ty-TW/2-.05,3.0),(1.2,ty-TW/2-.05,0)],.17,PIERRE,ROCHE,m=6)
    s.ext.box(TW+.9,TW+.9,.35,0,ty,zc,PIERRE,ROCHE,b=.1,seg=1);s.cbox(0,ty,TW/2+.45,TW/2+.45,zc,zc+.35);zb=zc+.35
    for a in(-1,1):
        for b in(-1,1): s.gros.box(.75,.75,3.3,a*(TW/2-.35),ty+b*(TW/2-.35),zb,cm,CONC,b=.08,seg=1);s.cbox(a*(TW/2-.35),ty+b*(TW/2-.35),.38,.38,zb,zb+3.3)
        s.cbox(a*(TW/2-.1),ty,.08,TW/2-.7,zb,zb+.9,0,3);s.cbox(0,ty+a*(TW/2-.1),TW/2-.7,.08,zb,zb+.9,0,3);[s.gros.tube(q_,.06,DRK,m=5) for q_ in([(a*(TW/2-.1),ty-1.7,zb+.85),(a*(TW/2-.1),ty+1.7,zb+.85)],[(-1.7,ty+a*(TW/2-.1),zb+.85),(1.7,ty+a*(TW/2-.1),zb+.85)])]
        for q_ in([(a*(TW/2-.35),ty-1.75,zb+2.5),(a*(TW/2-.35),ty-1.1,zb+3.05),(a*(TW/2-.35),ty+1.1,zb+3.05),(a*(TW/2-.35),ty+1.75,zb+2.5)],[(-1.75,ty+a*(TW/2-.35),zb+2.5),(-1.1,ty+a*(TW/2-.35),zb+3.05),(1.1,ty+a*(TW/2-.35),zb+3.05),(1.75,ty+a*(TW/2-.35),zb+2.5)]): s.gros.tube(q_,.16,cm,CONC,m=5)
    p=s.gros;p.lathe([(.03,1.35),(.22,1.32),(.34,1.1),(.42,.6),(.55,.2),(.72,0),(.66,.0),(.4,.35),(0,.9)],0,ty,zb+1.35,YEL,METAL,n=18);p.sph(.12,0,ty,zb+1.4,DRK,n=8);p.tube([(-1.8,ty,zb+2.85),(1.8,ty,zb+2.85)],.11,BOISF,WOOD,m=6);s.ccyl(0,ty,.6,zb+1.35,zb+2.8,2)
    zt=zb+3.3;Q=np.array([[(rr*math.cos(t_)*f,ty+rr*math.sin(t_)*f,zz) for t_ in np.linspace(0,2*math.pi,17) for f in [1/max(abs(math.cos(t_)),abs(math.sin(t_)))**(1-k_)]] for rr,zz,k_ in((2.95,zt-.12,0.),(2.75,zt+.15,.0),(2.0,zt+1.5,.35),(1.25,zt+4.0,.8),(.65,zt+6.9,1.),(.03,zt+10.2,1.))]);nappe(s.ext,Q,var(ct,Q,.18,4),TUILE,ferme=True);s.ext.box(5.7,5.7,.14,0,ty,zt-.22,BOISF,WOOD,b=.02,seg=1);p.cyl(.05,1.8,0,ty,zt+9.9,DRK,n=6,b=0);p.sph(.16,0,ty,zt+10.3,YEL,n=8);p.tor(.35,.05,0,ty,zt+11.3,YEL,rot=(90,0,0),n=16,m=5);p.sph(.12,0,ty,zt+11.3,YEL,n=8)
    s.cbox(0,ty,2.8,2.8,zt-.2,zt+.4);s.ccyl(0,ty,2.2,zt+.4,zt+1.8);s.ccyl(0,ty,1.5,zt+1.8,zt+4);s.ccyl(0,ty,.85,zt+4,zt+7);s.ccyl(0,ty,.35,zt+7,zt+10.2)
    s.lampe(0,ty,zb+2.6,150,'#ffc98a',1);s.ent('eclat',0,ty+1.3,zb+.9,0,id='cloche');s.ent('eclat',0,ty,zt+12.6,0,id='fleche');s.ent('spot',0,ty-TW/2-3,s.sol(0,ty-TW/2-3),0,id='chapelle',type='villageois');s.ent('spot',1.4,ty-1.2,zb,0,id='clocher',type='vue');s.zone('chapelle','La chapelle',-w/2+.4,ty-TW/2,w/2-.4,f1-.4,-.3,9.2,1,'a_chapelle')
    fenetre(s,0,ty-TW/2-.02,7.4,0,.8,1.6,vole=False,lum=.5);p=s.gros;p.lathe([(1.15,0),(1.15,.08),(0,.08)],0,ty-TW/2-.02,12.0,CRM,METAL,n=24,rot=(90,0,0),emit=.25);p.tor(1.2,.1,0,ty-TW/2-.06,12.0,DRK,rot=(90,0,0),n=24,m=5);p.box(.09,.04,.85,0,ty-TW/2-.14,12.0,DRK,b=0);p.box(.6,.04,.09,.27,ty-TW/2-.14,12.0,DRK,b=0)
    s.fin()
def epicerie(k):
    s=maison(k,'epicerie',9.4,7.6,2,'#c98f52','#8a4630',12,entre=None,luc=0,pans_=True,vol=OCR,cx=3.2);return s
def garages(k):
    x,z,_,y,_=PADS['garages'];s=Site(k,x+3,z,y,face(x,z));w,d,H=17,9,4.0;y0=0
    s.ext.slab(sg.box(-w/2-.4,-d/2-1.6,w/2+.4,d/2+.4),-1.6,.1,CON,CONC,b=.05);s.cbox(0,-.6,w/2+.4,d/2+1,-1.6,.1)
    for q in(-1,1): s.ext.box(.4,d,H,q*(w/2-.2),0,0,'#a05a3c',BRICK,b=.06,seg=1);s.cbox(q*(w/2-.2),0,.2,d/2,0,H)
    s.ext.box(w,.4,H,0,d/2-.2,0,'#a05a3c',BRICK,b=.06,seg=1);s.cbox(0,d/2-.2,w/2,.2,0,H)
    for xx in(-w/6,w/6): s.ext.box(.5,.6,H,xx,-d/2+.3,0,'#8a4a34',BRICK,b=.06,seg=1);s.cbox(xx,-d/2+.3,.25,.3,0,H)
    s.ext.box(w,.6,.8,0,-d/2+.3,H-.75,'#a05a3c',BRICK,b=.06,seg=1);s.cbox(0,-d/2+.3,w/2,.3,H-.75,H)
    # trois voûtes de tôle
    for i in(-1,0,1):
        t=np.linspace(0,math.pi,11);R=w/6+.08;G=np.array([[(i*w/3-R*math.cos(a),yy,H-.05+R*.62*math.sin(a)) for a in t] for yy in np.linspace(-d/2-.55,d/2+.35,6)]);nappe(s.ext,G,var('#6f8f8a',G,.18,i),PLATE);nappe(s.int,G-[0,0,.1],'#5d6f6c',PLATE,flip=True);
        for yy,sg_ in((-d/2-.55,-1),(d/2+.35,1)): E=np.array([[(i*w/3-R*math.cos(a),yy,H-.05+R*.62*math.sin(a)-dz) for a in t] for dz in(0,.1)]);nappe(s.ext,E,PETD,METAL,flip=sg_<0)
        for yy,sg_ in((-d/2+.05,-1),(d/2-.05,1)): Q=[(i*w/3-R*math.cos(a),yy,H-.05+R*.6*math.sin(a)) for a in t];tri(s.ext,[q for j in range(10) for q in((Q[0],Q[j+1],Q[j]) if sg_>0 else (Q[0],Q[j],Q[j+1]))],'#c9b58a',CONC);tri(s.int,[q for j in range(10) for q in((Q[0],Q[j+1],Q[j]) if sg_<0 else (Q[0],Q[j],Q[j+1]))],'#a89a78',CONC)
        for a0,a1 in((0,3),(3,7),(7,10)):
            xa,xb=i*w/3-R*math.cos(t[a0]),i*w/3-R*math.cos(t[a1]);za,zb=H-.05+R*.62*math.sin(t[a0]),H-.05+R*.62*math.sin(t[a1])
            if a0==3: s.cbox((xa+xb)/2,-.1,(xb-xa)/2,d/2+.45,H-.05,za+.12)
            elif a0==0: s.crampe(xa,-.1,xb,-.1,d+.9,za,zb)
            else: s.crampe(xb,-.1,xa,-.1,d+.9,zb,za)
        p=s.gros;p.cyl(.5,.05,i*w/3,-d/2-.01,H+.55,PETD,axis='y',n=14,b=0);p.sph(.3,i*w/3,-d/2-.02,H+.55,SOD,sc=(1,.2,1),n=10,emit=.6)
        if i==1:
            for j in range(9): p.box(w/3-.7,.09,.36,i*w/3,-d/2+.3,.1+j*.35,PET if j%2 else PETL,PLATE,b=.03,seg=1)
            s.cbox(i*w/3,-d/2+.3,w/6-.3,.1,0,3.3)
        else: p.cyl(.28,w/3-.6,i*w/3,-d/2+.45,H-.95,PETL,PLATE,axis='x',n=10,b=0)
    for x_,y_,n,a in((-7.2,3.6,'etagere',0),(-4.6,3.6,'rayon',0),(-2.9,-.5,'baril',0),(-2.3,.2,'baril_bleu',0),(2.2,3.6,'etagere',0),(-.2,3.5,'generateur',0),(2.4,1.0,'caisse',12),(5.6,2.8,'caisse',4)): s.prop('petit',n,x_,y_,.1,a)
    for i,(x_,y_) in enumerate(((-7.6,-1.2),(-7.55,-.4))):
        for j in range(3-i): s.petit.tor(.32,.13,x_,y_,.24+j*.25,DRK,CLOTH,n=14,m=6)
    s.lampe(-w/3,0,3.7,110,'#ffc98a',1);s.lampe(0,0,3.7,110,'#ffc98a',1);s.lampe(0,-d/2-1,3.4,120,'#ffb066',1);s.zone('garages','Les garages',-w/2,-d/2,w/2,d/2,-.3,5.5,1,'a_garage')
    p=s.gros;p.lathe([(.34,0),(.34,.12),(.28,.2),(.28,1.5),(.36,1.62),(.36,1.75),(.2,2.0),(.05,2.1)],w/2+2.2,-d/2-1.5,0,RED,METAL,n=12);p.cyl(.2,.05,w/2+2.2,-d/2-1.8,1.35,CRM,axis='y',n=12,b=0,emit=.4);p.tube([(w/2+2.5,-d/2-1.5,1.3),(w/2+2.9,-d/2-1.6,.5),(w/2+2.6,-d/2-1.7,.25),(w/2+2.35,-d/2-1.8,.9)],.03,DRK,m=4,bend=.2);s.ccyl(w/2+2.2,-d/2-1.5,.36,-.5,2.1)
    s.ent('baril',-2.9,-7.2,s.sol(-2.9,-7.2));s.ent('caisse',2.4,-7.4,s.sol(2.4,-7.4));s.ent('caisse',3.6,-7.0,s.sol(3.6,-7.0));s.ent('spot',-w/3,.4,.1,0,id='jeep_garage1',type='jeep');s.ent('spot',0,.2,.1,0,id='jeep_garage2',type='jeep');s.ent('spot',3.4,-d/2-3,s.sol(3.4,-d/2-3),0,id='mecano',type='garde');s.ent('eclat',w/3,0,H+2.6,0,id='toit_garage');s.fin()
def vie(k,lot):
    if lot=='a':
        potager(k,112,318,-20);linge(k,90,297,60);potager(k,6,268,30)
        c=Site(k,60,306,float(T(60,306)),0);muret(c,[(1,24),(-1,34),(6,41)]);muret(c,[(27,11),(34,8),(40,9)]);c.fin()
        q=Site(k,41,301,float(T(41,301)),0);p=q.gros;p.box(.14,.14,3.2,0,0,-.3,BOISF,WOOD,b=.02,seg=1);p.box(2.0,.09,.5,.55,-.1,2.2,WOD,PLANCHE,b=.04,seg=1);p.box(1.7,.09,.4,-.45,-.1,1.6,'#7d5533',PLANCHE,b=.04,seg=1);q.ccyl(0,0,.1,0,3,2);q.fin()
    else:
        linge(k,28,378,-30,7);potager(k,96,385,10);c=Site(k,60,366,float(T(60,366)),0);muret(c,[(-17,-1),(-12,7),(-12,14)]);muret(c,[(8,-12),(6,-3)]);c.fin()
        # cimetière en terrasse derrière la chapelle
        s=Site(k,72,402,float(T(72,402)),8);r=random.Random(4)
        for i in range(8): x,y=-2+(i%4)*1.8,-1.4+(i//4)*2.6;z=s.sol(x,y);q=P();q.slab(sa.translate(sg.box(-.32,-.3,.32,.4).union(sg.Point(0,.4).buffer(.32)),0,0),0,.07,PIERRE,ROCHE,b=.03);d=q.data();d[0]=np.stack([d[0][:,0],d[0][:,2],d[0][:,1]+.3],1);d[1]=np.stack([d[1][:,0],d[1][:,2],d[1][:,1]],1);d[0]=d[0].reshape(-1,3,3)[:,::-1].reshape(-1,3);d[1]=d[1].reshape(-1,3,3)[:,::-1].reshape(-1,3);w=r.uniform(-8,8);coller(s,'petit',d,x,y+.07,z-.05,w);coller(s,'petit',d,x,y+.07,z-.05,w+180);s.cbox(x,y+.07,.32,.1,z-.2,z+1.0,0,2)
        s.ent('spot',0,-3,s.sol(0,-3),0,id='tombes',type='villageois');s.fin()
def main(l):
    alleger(.72);k=Pack('vallee_hameau'+l)
    if l=='a':
        terrain_occ(k,-8,250,150,352);place(k)
        maison(k,'m1',8.2,6.8,2,'#d9c9a3','#9a4a30',1,luc=0,balcon=1);maison(k,'m2',9.4,7.4,1,'#7fa39a','#b0603a',2,entre=1,luc=2,vol=RST);maison(k,'m6',8.6,6.8,2,'#c9835a','#7d4636',6,entre=2,luc=1,vol=PETD);maison(k,'m7',7.2,6.4,1,'#e0d2b0','#a8543a',7,luc=1,appentis=1,vol=PETL);maison(k,'m8',7.0,6.6,2,'#a9b59a','#8a4630',8,luc=0,tour=1,vol=OCR)
        vie(k,'a')
        for x,z in((36,262),(18,238),(46,290)): lampadaire(k,x+4.6,z,-90 if 1 else 90)
        k.ent('caisse',71,-341,12.1);k.ent('caisse',46,-318,12.1);k.ent('baril',72.5,-320,12.1);k.ent('patrouille',60,-316,12.1,0,id='hameau',pts=[[60,12.1,312],[76,12.1,322],[78,12.1,338],[62,12.1,348],[44,12.1,340],[43,12.1,322]]);k.zone('hameau','Le hameau des gardiens',0,-250,150,-420,0,60,0,'a_hameau')
        k.ent('eclat',PX,-PZ,16.6,0,id='fontaine')
    else:
        terrain_occ(k,0,335,156,424);maison(k,'m3',8.0,7.2,2,'#cdb68a','#94503a',3,luc=1,balcon=1,vol=RED);maison(k,'m4',9.0,7.2,1,'#b9a585','#7d4636',4,entre=3,luc=2,vol=PET,appentis=1);maison(k,'m5',7.4,7.0,2,'#d8b27a','#a8543a',5,luc=0,appentis=1,vol=PETD);maison(k,'m9',7.8,6.6,1,'#8fa8a0','#9a4a30',10,luc=1,tour=1,vol=RST)
        s=epicerie(k)
        # devanture : store rayé, étals, enseigne
        p=s.gros;G=np.array([[(-1.9+6.2*i/12-1.5,-3.86-1.75*j/3,3.0-.75*j/3-.10*(j==3)*(i%2)) for i in range(13)] for j in range(4)]);cc=np.array([[hexc(RED if i%2 else CRM) for i in range(13)] for j in range(4)]);nappe(p,G,cc,CLOTH,flip=True);nappe(p,G-[0,0,.03],cc*.6,CLOTH)
        for i,x_ in enumerate((-3.2,-2.1,-1.0)):
            p.box(1.0,.8,.5,x_,-4.5,.1,WOD,PLANCHE,b=.02,seg=1,rot=(12,0,0));r=random.Random(i);[p.sph(.10,x_-.36+(j%4)*.24,-4.75+(j//4)*.24,.66+(j//4)*.05,[OCR,'#7d9a46',RED][i],CLOTH,n=6) for j in range(12)]
        s.cbox(-2.1,-4.5,1.65,.42,0,.7,0,2);p.box(3.4,.12,.7,1.9,-4.02,3.0,PETD,PLANCHE,b=.05,seg=1)
        for i in range(8): p.box(.24,.03,.34,.55+i*.38,-4.10,3.18,CRM,METAL,b=.02,seg=1,emit=.35)
        s.ent('spot',-2,-5.9,s.sol(-2,-5.9),180,id='marchande',type='villageois');k.ents.insert(0,k.ents.pop());s.ent('spot',2.9,-4.7,s.sol(2.9,-4.7),0,id='colis_epicerie',type='colis');k.ents.insert(0,k.ents.pop());chapelle(k);garages(k);vie(k,'b')
        for x,z,a in((112,325,0),(98,334,180),(60,385,60)): lampadaire(k,x,z,a)
        x,z,_,y,_=PADS['relais_h'];relais(k,x,z,y,face(x,z),'hameau')
    for i,q in enumerate(k.ents): pass
    livrer(k,2048)
SITES=[];_m=maison
def maison(*a,**b): s=_m(*a,**b);SITES.append(s);return s
_mm=main
def main(l):
    global SITES
    _l=livrer
    import builtins
    def fini(k,res):
        for s in SITES: 
            if not getattr(s,'ok',0): s.ok=1;s.fin()
            nm=[e for e in k.ents if 0]
        # éclats sur les faîtes
        if l=='a': s=SITES[4];s.k.ent('eclat',*s.w(-3.4,-3.1),s.Z+s.ze+8.2,0,id='tourelle_m8');s=SITES[1];s.k.ent('eclat',*s.w(2.4,1.2),s.Z+s.ze+s.hr+2.6,0,id='cheminee_m2')
        else: s=SITES[2];s.k.ent('eclat',*s.w(0,0),s.Z+s.ze+s.hr+1.1,0,id='faite_m5')
        _l(k,1024)
    globals()['livrer']=fini;_mm(l)
if __name__=='__main__':
    for l in(sys.argv[1] if len(sys.argv)>1 else 'ab'): SITES.clear();main(l)
