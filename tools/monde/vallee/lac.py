"""Barrage voûte + salle des turbines ; îlot du labo, ponton, souterrain. python lac.py [barrage|labo]"""
from outils import *
def arcpts(cx,cy,r,a0,a1,z,n): return [(cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)),z) for a in np.linspace(a0,a1,n+1)]
def barrage():
    k=Pack('vallee_barrage');CX,CY=BAR['cx'],-BAR['cz'];A0,A1=90-54,90+54;Zc=7.;Zb=-30.
    terrain_occ(k,-400,140,-250,262,4)
    ri=lambda z:60.0-7.5*np.clip((Zc-z)/36,0,1)**1.5;re=lambda z:63.9+2.2*np.sin(np.clip((Zc-z)/36,0,1)*2.6)
    zs=np.array([6.4,5.2,2.,-2,-6,-10,-13.9,-14.1,-18,-22,-25,-30]);an=np.radians(np.linspace(A0,A1,49))
    def tache(G,amont):
        x,z=np.meshgrid(an,G[:,0,2]);v=.5+.5*np.sin(x*61+np.sin(x*23)*3);co=np.clip((Zc-z)/20,0,1);C=hexc('#97a09a')*(1+.10*np.sin(x*17+z*.6))[...,None];d=hexc('#4d5a55');m=(v**3*(.75-.35*co))[...,None];C=C*(1-m)+d*m
        if amont: b=np.clip((-13.9-z)/1.,0,1)[...,None];C=C*(1-b)+hexc('#c9c3ae')*b;b=np.clip((-21.9-z)/2,0,1)[...,None];C=C*(1-b)+hexc('#4a4f3a')*b
        else: b=np.clip((-20-z)/6,0,1)[...,None]*.7;C=C*(1-b)+hexc('#55613f')*b
        return C
    G=np.array([[(CX+re(z)*math.cos(a),CY+re(z)*math.sin(a),z) for a in an] for z in zs]);nappe(k.ext,G,tache(G,1),CONC,flip=True)
    G=np.array([[(CX+ri(z)*math.cos(a),CY+ri(z)*math.sin(a),z) for a in an] for z in zs]);nappe(k.ext,G,tache(G,0),CONC)
    # tablier de crête, corniches, parapets arrondis
    for rr,zz,f,c,l in(([59.1,64.9],[7.,7.],0,'#8d938c',ROUTE),([59.1,59.1],[7.,6.4],0,CON,CONC),([64.9,64.9],[6.4,7.],0,CON,CONC),([60.,59.1],[5.9,6.4],0,CON,CONC),([64.9,63.8],[6.4,5.9],0,CON,CONC)):
        G=np.array([[(CX+r*math.cos(a),CY+r*math.sin(a),z) for a in an] for r,z in zip(rr,zz)]);nappe(k.ext,G,var(c,G,.08),l,flip=l==ROUTE or True) if l==ROUTE else nappe(k.ext,G,c,l,flip=rr[0]==rr[1] and rr[0]<60)
    for r in(59.35,64.65):
        pr=[(-.22,7.),(-.22,7.85),(-.14,8.),(.14,8.),(.22,7.85),(.22,7.)];G=np.array([[(CX+(r+o)*math.cos(a),CY+(r+o)*math.sin(a),z) for a in an] for o,z in pr]);nappe(k.ext,G,var('#a9b0a6',G,.1),CONC,flip=True);k.arc_col(CX,CY,r-.22,r+.22,A0,A1,6.9,8.0,2,6)
    k.arc_col(CX,CY,59.1,64.9,A0-3,A1+3,6.2,7.,0,6)
    for z0,z1 in((-30,-21),(-21,-11),(-11,-2),(-2,6.3)): zm=(z0+z1)/2;k.arc_col(CX,CY,float(ri(zm)),float(re(zm)),A0-2,A1+2,z0,z1,0,6)
    # contreforts courbes aval, galerie de visite éclairée, passerelle
    for a in np.linspace(A0+8,A1-8,9):
        t=math.radians(a);pts=[(CX+(ri(z)-.35-1.6*((Zc-z)/37)**2)*math.cos(t),CY+(ri(z)-.35-1.6*((Zc-z)/37)**2)*math.sin(t),z) for z in(6.2,0,-7,-15,-23,-30)];k.ext.tube(pts,[.55,.6,.75,1.,1.3,1.6],'#8b948e',CONC,m=8);[k.cyl(q[0],q[1],1.0,z0,z1) for q,z0,z1 in((pts[1],-3,6.2),(pts[3],-19,-3),(pts[4],-30,-19))]
        if a>A0+10: t2=math.radians(a-5.5);c,s_=math.cos(t2),math.sin(t2);r=float(ri(-3.2));p=P();p.tor(.62,.12,0,0,0,PETD,rot=(90,0,0),n=12,m=4);p.cyl(.6,.08,0,.03,0,'#ffcf8a',axis='y',n=12,b=0,emit=.8);k.put('gros',p,CX+(r-.12)*c,CY+(r-.12)*s_,-1.4,a-5.5-90+180+180);
    r=float(ri(-5))-.9;ps=arcpts(CX,CY,r,A0+6,A1-6,-5,16);rt=arcpts(CX,CY,r-.8,A0+6,A1-6,-5,16)
    Gp=np.array([arcpts(CX,CY,q,A0+6,A1-6,-5,32) for q in(r-.85,r+1.)]);nappe(k.gros,Gp,var(STL,Gp,.1),PLATE,flip=True);nappe(k.gros,Gp-[0,0,.14],PETD,METAL);E=np.array([Gp[0],Gp[0]-[0,0,.14]]);nappe(k.gros,E,PETD,METAL,flip=False);garde(k.gros,rt,pas=2.6);k.arc_col(CX,CY,r-.85,r+1.,A0+6,A1-6,-5.3,-5.,0,6);k.arc_col(CX,CY,r-.88,r-.78,A0+6,A1-6,-5.,-3.95,3,6)
    for a in(A0+12,A1-12): t=math.radians(a);q=59.0;echelle(k,CX+q*math.cos(t),CY+q*math.sin(t),-5,7.6,a-90,True)
    # tour de prise au centre, pavillons de culée
    X,Y=CX,CY+67.4;p=k.ext;p.lathe([(4.6,-32),(4.4,5.9),(4.9,6.4),(4.9,7.),(4.2,7.),(4.15,13.2),(4.6,13.6),(4.6,14.0)],X,Y,0,'#a3a99f',CONC,n=26);Q=np.array([[(X+rr*math.cos(t),Y+rr*math.sin(t),z) for t in np.linspace(0,2*math.pi,25)] for rr,z in((5.3,13.7),(4.3,14.7),(2.9,16.6),(1.7,18.6),(.7,20.6),(.05,21.6))]);nappe(p,Q,var('#2f6f68',Q,.2),PLATE,ferme=True);k.gros.cyl(5.25,.12,X,Y,13.62,PETD,n=24,b=0);k.gros.sph(.45,X,Y,21.9,SOD,n=10,emit=.9);k.gros.cyl(.05,2,X,Y,22.2,DRK,n=5,b=0)
    k.cyl(X,Y,4.9,-32,7.);k.cyl(X,Y,4.25,7.,13.9);k.cyl(X,Y,4.0,13.9,15.6);k.cyl(X,Y,2.3,15.6,18.2);k.cyl(X,Y,1.0,18.2,21.7);s=Site(k,X,-Y,7,0);porte(s,0,-4.15,0,0,1.2,2.3,PETD,lampe=1)
    for a in(-150,-30,30,90,150): t=math.radians(a);fenetre(s,4.17*math.cos(t),4.17*math.sin(t),2.4,a+90,.9,1.7,vole=False,lum=.7)
    s.fin();k.lampe(X,Y-5.6,9.4,90,'#ffb066',1);k.ent('eclat',X,Y,23.4,0,id='tour_barrage')
    for a in(A0-1.5,A1+1.5):
        t=math.radians(a);x,y=CX+59.*math.cos(t),CY+59.*math.sin(t);s=Site(k,x,-y,7,a-90);s.ext.slab(rond(3.,3.,.4),-6,3.6,'#a3a99f',CONC,b=.1);Q=np.array([[(rr*math.cos(t_)*(1 if rr<1 else 1.1),rr*math.sin(t_)*(1 if rr<1 else 1.1),z) for t_ in np.linspace(0,2*math.pi,17)] for rr,z in((2.25,3.5),(1.7,4.2),(.9,5.3),(.05,6.)) ]);nappe(s.ext,Q,var('#2f6f68',Q,.2),PLATE,ferme=True);s.cbox(0,0,1.5,1.5,-6,3.6);s.ccyl(0,0,1.5,3.6,4.6);s.ccyl(0,0,.7,4.6,5.8);fenetre(s,0,1.52,1.0,180,.8,1.2,vole=False,lum=.5);s.fin()
    for a in np.linspace(A0+10,A1-10,6): t=math.radians(a);x,y=CX+59.75*math.cos(t),CY+59.75*math.sin(t);lampadaire(k,x,-y,a+90,7.,200)
    # trois vannes de fond : bouches, jets, écume
    for i,a in enumerate((80,90,100)):
        t=math.radians(a);c,s_=math.cos(t),math.sin(t);r=float(ri(-13))-.4;p=P();p.tor(1.5,.35,0,0,0,PETD,rot=(90,0,0),n=20,m=6);p.cyl(1.35,.4,0,.1,0,DRK,axis='y',n=18,b=0);p.box(4.2,1.4,.5,0,.4,1.8,CON,CONC,b=.1,seg=1);k.put('gros',p,CX+r*c,CY+r*s_,-13,a+90+180);k.cyl(CX+r*c,CY+r*s_,1.6,-14.6,-11)
        J=[];n=9
        for q in range(n+1):
            u=q/n;d=1.+15*u;z=-13-11.2*u**1.9;w=1.0+1.5*u;J.append([(CX+(r-d)*c-s_*w*math.cos(v),CY+(r-d)*s_+c*w*math.cos(v),z+w*.55*math.sin(v)*(1-.4*u)) for v in np.linspace(0,math.pi,7)])
        J=np.array(J);C=np.array([[hexc('#dff1ee')*(.75+.35*abs(math.sin(j*1.9+i))) for j in range(7)] for q in range(n+1)]);nappe(k.gros,J,C,CLOTH,emit=.18);nappe(k.gros,J-[0,0,.05],C,CLOTH,flip=True,emit=.18)
        for q in range(7): aa=q*.9;k.gros.sph(1.0,CX+(r-16)*c+1.9*math.cos(aa),CY+(r-16)*s_+1.9*math.sin(aa),-24.2,'#e6f3f0',CLOTH,sc=(1.2,1.2,.42),n=7,emit=.12)
    # ---- salle des turbines
    x,z,_,y,_=PADS['turbines'];s=Site(k,x,z,y,0);w,d,H=13.,22.,7.;BR='#9a5a40'
    s.ext.slab(sg.box(-w/2-3.2,-d/2-1.6,w/2+.8,d/2+.8).buffer(.3),-6,.1,CON,CONC,b=.08);s.cbox(-1.2,-.4,w/2+2.1,d/2+1.3,-6,.1)
    def mur_(x0,y0,x1,y1,z0,z1,t=.6):
        L=math.hypot(x1-x0,y1-y0);s.solid('ext',L,t,z1-z0,(x0+x1)/2,(y0+y1)/2,z0,BR,BRICK,math.degrees(math.atan2(y1-y0,x1-x0)),.06);nx,ny=(y1-y0)/L,-(x1-x0)/L;cxm,cym=(x0+x1)/2,(y0+y1)/2;s_=-1 if (cxm*nx+cym*ny)>0 else 1;s.int.box(L-(.0),.06,z1-z0,cxm+nx*s_*(t/2+.03),cym+ny*s_*(t/2+.03),z0,'#8fa39b',WTILE if z1<4 else CONC,b=0,rot=(0,0,math.degrees(math.atan2(y1-y0,x1-x0))))
    X=w/2-.3;Y=d/2-.3;mur_(X,-d/2,X,d/2,0,H);mur_(-w/2,Y,w/2,Y,0,H);mur_(-X,-d/2,-X,-7.7,0,3.9);mur_(-X,-4.3,-X,d/2,0,3.9);mur_(-X,-d/2,-X,d/2,3.9,H);mur_(-w/2,-Y,-1.7,-Y,0,3.9);mur_(1.7,-Y,w/2,-Y,0,3.9);mur_(-w/2,-Y,w/2,-Y,3.9,H)
    s.int.slab(sg.box(-w/2+.3,-d/2+.3,w/2-.3,d/2-.3),.0,.14,'#7f8f88',CHECK,b=0)
    t=np.linspace(0,math.pi,13);R=w/2+.5;G=np.array([[(-R*math.cos(a),yy,H-.1+R*.5*math.sin(a)) for a in t] for yy in np.linspace(-d/2-.6,d/2+.6,9)]);nappe(s.ext,G,var('#3f7a72',G,.2),PLATE);nappe(s.int,G-[0,0,.14],'#6d8781',PLATE,flip=True)
    for yy,f in((-d/2-.6,False),(d/2+.6,True)): E=np.array([[(-R*math.cos(a),yy,H-.1+R*.5*math.sin(a)-dz) for a in t] for dz in(0,.14)]);nappe(s.ext,E,PETD,METAL,flip=f)
    for yy,sg_ in((-d/2+.05,-1),(d/2-.05,1)):
        Q=[(-R*.97*math.cos(a),yy,H-.12+R*.49*math.sin(a)) for a in t];tri(s.ext,[q for j in range(12) for q in((Q[0],Q[j+1],Q[j]) if sg_>0 else (Q[0],Q[j],Q[j+1]))],BR,BRICK);Q=[(q[0],q[1]-sg_*.6,q[2]) for q in Q];tri(s.int,[q for j in range(12) for q in((Q[0],Q[j+1],Q[j]) if sg_<0 else (Q[0],Q[j],Q[j+1]))],'#8fa39b',CONC)
        q=P();q.cyl(1.35,.08,0,-.03,H+1.35,'#ffcf8a',axis='y',n=20,b=0,emit=.6);q.tor(1.42,.14,0,-.05,H+1.35,PIERRE,ROCHE,rot=(90,0,0),n=20,m=5);[q.tube([(1.35*math.cos(a),-.10,H+1.35+1.35*math.sin(a)),(-1.35*math.cos(a),-.10,H+1.35-1.35*math.sin(a))],.045,PETD,m=3) for a in(0,.785,1.571,2.356)];coller(s,'gros',q,0,yy+sg_*.02,0,0 if sg_<0 else 180)
    for a0,a1 in((0,4),(4,8),(8,12)):
        xa,xb=-R*math.cos(t[a0]),-R*math.cos(t[a1]);za,zb=H-.1+R*.5*math.sin(t[a0]),H-.1+R*.5*math.sin(t[a1])
        if a0==4: s.cbox((xa+xb)/2,0,(xb-xa)/2,d/2+.6,H+1.2,za+.35)
        elif a0==0: s.crampe(xa,0,xb,0,d+1.2,za,zb)
        else: s.crampe(xb,0,xa,0,d+1.2,zb,za)
    for yy in(-8.6,-1.2,3.0,7.2):       # hautes baies cintrées
        for xx,rz,lt in((-w/2-.02,-90,'gros'),(w/2+.02,90,'gros'),(-w/2+.68,90,'petit'),(w/2-.68,-90,'petit')):
            if yy==-8.6 and 1: 
                if lt=='gros' and rz==-90: pass
            fenetre(s,xx,yy,1.5 if yy>-8 else 4.4,rz,1.9 if yy>-8 else 1.4,3.6 if yy>-8 else 1.5,vole=False,lum=.55,lot=lt)
    for xx,yy,a,W_ in((-X,-6,-90,3.4),(0,-Y,0,3.4)): q=P();q.box(.35,.8,4.05,-W_/2-.1,0,0,PIERRE,ROCHE,b=.05,seg=1);q.box(.35,.8,4.05,W_/2+.1,0,0,PIERRE,ROCHE,b=.05,seg=1);q.box(W_+.7,.9,.45,0,0,3.85,PIERRE,ROCHE,b=.06,seg=1);coller(s,'gros',q,xx,yy,0,a)
    for i,yy in enumerate((-5.2,.8,6.8)):     # turbines
        p=s.gros;p.lathe([(2.35,.1),(2.35,.55),(2.05,.75),(1.95,2.1),(2.1,2.2),(2.1,2.45),(1.5,2.75),(.8,2.95),(.75,3.5),(.45,3.75),(0,3.8)],1.6,yy,0,PET,n=26);[p.tor(rr,.07,1.6,yy,zz,cc,n=26,m=4) for rr,zz,cc in((2.36,.5,OCR),(1.99,1.4,PETL),(2.12,2.33,OCR),(.77,3.2,YEL))];p.tor(.62,.03,1.6,yy,3.82,MNT if i!=1 else RED,n=16,m=4,emit=.9)
        for a in range(8): t_=a*math.pi/4;p.box(.12,.35,1.3,1.6+2.0*math.cos(t_),yy+2.0*math.sin(t_),.72,PETD,b=0,rot=(0,0,math.degrees(t_)+90))
        p.tube([(3.4,yy,1.0),(5.2,yy,1.0),(5.9,yy,1.0)],.62,PETL,PLATE,m=12);p.tor(.66,.09,4.6,yy,1.0,OCR,rot=(0,90,0),n=14,m=4);s.ccyl(1.6,yy,2.2,0,2.6);s.ccyl(1.6,yy,.8,2.6,3.8);s.cbox(4.7,yy,1.3,.62,0,1.65)
    p=s.gros;p.box(.35,d-1.4,.4,-5.6,0,6.0,OCR,METAL,b=.03,seg=1);p.box(.35,d-1.4,.4,5.6,0,6.0,OCR,METAL,b=.03,seg=1);p.box(11.4,.9,.55,0,3.6,6.4,YEL,METAL,b=.04,seg=1);p.box(1.1,1.2,.5,-1.5,3.6,6.0,PETD,b=.05,seg=1);p.tube([(-1.5,3.6,6.0),(-1.5,3.6,3.7)],.04,DRK,m=4);p.tor(.2,.06,-1.5,3.6,3.5,DRK,rot=(90,0,0),n=10,m=4,a0=-60,a1=200);s.cbox(0,3.6,5.7,.45,6.4,6.95)
    for q in(-5.6,5.6): s.cbox(q,0,.18,d/2-.7,6.0,6.4)
    for n_,xx,yy,a in(('console',-4.9,9.6,30),('armoire_med',-3.2,10.2,0),('pupitre',-2.6,4.0,-90),('pupitre',-2.6,-2.2,-90),('caisse',4.9,-9.6,10),('baril',5.4,-8.2,0),('extincteur',-5.85,-2.6,90)): s.prop('petit',n_,xx,yy,.14,a)
    for yy in(-7,0,7): s.lampe(-1.5,yy,6.0,150,'#ffd29a',0)
    s.lampe(-w/2-2,-6,3.6,110,'#ffb066',1);s.zone('turbines','La salle des turbines',-w/2+.5,-d/2+.5,w/2-.5,d/2-.5,-.3,10,1,'a_machines');s.ent('spot',-4.2,8.6,.14,120,id='turbinier',type='garde');s.ent('spot',-w/2-2.2,-7.5,.1,-90,id='quai_turbines',type='garde');s.ent('carnet',-4.4,9.4,1.05,0,id='turbines');s.ent('spot',-4.8,-9.2,.14,0,id='bobine_barrage',type='bobine');s.ent('spot',-4.6,1.0,.14,90,id='rep_barrage',nom='La salle des turbines',type='repaire');s.ent('caisse',4.6,10.0,.14);s.ent('baril',-w/2-2.6,5.2,.1);s.ent('caisse',-w/2-2.4,3.6,.1);s.ent('caisse',-w/2-2.3,4.6,.1);s.ent('eclat',4.8,3.6,7.6,0,id='pont_roulant');s.ent('eclat',0,0,H+4.2,0,id='toit_turbines')
    s.fin()
    for (a,x1) in((66,-304.2),(61,-300.2),(56,-296.2)):   # conduites forcées
        t=math.radians(a);r=float(ri(-2))+.5;q0=(CX+r*math.cos(t),CY+r*math.sin(t),-2.);q1=(CX+(r-3)*math.cos(t),CY+(r-3)*math.sin(t),-2.6);q2=(x1,-205.,-18.8);q3=(x1,-209.,-19.6);q4=(x1,-211,-19.6);pts=[q0,q1,q2,q3,q4];k.gros.tube(pts,1.05,'#a65a34',METAL,m=12,bend=1.4);ctube(k,[q1,q2,q4],1.0,0,1.4)
        for f in(.12,.32,.52,.72,.92): g=np.array(q1)+(np.array(q2)-q1)*f;d_=np.array(q2)-q1;k.gros.tor(1.1,.11,g[0],g[1],g[2],PETD,rot=(0,90+math.degrees(math.atan2(-d_[2],math.hypot(d_[0],d_[1]))),math.degrees(math.atan2(d_[1],d_[0]))),n=14,m=4)
    # quai, barque, poste de garde de crête
    noye(k,-330,184,'sous_jets');noye(k,-305,128,'lac_barrage');k.zone('barrage','Le barrage',-400,-140,-255,-262,-40,60,0,'a_barrage');k.ent('spot',-316.5,-226,-22,-90,id='barque_barrage',type='barque');k.ent('spot',CX+62*math.cos(math.radians(50)),CY+62*math.sin(math.radians(50)),7,0,id='crete_e',type='garde');k.ent('spot',CX+62*math.cos(math.radians(125)),CY+62*math.sin(math.radians(125)),7,0,id='crete_o',type='garde');k.ent('spot',CX,CY+61,7,180,id='vue_barrage',type='vue');k.ent('spot',-268,-186,7,-60,id='jeep_barrage',type='jeep')
    k.ent('patrouille',CX,CY+62,7,0,id='crete',pts=[[round(q[0],1),7,round(-q[1],1)] for q in arcpts(CX,CY,62,A0+4,A1-4,7,8)]);k.ent('eclat',CX+r*0+float(ri(-5)-.9)*math.cos(math.radians(100)),CY+float(ri(-5)-.9)*math.sin(math.radians(100)),-4.1,0,id='passerelle_barrage')
    x,z,_,y,_=PADS['relais_b'];relais(k,x,z,y,200,'barrage');livrer(k,1024)
def labo():
    k=Pack('vallee_labo');x,z,_,y,_=PADS['ilot'];terrain_occ(k,-330,-180,-270,-120,4,.3);s=Site(k,x,z,y,-90);R=9.2;p=s.ext  # façade vers l'ouest... côté est ouvert
    p.lathe([(R+2.2,-5),(R+2.2,.05),(R+1.9,.22),(R+.3,.22),(R+.3,.3),(0,.3)],c='#8f9a94',layer=CONC,n=40);s.ccyl(0,0,R+2.1,-5,.22);s.ccyl(0,0,R+.3,.2,.3)
    n=60;rr=[0,2.2,2.6,5.8,6.2,R];G=np.array([[(r*math.cos(t),r*math.sin(t),.32) for t in np.linspace(0,2*math.pi,n+1)] for r in rr]);C=np.array([[hexc((PETL,'#dfe6e0')[(j//5+i)%2] if i in(1,3) else ('#c9d2cb' if i%2==0 else '#7fa39a'))*(.8+.2*math.sin(j*1.3+i)) for j in range(n+1)] for i in range(6)]);nappe(s.int,G,C,TILE,flip=True)
    # anneau de murs avec trois brèches
    br=[(-90,17),(35,15),(150,19)];ok=lambda a:all(abs((a-b+180)%360-180)>h for b,h in br);segs=[];a=-180
    while a<180:
        if ok(a+.5):
            b=a
            while b<180 and ok(b+.5): b+=1
            segs.append((a,b));a=b
        else: a+=1
    for a0,a1 in segs:
        m=max(2,int((a1-a0)/6));tt=np.radians(np.linspace(a0,a1,m+1));ht=lambda t:3.3+.35*math.sin(t*5)+(-.9 if any(abs((math.degrees(t)-b+180)%360-180)<h+4 for b,h in br) else 0)
        for (ra,rb,lt,cc,f) in((R+.25,R+.25,'ext','#b9c4bd',True),(R-.12,R-.12,'int','#a9c0b7',False)): G=np.array([[(r_*math.cos(t),r_*math.sin(t),z_ if z_<1 else ht(t)) for t in tt] for r_,z_ in((ra,.2),(rb,3))]);nappe(s.g[lt],G,var(cc,G,.2,3,.08),WTILE if lt=='int' else CONC,flip=not f)
        G=np.array([[(r_*math.cos(t),r_*math.sin(t),ht(t)) for t in tt] for r_ in(R-.12,R+.25)]);nappe(s.ext,G,'#c9d2cb',CONC,flip=True)
        for t in(tt[0],tt[-1]): Q=[(r_*math.cos(t),r_*math.sin(t),z_) for r_,z_ in((R-.12,.2),(R+.25,.2),(R+.25,ht(t)),(R-.12,ht(t)))];o=(0,1,2,0,2,3) if t==tt[-1] else (0,2,1,0,3,2);tri(s.ext,[Q[i] for i in o],'#8d9891',CONC)
        for i in range(m):
            t=(tt[i]+tt[i+1])/2;X,Y=(R+.06)*math.cos(t),(R+.06)*math.sin(t);s.cbox(X,Y,.19,(R+.2)*math.tan((tt[1]-tt[0])/2)+.02,.2,ht(t),math.degrees(t))
    # coupole : douze nervures, quatre anneaux, verrières brisées
    prof=lambda u:((R+.05)*math.cos(u)**.9 if u<1.56 else .9,3.3+6.6*math.sin(u));U=np.linspace(0,1.45,7);r=random.Random(12);p=s.gros
    for i in range(12):
        t=i*math.pi/6;c,q=math.cos(t),math.sin(t);cas=i in(2,3,7);m=4 if cas else 7;pts=[(prof(u)[0]*c,prof(u)[0]*q,prof(u)[1]) for u in U[:m]]
        if cas: e=pts[-1];pts.append((e[0]*.95,e[1]*.95+.2,e[2]+.5))
        p.tube(pts,.13,'#3d6e68',METAL,m=5);ctube(k,[(*s.w(a_[0],a_[1]),a_[2]+s.Z) for a_ in pts],.16,0,1.6)
    for j,u in enumerate(U[1:]):
        rr_,z_=prof(u)
        for i in range(12):
            if (i in(2,3) and j>1) or (i==7 and j>3): continue
            a0,a1=i*30,(i+1)*30;p.tube([(rr_*math.cos(math.radians(a)),rr_*math.sin(math.radians(a)),z_) for a in(a0,(a0+a1)/2,a1)],.07,'#3d6e68',METAL,m=4)
    p.tor(1.25,.2,0,0,9.85,OCR,n=22,m=6);s.ccyl(0,0,1.4,9.65,10.05)
    for i in range(12):
        for j in range(6):
            if r.random()<.46 or i in(2,3): continue
            a=[math.radians(i*30+q) for q in(1.5,15,28.5)];ua,ub=U[j]+.02,U[j+1]-.02;G=np.array([[(prof(u)[0]*math.cos(t)*.995,prof(u)[0]*math.sin(t)*.995,prof(u)[1]) for t in a] for u in(ua,ub)])
            if r.random()<.45: G[1,r.choice((0,2))]=G[0,1]*.5+G[1,1]*.5     # vitre cassée en biais
            nappe(p,G,'#8fd0c6' if r.random()<.7 else '#bfe6da',WTILE*0+METAL,emit=.10);nappe(p,G*[.995,.995,1]-[0,0,.03],'#5fa79c',METAL,flip=True,emit=.10)
    # salle ronde : cuve brisée, consoles en arc, sol jonché
    p.lathe([(0,.3),(2.1,.3),(2.15,.45),(1.9,.95),(1.7,1.0),(1.65,.8),(0,.8)],c=PETD,n=26);p.tor(1.8,.08,0,0,1.02,MNT,n=26,m=5,emit=.9);p.lathe([(1.55,.8),(1.55,.86),(0,.86)],c='#4fe0c0',layer=CLOTH,n=22,emit=.55);p.lathe([(0,4.4),(1.6,4.4),(1.8,4.2),(1.8,3.8),(1.5,3.7),(0,3.7)],c=PETD,n=22);[p.tube([(1.75*math.cos(a),1.75*math.sin(a),.9),(1.75*math.cos(a),1.75*math.sin(a),3.9)],.08,STL,m=5) for a in(.4,2.0,3.6,5.2)]
    for i in range(9):
        a=i*.7+.2;zz=r.uniform(.5,1.9);G=np.array([[(1.62*math.cos(a+q*.32),1.62*math.sin(a+q*.32),.95+v*zz*(1 if q!=1 else 1.35)) for q in range(3)] for v in(0,1)]);nappe(p,G,'#a9f0dd',METAL,emit=.22);nappe(p,G*[.98,.98,1],'#a9f0dd',METAL,flip=True,emit=.22)
    s.ccyl(0,0,2.1,.2,1.0);s.ccyl(0,0,1.8,3.7,4.4)
    for i in range(8): t_=i*.9;p.tube([(1.4*math.cos(t_),1.4*math.sin(t_),4.4),(2.2*math.cos(t_),2.2*math.sin(t_),5.6),(1.0*math.cos(t_),1.0*math.sin(t_),9.7)],.05,DRK,CLOTH,m=4)
    for a,n_ in((65,'console'),(90,'console'),(115,'console'),(200,'cuve_verre'),(225,'armoire_med'),(-20,'lit_medical'),(-45,'perfusion'),(5,'classeur'),(180,'gravats'),(250,'table_retournee')): t=math.radians(a);rr_=R-1.35;s.prop('petit',n_,rr_*math.cos(t),rr_*math.sin(t),.32,a-90)
    s.prop('petit','gravats',3.4,-3.2,.32,40);s.prop('petit','pile_dossiers',-3.2,4.4,.32,20)
    # annexes échouées : trois cylindres qui plongent, mât couché
    for (x0,y0,x1,y1,z0,z1,rc) in((3.,10.5,9.5,21.,2.2,-2.6,2.3),(-9.5,5.5,-21,10.5,2.0,-3.2,2.1)):
        a,b=np.array([x0,y0,z0]),np.array([x1,y1,z1]);d=b-a;L=np.linalg.norm(d);q=P();q.lathe([(0,-.2),(rc*.7,-.1),(rc,.3),(rc,L*.3),(rc*1.06,L*.32),(rc*1.06,L*.35),(rc,L*.37),(rc,L-.6),(rc*.8,L-.1),(0,L)],c='#7fa39a',layer=PLATE,n=20);[q.tor(rc*1.02,.1,0,0,L*f,OCR,n=20,m=4) for f in(.12,.62,.86)]
        el=math.degrees(math.acos(d[2]/L));az=math.degrees(math.atan2(d[1],d[0]));p_=q.data();E=np.array(Euler((0,math.radians(el),math.radians(az))).to_matrix());p_[0]=p_[0]@E.T+a;p_[1]=p_[1]@E.T;coller(s,'gros',p_);ctube(k,[(*s.w(*a[:2]),a[2]+s.Z),(*s.w(*b[:2]),b[2]+s.Z)],rc*.93,0,2.0)
        for f in(.3,.55): c_=a+d*f+[0,0,rc*.98];p.tor(.55,.09,*c_,PETD,rot=(0,0,0),n=14,m=4);p.sph(.5,*(c_-[0,0,.1]),'#8fd0c6',METAL,sc=(1,1,.35),n=10,emit=.35)
    treillis(p,(-3,-11.,-.3),(8.5,-15.5,6.8),1.1,.5,1.7,'#a65a34',.05);ctube(k,[(*s.w(-3,-11.),s.Z-.3),(*s.w(8.5,-15.5),s.Z+6.8)],.5,1,1.6);p.lathe([(0,0),(.6,.12),(1.1,.42),(1.4,.85),(1.34,.86),(.55,.2),(0,.1)],8.6,-15.6,6.9,CRM,n=18,rot=(35,20,0));s.ent('eclat',8.7,-15.6,8.4,0,id='mat_labo')
    s.lampe(0,0,1.8,150,'#58f5c6',0,r=.5);s.lampe(4.5,4.5,3.2,60,'#8fe0ff',0);s.ent('eclat',0,0,11.2,0,id='coupole');s.ent('carnet',-3.1,4.2,1.7,0,id='labo');s.ent('spot',2.6,-2.6,.32,0,id='rep_labo',nom='Le labo englouti',type='repaire');noye(k,-322,-160,'noye_labo');noye(k,-279,-140,'annexe_noyee');s.ent('caisse',4.2,3.6,.32);s.ent('baril',-4.4,2.2,.32);s.ent('spot',0,-13.8,-1.8,0,id='barque_ilot',type='barque');X=R-.3;s.zone('labo','Le labo englouti',-X,-X,X,X,-.5,10.5,0,'a_labo');s.fin()
    # ---- ponton
    zl=-23.15;a=(-186.,-37.,-22.6)
    s=Site(k,-190,38,-23.15,0);p=s.gros;q=P()
    def pont(x0,y0,x1,y1,l):
        L=math.hypot(x1-x0,y1-y0);A=math.degrees(math.atan2(y1-y0,x1-x0));n=int(L/.34);rn=random.Random(int(L*7))
        for i in range(n): f=(i+.5)/n;p.box(.30,l+rn.uniform(-.12,.12),.07,x0+(x1-x0)*f,y0+(y1-y0)*f,-.07+rn.uniform(-.015,.015),rn.choice([BOISC,'#7d5a3c','#99704c']),WOOD,b=0,rot=(0,0,A+rn.uniform(-1.5,1.5)))
        nx,ny=-(y1-y0)/L,(x1-x0)/L
        for i in range(int(L/2.6)+1):
            f=i*2.6/L
            for o in(-1,1): X,Y=x0+(x1-x0)*f+nx*o*l*.5,y0+(y1-y0)*f+ny*o*l*.5;p.cyl(.13,4.2+rn.uniform(0,.5),X,Y,-3.6,'#5d4433',WOOD,n=7,b=0,rot=(rn.uniform(-3,3),rn.uniform(-3,3),0))
        s.cbox((x0+x1)/2,(y0+y1)/2,L/2,l/2,-.3,0,A)
    pont(4,.6,-15,1.8,2.2);pont(-14,-3.6,-14.6,6.6,2.6);s.crampe(-1,1,5.5,.55,2.2,-.02,s.sol(5.5,.55))
    for xx,yy in((-15.4,6.2),(-15.2,-3.2)): p.lathe([(.05,0),(.05,1.9),(.22,2.0),(.24,2.35),(.1,2.5),(0,2.52)],xx,yy,0,DRK,n=8);p.sph(.17,xx,yy,2.17,'#ffd6a0',n=8,emit=.9);s.lampe(xx-.5,yy,2.1,90,'#ffb066',1)
    s.prop('petit','caisse',-13.2,5.6,0,20);s.prop('petit','baril_bleu',-13.4,-2.8,0,0);p.tube([(-15.3,1,.35),(-15.7,1.3,.1),(-15.9,1.7,-.4)],.05,CRM,CLOTH,m=5);s.ent('spot',-17.2,1.8,-.85,-90,id='barque_ponton',type='barque');s.ent('spot',-14.2,.6,0,-90,id='ponton',type='banc');noye(k,-204,33,'sous_ponton');s.ent('spot',-13.6,3.2,.0,-90,id='rep_ponton',nom='Le ponton de Basile',type='repaire')
    # cabane de pêcheur
    h=Site(k,-178,52,float(T(-178,52)),-70)
    if abs(h.sol(2,2)-h.sol(-2,-2))<4: pass
    h.fin();s.fin()
    # ---- souterrain : berge -> prison
    B=[(-146,20,-22.02),(-137.5,20,-22.),(-119,16.5,-18.2),(-110,16.5,-18.2),(-85,23.5,-11.6),(-79,23.5,-11.6),(-63,20,-7.),(-60,20,-7.)];Wd=[2.8,2.8,2.8,5.2,2.8,2.8,2.8,2.8]
    B.insert(3,(-117,16.5,-18.2));Wd=[2.8,2.8,2.8,5.,5.,2.8,2.8,2.8,2.8]
    galerie(k,B[1:],Wd[1:],3.55,'#5f665f','#4a4a40',4.2,seed=7,cbois='#4d3b2c');C=B[0];galerie(k,B[:2],2.8,3.55,'#5f665f','#4a4a40',0,seed=8)
    portail(k,-144,-20,-22,'x+',2.8,3.5,'#6f756c',larg=4.5,sup=4.6,prof=3.2,av=.6)
    q=k.gros;[q.tube([(-144.4,20+o,-22),(-144.4,20+o,-18.8)],.05,RST,METAL,m=4) for o in(-1.25,-.9,-.55)];p=P();[p.tube([(i*.3,0,0),(i*.3,0,2.7)],.04,RST,METAL,m=4) for i in range(5)];[p.tube([(-.1,0,zz),(1.4,0,zz)],.05,RST,METAL,m=4) for zz in(.4,2.3)];k.put('gros',p,-142.6,21.3,-22,-62)
    for x_,y_,z_ in((-133,20.9,-19),(-113.5,18.6,-15.9),(-96,21.6,-12.3),(-70,22.6,-6.4)): q.sph(.12,x_,y_,z_,'#ffd6a0',n=8,emit=1);q.box(.24,.24,.1,x_,y_,z_+.12,DRK,b=0);k.lampe(x_,y_-.3,z_-.15,38,'#ffb066',0)
    for n_,x_,y_,a in(('lit_simple',-113.6,18.2,0),('caisse',-116.2,18.1,8),('etagere',-111.2,14.5,180),('sac',-115.4,14.7,0)): k.prop('petit',n_,x_,y_,-18.2,a)
    k.ent('spot',-113.6,-0+16.2,-18.2,0,id='rep_souterrain',nom='Le vieux souterrain',type='repaire');k.ent('eclat',-98,21.2,-12.6,0,id='souterrain');k.ent('carnet',-116.2,18.1,-17.35,0,id='souterrain');k.zone('souterrain','Le vieux souterrain',-144,25.5,-60,13,-23,-3,1,'a_tunnel');k.ent('raccord',-60,20,-7,90,id='prison',larg=2.8,haut=3.55)
    livrer(k,1024)
if __name__=='__main__':
    for f in sys.argv[1:] or('barrage','labo'): globals()[f]()
