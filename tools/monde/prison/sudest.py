"""Sud-est : ateliers sous deux verrières courbes, boutique de Nour, buanderie, toits à linge."""
from commun import *
from nord import pont_leger
def yaw_mur(v,u): n=v.N(u);return n
def fissure(k,v,o,z,id,ep):
    n=v.N(o['u']);x,y=v.P(o['u']);k.ent('fissure',x,y,z,k.cap(*n),id=id,w=o['w'],h=round(o['zt'],2),ep=ep)
def construire():
    k=K('prison_sudest');T0=trous_poly()
    # ================= ATELIERS
    r0,r1,a0,a1=ATE;F=sect_a(*ATE,3);v=Voie.poly(F.buffer(-.25));U=lambda r,a:v.proche(*pol(r,a));h=7.
    o=[O(U(36,304),4.2,0,3.9,'cintre',OCR),O(U(60,316),3.,0,3.2,'cintre',OCR),O(U(48,330),3.,0,3.2,'cintre',OCR),O(U(47,298),2.2,0,3.,'porte',OCR)]
    for q,i in zip(o,('atelier','atelier_buanderie','atelier_cour','atelier_ouest')): k.porte(i,v,q,0)
    fx=O(U(54.5,298),2.4,0,2.7,'rect',None);o.append(fx);fissure(k,v,fx,0,'fis_atelier',.5)
    for r,a in((36,311),(36,316),(36,322.5),(60,303),(60,308),(60,322),(60,326.5),(54.5,330),(41.5,330),(41,298)): o.append(O(U(r,a),2.2,2.6,5.4,'plein',PETL,verre=0 if a in(316,322) else 1))
    k.mur_v(v,0,h-.3,.5,o,ext(h-.3,PIE),inte(h-.3,'#3c4f52','#a8a893',YEL,PEEL,BRICK,1.5),haut=False);corniche(k,v,h+.05);acrotere(k,v,h,trous=[(U(36.2,314)-1.7,U(36.2,314)+1.7)]);pilastres(k,v,[U(r,a) for r,a in((36,300.5),(36,308),(36,313.6),(36,319.2),(36,326),(60,300.5),(60,305.5),(60,312),(60,319.4),(60,324.3),(60,328),(45,330),(51,330),(44,298),(50.5,298))],0,h-.4,.28,CRMD,.2)
    k.enseigne(v,1,.5,'ATELIERS',U(36,304),4.9,.8,PETD,'ext')
    k.dalle(F.buffer(-.1).difference(T0),-.02,0,'#767d74',CONC,le='int',dessous=False,chant=False,dec=[(secteur(46.8,47.0,299,329),YEL,CONC),(secteur(50.0,50.2,299,329),YEL,CONC),(secteur(47.,50.,299,329),'#6a6f68',CONC),(secteur(36,42.6,317.6,330),'#7d5a3c',WOOD)])
    V_=[(42.8,302,326),(53.2,302,326)];tv=[(r-2,r+2,b,c) for r,b,c in V_];tp=unary_union([secteur(*t) for t in tv])
    k.dalle(F.buffer(-.05).difference(tp),h-.3,h,'#6d7a74',CONC,'#9aa79b',CONC,PIE,'ext','int',dec=[(secteur(47.8,48.3,298,330),'#8a968c',CONC)])
    k.col_sect(r0+.2,r1-.1,a0+2.2,a1-2.2,h-.3,h,tv);[k.col_sect(r0+2.2,r1-2.2,a,b,h-.3,h) for a,b in((a0+.1,a0+2.2),(a1-2.2,a1-.1))]
    for r,b,c in V_:
        w=Voie.arc(0,0,r,b,c);verriere(k,w,-2,2,h+.35,1.5,5,3.4)
        for q in(Voie(arcpts(0,0,r+2,b,c)),Voie(arcpts(0,0,r-2,c,b)),Voie([pol(r-2,b),pol(r+2,b)]),Voie([pol(r+2,c),pol(r-2,c)])): k.balaye(q,[(.12,h),(.12,h+.3),(0,h+.4),(-.12,h+.4)],CRMD,CONC,'ext');k.balaye(q,[(-.12,h+.4),(-.12,h-.3)],CRMD,CONC,'int');k.col_mur(q,h-.3,h+.4,.24)
        for a,s in((b,1),(c,-1)):
            P_=[(-2+4*i/5,h+.35+1.5*math.sin(math.pi*i/5)**.75) for i in range(6)];T=[P_[0],P_[1],P_[4],P_[0],P_[4],P_[5],P_[1],P_[2],P_[3],P_[1],P_[3],P_[4]];q=[(*pol(r+x,a),z) for x,z in T];k.tri('verre',q,(0,0,1),hexv('#7fb0aa'),METAL);k.tri('verre',[z for i in range(0,len(q),3) for z in q[i:i+3][::-1]],(0,0,1),hexv('#7fb0aa'),METAL);k.box(*pol(r,a),1.9,.05,h+.4,h+1.6,a,1)
    # charpente : arcs rayonnants
    for a in range(301,330,4): k.tige('int',[(*pol(36.4,a),h-1.9),(*pol(38.2,a),h-.75),(*pol(47.9,a),h-.45),(*pol(57.8,a),h-.75),(*pol(59.6,a),h-1.9)],.14,PETD,5)
    for a in(303,311,319,327): x,y=pol(48,a);k.tour('int',[(.42,0),(.42,.35),(.22,.6),(.2,h-1.2),(.45,h-.5)],x,y,0,PET,METAL,10);k.cyl(x,y,.25,0,h-.3)
    # réserve cachée et descente de la Fosse
    si=[(1.5,'#3c4f52',PEEL),(1.58,YEL,METAL),(3.6,'#8c9a90',BRICK)];w=Voie(arcpts(0,0,55.,298.4,312.8)+[pol(59.7,312.8)]);f2=O(w.proche(*pol(55,305.5)),2.4,0,2.7,'rect',None);d=O(w.proche(*pol(58.2,312.8)),1.7,0,2.7,'porte',PETD);k.mur_v(w,0,3.6,.22,[f2,d],si,si,'int','int',cb=PETD);fissure(k,w,f2,0,'fis_fosse',.22);k.porte('fosse',w,d,0,'badge')
    t=T_ATE;k.garde(Voie(arcpts(0,0,t[0]-.1,t[2],t[3])),0,0,1.05);k.garde(Voie([pol(t[0]-.1,t[3]+.05),pol(t[1]+.1,t[3]+.05)]),0,0,1.05);k.neon(*pol(56.5,306),3.6+.0,36,1,NEO) if 0 else k.lampe(*pol(56.2,303),2.9,45,RED)
    # mezzanine et boutique de Nour
    m=secteur(36.2,42.4,318,329.8).intersection(F.buffer(-.4));k.dalle(m,3.25,3.5,'#7d5a3c',WOOD,CRMD,CONC,OCR,'int');k.col_sect(36.4,42.4,318,329.5,3.25,3.5);w=Voie(arcpts(0,0,42.3,318,329.5));k.garde(w,0,3.5,1.05,pas=2.2);k.garde(Voie([pol(40.7,318.1),pol(42.3,318.1)]),0,3.5,1.05);k.garde(Voie([pol(36.6,318.1),pol(38.3,318.1)]),0,3.5,1.05)
    w=Voie(arcpts(0,0,39.5,309.4,318));k.escalier(w,-1.1,1.1,0,3.5,'int','#7a8d86',PLATE,OCR,cs=PETD);[k.garde(w,s,lambda u:3.5*u/w.L,1.05,pas=2.) for s in(-1.05,1.05)]
    for r,a in((42.2,319.2),(41.1,324.9),(42.2,328.7)): k.cyl(*pol(r,a),.12,0,3.25);k.tige('int',[(*pol(r,a),0),(*pol(r,a),3.25)],.11,PETD,6)
    for r,a,n,ro in((37.4,323,'bureau',323+90),(37.3,326.6,'classeur',326.6+90),(41.0,328.2,'casier',329+180)): k.prop('petit',n,*pol(r,a),3.5,ro)
    k.spot('bureau',*pol(38.6,323),3.5,a=323+180,id='contremaitre')
    ws=Voie(arcpts(0,0,41.9,319.7,328));k.balaye(ws,[(.35,0),(.35,.95),(-.3,.95),(-.3,0)],OCRD,WOOD,'petit',bouts=False);k.balaye(ws,[(.42,.95),(.42,1.02),(-.38,1.02),(-.38,.95)],WOD,WOOD,'petit',lisse=2);k.col_mur(ws,0,1.0,.7,(),2)
    for i,(b,c,z) in enumerate(((.8,OCR,.18),(1.5,PETL,.3),(2.3,CRM,.12),(3.2,RED,.22),(4.2,YEL,.26),(5.,'#8b9d7a',.16))): p=L();p.box(.3,.22,z,0,0,0,c,CLOTH,b=.02);k.put('petit',p,*ws.P(b),1.02,320+i*23)
    for a in(320.5,323.8,327.1): k.prop('petit','etagere',*pol(36.95,a),0,a+90)
    k.spot('boutique',*pol(40.4,324),0,a=324,id='nour');k.spot('boutique',*pol(43.6,324),0,a=324+180,id='client');k.enseigne(ws,1,.7,'CHEZ NOUR',ws.L/2,.5,.42,CRM,'petit',off=.02);k.suspension(*pol(41.0,322),3.25,70,SOD,.7);k.suspension(*pol(41.,326.5),3.25,70,'#ff9a5a',.7)
    # machines et postes
    nn=0
    for r,a,n,ro in((44.6,300.8,'presse',300.8+180),(44.6,307,'etabli',307+90),(44.6,311,'etabli',311+90),(44.6,315,'etabli',315+90),(52.2,315.5,'etabli',315.5-90),(52.2,320,'etabli',320-90),(52.2,324.4,'scie',324-90),(57.6,327.5,'presse',327-90),(57.8,323.2,'perceuse',323-90),(57.8,319.6,'perceuse',319.6-90),(52.4,301.5,'scie',301),(52.4,308,'etabli',308-90)):
        x,y=pol(r,a);k.put('petit',k.modele(n),x,y,0,ro);sz=dict(presse=(.7,.6,2.6),etabli=(1.,.4,.92),perceuse=(.3,.4,2.),scie=(.9,.6,.9))[n];k.box(x,y,sz[0],sz[1],0,sz[2],ro,2 if sz[2]<1.3 else 0)
        A=math.radians(ro);fx_,fy=math.sin(A),-math.cos(A);dd=sz[1]+.62;k.spot('travail',x+fx_*dd,y+fy*dd,0,vers=(x,y),lieu='atelier');nn+=1
    # tableau électrique en panne
    a=310.6;p=L();p.box(1.5,.26,1.7,0,.0,.55,PETD,b=.03);p.box(1.3,.03,1.5,0,-.135,.65,CRMD,b=0);p.box(.05,.5,1.5,-.75,-.38,.65,PETL,b=0);p.box(.3,.02,.26,.42,-.155,1.8,YEL,b=0)
    for i in range(3):
        for j in range(5): p.box(.13,.05,.2,-.45+j*.18,-.17,.85+i*.32,DRK,b=0);p.box(.05,.04,.07,-.45+j*.18,-.2,.93+i*.32,(MNT if (i*3+j)%4 else RED),b=0,emit=.9)
    p.tube([(.5,-.17,1.5),(.6,-.3,1.2),(.45,-.32,.8),(.55,-.2,.6)],.025,OCR,m=5);p.tube([(.3,-.17,1.2),(.38,-.34,1.),(.2,-.25,.7)],.02,YEL,m=5)
    for x_ in(-.4,0,.4): p.tube([(x_,.02,2.2),(x_,.02,3.6)],.045,STL,m=5)
    x_,y_=pol(54.7,a);k.put('petit',p,x_,y_,0,a-90);k.box(x_,y_,.76,.16,0,2.3,a-90);k.lampe(*pol(53.6,a),2.9,45,NEO);k.spot('atelier',*pol(53.75,a),0,a=a,id='atelier_tableau')
    for r,a,n in((56.8,315.2,'caisse'),(38.6,300.5,'caisse'),(38.7,301.9,'baril'),(58.2,325.4,'generateur'),(47.5,328.2,'chariot'),(49.4,300,'baril_bleu')): k.prop('petit',n,*pol(r,a),0,a+90)
    for a in(302.5,308): k.prop('petit','etagere',*pol(54.55,a),0,a-90)
    for a in(303,309,315,321,327): k.suspension(*pol(45.2,a),h-.45,170,SOD,2.2,g=1.4);k.suspension(*pol(51.4,a),h-.45,150,SOD if a!=315 else NEO,2.2,g=1.4)
    # toiture des ateliers
    gaine(k,arcpts(0,0,57.4,301,327),h+.12,1.,.75);gaine(k,[pol(48,327.5),pol(57.4,327.5)],h+.12,.8,.6,PETL)
    for r,a in((39,300.5),(48.2,312),(39,328)): edicule(k,*pol(r,a),h,.6,1.3)
    k.tour('gros',[(.9,0),(.8,3.),(.65,7.),(.8,7.1),(.8,7.5),(.55,7.5),(.55,6.8)],*pol(48,301),h,OCRD,BRICK,16);k.cyl(*pol(48,301),.85,h,h+7.5);[k.tour('gros',[(.83,z),(.87,z+.1),(.8,z+.2)],*pol(48,301),h,PETD,METAL,16) for z in(1.6,3.4,5.2)]
    for a in(300,309,320,328): k.applique(*pol(35.98,a),5.2,a+180,170,SOD,1,'gros',1.7)
    # ================= BUANDERIE
    r0,r1,a0,a1=BUA;F=sect_a(*BUA,2.5);v=Voie.poly(F.buffer(-.22));U=lambda r,a:v.proche(*pol(r,a));h=4.9
    o=[O(U(65,316),3.,0,3.2,'cintre',OCR),O(U(72,300),2.2,0,2.9,'porte',OCR),O(U(72,326),2.2,0,2.9,'porte',OCR)]
    for q,i in zip(o,('buanderie','buanderie_ouest','buanderie_cour')): k.porte(i,v,q,0)
    fx=O(U(80,311.5),2.4,0,2.7,'rect',None);o.append(fx);fissure(k,v,fx,0,'fis_buanderie',.44)
    for r,a in((65,304),(65,309),(65,321.5),(80,303),(80,306.5),(80,316),(80,320),(80,323.3)): o.append(O(U(r,a),1.3,2.3,3.6,'rond',PETL,verre=1 if a!=309 else 0))
    k.mur_v(v,0,h-.3,.44,o,ext(h-.3,CRMD),inte(h-.3,'#7fa8a0','#dcd8c4',OCR,WTILE,WTILE,2.1),haut=False);corniche(k,v,h+.05,CRMD);acrotere(k,v,h,.38,CRMD)
    k.enseigne(v,1,.44,'BUANDERIE',U(65,316),3.72,.5,PETD,'ext')
    k.dalle(F.buffer(-.1),-.02,0,'#8fa39a',TILE,le='int',dessous=False,chant=False,dec=[(secteur(73.4,73.7,301,325),'#2a3b3d',PLATE)]);k.dalle(F.buffer(-.05),h-.3,h,'#6d7a74',CONC,'#c9d2c6',CONC,CRMD,'ext','int')
    k.col_sect(r0+.2,r1-.1,a0+1.9,a1-1.9,h-.3,h);[k.col_sect(r0+2,r1-2,a,b,h-.3,h) for a,b in((a0+.1,a0+1.9),(a1-1.9,a1-.1))]
    for a in(302.6,303.4,304.2,305.,305.8,306.6,307.4,308.2): k.prop('petit','lave_linge',*pol(79.1,a),0,a-90)
    for a in(314.4,315.5,316.6,317.7,318.8): k.prop('petit','sechoir',*pol(79.,a),0,a-90)
    for a in(305,320.2): k.prop('petit','table_pliage',*pol(70.3,a),0,a+90)
    k.prop('petit','table_pliage',*pol(74.6,321.5),0,321.5)
    for r,a in((75.4,306.5),(76,313),(68,301.8),(72.5,310.5)): k.prop('petit','chariot',*pol(r,a),0,a*7)
    for a in(303,307,310.5): k.prop('petit','etagere',*pol(65.8,a),0,a+90)
    for a in(318.3,318.9,319.5,320.1,320.7): k.prop('petit','casier',*pol(65.8,a),0,a+90)
    k.prop('petit','banc',*pol(66.9,319.5),0,319.5+90);k.spot('objet',*pol(66.9,319.5),.47,a=319.5,id='photo_casier')
    k.prop('petit','sac',*pol(77.8,320.6),0,20);k.prop('petit','baril_bleu',*pol(78.9,321.6),0)
    linge(k,*pol(68.2,313),*pol(76.2,313.6),0,2.5,6,11);linge(k,*pol(71.5,316.5),*pol(77.,317),0,2.5,4,12);k.tige('petit',[(*pol(76.8,a),h-.65) for a in range(302,326,3)],.13,STL,6);k.tige('petit',[(*pol(77.2,a),h-.5) for a in range(302,326,3)],.07,OCR,5)
    for r,a in((69,304),(69,310),(69,316),(69,322),(76,306),(76,312),(76,318),(76,323)): k.neon(*pol(r,a),h-.3,a+90,58,NEO if r<70 else SOD)
    for r,a,d in((77.6,304,300),(77.6,307,300),(71.6,305,125),(71.6,320.2,140),(77.3,316,316),(68.9,320.2,320)): k.spot('travail',*pol(r,a),0,a=d,lieu='buanderie')
    for i,(b,c,r) in enumerate(((302,307,68.5),(302,307,71.5),(309,314,69),(318,323,68),(318,323,71),(318,323,74))): linge(k,*pol(r,b),*pol(r,c),h,2.2,5,20+i)
    for a in(304,308): k.tour('petit',[(.3,0),(.3,.9),(.5,1.),(.45,1.25),(0,1.35)],*pol(77.5,a),h,STL,METAL,10);k.cyl(*pol(77.5,a),.5,h,h+1.2)
    gaine(k,arcpts(0,0,76.9,311,323),h+.1,.9,.65);reservoir(k,*pol(74.5,311.5),h,1.3,2.,RST)
    for r,a,d in((64.98,311.5,311.5+180),(80.02,314,314),(64.98,320,140)): k.applique(*pol(r,a),4.,d,150,SOD,1,'gros',1.5)
    # passage couvert et passerelle de toit
    w=Voie(arcpts(0,0,62.5,312.4,319.6));k.dalle(secteur(60.1,64.9,312.4,319.6),4.35,4.5,PETL,PLATE,CRMD,CONC,OCR,'ext');k.col_sect(60.,65.,312.4,319.6,4.35,4.5)
    for a in(312.7,319.3): k.tige('gros',[(*pol(62.5,a),0),(*pol(62.5,a),4.35)],.13,PETD,6);k.cyl(*pol(62.5,a),.13,0,4.35)
    k.applique(*pol(60.02,313.4),3.6,313.4,90,SOD,0,'petit',1.2);pont_leger(k,pol(65.3,308),h+.0,pol(59.7,308),7.);pont_leger(k,pol(59.8,325),7.,pol(65.2,325),h) if 0 else None
    # ================= entités
    k.zone_sect('ateliers','Les ateliers',36.3,59.7,298.4,329.6,-.5,6.8,1,'a_boiler',5);k.zone_sect('buanderie','La buanderie',65.3,79.7,300.3,325.7,-.5,4.6,1,'a_laundry',4.5)
    c=lambda L_:[[round(pol(r,a)[0],2),0,round(-pol(r,a)[1],2)] for r,a in L_]
    k.ent('patrouille',*pol(48.5,301),0,id='ronde_ateliers',pts=c(((48.6,305),(48.6,309),(48.6,313.5),(48.6,317),(48.6,321),(48.6,325),(62.5,316),(67.5,316),(67.4,312))[:6]),boucle=0);k.spot('garde',*pol(49.5,326.4),0,a=310);k.spot('garde',*pol(67.6,324),0,a=314)
    for r,a,z,d,i in((59.3,328.5,5.8,325+180,0),(36.9,300,5.8,320,1),(79.2,325,4.2,325+180,2)): k.ent('camera',*pol(r,a),z,k.cap(*pol(1,d)),id='cam_se%d'%i)
    k.ent('eclat',*pol(48,301),7+8.2,id='ec_cheminee')
    P3=lambda r,a,z:[round(pol(r,a)[0],2),z,round(-pol(r,a)[1],2)]
    k.ent('eclat',*pol(75,322),6.1,id='ec_linge');k.ent('course',*pol(78,302),4.9,id='course_sudest',nom='Le fil à linge',pts=[P3(78,302,4.9),P3(74,306,4.9),P3(70,309,4.9),P3(62.5,308,6),P3(55.8,308,7),P3(48.2,316,7),P3(38,322,7),P3(38,314,7),P3(24,314,13.3),P3(9.5,314,20)])
    for tt,L_ in(('caisse',((38.8,306.5),(56.4,316.5),(63,321.5))),('baril',((58.6,314.2),(63.3,310.2)))):
        for r,a in L_: k.ent(tt,*pol(r,a),0)
    return k
