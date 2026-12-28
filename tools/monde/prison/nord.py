"""Nord : réfectoire en rotonde, cuisines, infirmerie."""
from commun import *
HR=8.6
def construire():
    k=K('prison_nord');X,Y=REF;R=13.75;v=Voie.arc(X,Y,R,0,360,s=.025);U=lambda a:v.proche(*pol(R,a,X,Y));T0=trous_poly()
    # ================= RÉFECTOIRE
    o=[O(U(270),4.4,0,3.7,'cintre',OCR),O(U(332),2.3,0,3.,'porte',OCR),O(U(208),2.3,0,3.,'porte',OCR)];k.porte('refectoire',v,o[0],0);k.porte('refectoire_est',v,o[1],0);k.porte('refectoire_ouest',v,o[2],0)
    for i,a in enumerate((64,116)): d=O(U(a),1.6,0,2.7,'porte',PETL);o.append(d);k.porte('cuisine_%d'%i,v,d,0)
    for a in(79,101): o.append(O(U(a),3.6,1.02,2.7,'coins',OCR))
    for a in(-8,14,36,144,166,188,230,250,290,310): o.append(O(U(a),1.7,4.0,7.4,'plein',PETL,verre=0 if a in(14,166) else 1))
    k.mur_v(v,0,HR-.3,.5,o,ext(HR-.3),inte(HR-.3,'#7d4a2c','#cfc3a4',PETL,hb=1.45),haut=False)
    corniche(k,v,HR+.05);pilastres(k,v,[U(a) for a in(3,25,47,133,155,177,198,220,240,259,281,300,321,343)],0,HR-.4,.3,CRMD,.2)
    k.enseigne(v,1,.5,'RÉFECTOIRE',U(270),4.75,.75,PETD,'ext')
    N_=30;k.dalle(disque(X,Y,R),-.02,0,'#a9a58f',CHECK,le='int',dessous=False,chant=False,dec=[(disque(X,Y,2.6),OCRD,TILE),(disque(X,Y,7.35).difference(disque(X,Y,7.1)),OCR,CONC),(disque(X,Y,11.6).difference(disque(X,Y,11.4)),PET,CONC)])
    rl=5.6;k.dalle(disque(X,Y,R+.05).difference(disque(X,Y,rl)),HR-.3,HR,'#6d7a74',CONC,'#a9b8a8',CONC,PIE,'ext','int',dec=[(disque(X,Y,9.8).difference(disque(X,Y,9.2)),'#8a968c',CONC)]);k.col_sect(rl,R+.1,0,360,HR-.3,HR,cx=X,cy=Y);u=U(270);acrotere(k,v,HR,trous=[(u-1.7,u+1.7)])
    # lanterne vitrée
    k.tour('ext',[(rl+.15,HR),(rl+.15,HR+.5),(rl-.1,HR+.52)],X,Y,0,PIE,CONC,30);k.tour('int',[(rl-.1,HR+.52),(rl-.1,HR-.3)],X,Y,0,CRMD,CONC,30);vl=Voie.arc(X,Y,rl,0,360);k.col_mur(vl,HR-.3,HR+.5,.3);k.col_mur(vl,HR+.5,HR+2.,.1,(),1)
    for a in range(0,360,20): k.tige('ext',[(*pol(rl,a,X,Y),HR+.5),(*pol(rl,a,X,Y),HR+2.)],.06,PETD,4)
    k.tour('verre',[(rl,HR+.5),(rl,HR+2.)],X,Y,0,'#7fb0aa',METAL,30);k.tour('verre',[(rl-.02,HR+2.),(rl-.02,HR+.5)],X,Y,0,'#7fb0aa',METAL,30)
    k.tour('ext',[(rl-.1,2.),(rl+.6,2.),(rl+.65,2.15),(rl-.6,2.6),(3.,3.4),(1.2,3.8),(1.1,4.3),(1.4,4.35),(.5,4.8),(0,4.85)],X,Y,HR,PET,PLATE,30);k.tour('int',[(0,3.4),(3,3.),(rl,2.)],X,Y,HR,CRMD,METAL,30)
    for r,z0,z1 in((6.2,2.,2.35),(4.9,2.35,2.8),(3.6,2.8,3.2),(2.3,3.2,3.6),(1.2,3.6,4.4)): k.cyl(X,Y,r,HR+z0,HR+z1)
    # fermes rayonnantes
    for i in range(12): a=i*30+15;k.tige('int',[(*pol(R-.2,a,X,Y),HR-2.2),(*pol(R-1.6,a,X,Y),HR-.85),(*pol(rl+.2,a,X,Y),HR-.5)],.13,PETD,5);k.tige('petit',[(*pol(rl,a,X,Y),HR-.35),(*pol(.3,a,X,Y),HR+1.7)],.05,PETD,4)
    k.suspension(X,Y,HR+2.6,420,SOD,3.6,g=2.4)
    for i in range(8): a=i*45+22;k.suspension(*pol(9.2,a,X,Y),HR-.3,130,SOD,3.6,g=1.4)
    # chaire de surveillance au centre
    k.tour('int',[(1.75,0),(1.6,.25),(1.6,1.05),(1.75,1.1),(1.75,1.2),(0,1.2)],X,Y,0,PET,PEEL,20);k.cyl(X,Y,1.7,0,1.2);w=Voie([(X,Y+3.6),(X,Y+1.6)]);k.escalier(w,-.7,.7,0,1.2,'int','#8a968c',PLATE,OCR,plein=0,cs=PETD);k.garde(Voie(arcpts(X,Y,1.62,118,422)),0,1.2,1.0,pas=1.4);k.prop('petit','pupitre',X,Y-1.0,1.2,0,.8,solide=False);k.spot('garde',X,Y,1.2,a=270,id='chaire')
    # tables
    n=0
    for r,L_ in((5.2,(0,52,128,180,232,308)),(9.4,(-52,-27,-2,23,157,182,207,232))):
        for a in L_:
            x,y=pol(r,a,X,Y);ro=a*2%90;k.prop('petit','table_plateaux' if n%5 in(0,2) else 'table_ronde',x,y,0,ro)
            for j in range(4):
                b=ro+45+90*j
                if n<48: sx,sy=pol(1.02,b,x,y);px,py=pol(1.36,b,x,y);k.spot('table',px,py,0,vers=(x,y),siege=[round(sx,2),.47,round(-sy,2)]);n+=1
    for a,p in((45,'poubelle'),(135,'poubelle'),(150,'distributeur'),(128,'fontaine')):
        if p!='fontaine': k.prop('petit',p,*pol(12.9,a,X,Y),0,a-90)
    for a in(79,101): x,y=pol(R-.75,a,X,Y);k.dalle(secteur(R-1.05,R-.1,a-9,a+9,X,Y),.9,.96,STL,METAL,cs=STL,le='petit');[k.tige('petit',[(*pol(R-.95,a+s,X,Y),0),(*pol(R-.95,a+s,X,Y),.9)],.03,PETD,4) for s in(-8.5,0,8.5)];k.col_sect(R-1.05,R-.2,a-9,a+9,.8,.96,cx=X,cy=Y,fl=2)
    vi=v;k.enseigne(v,-1,.5,'MANGE  ·  TAIS-TOI  ·  RENDS LE PLATEAU',U(90),3.25,.42,PETD)
    for a in(290,250): k.prop('petit','horloge' if a==290 else 'alarme',*pol(R-.27,a+7,X,Y),.9,a+7-90)
    # toit du réfectoire
    for a0,a1 in((20,120),(150,235)): gaine(k,arcpts(X,Y,11.8,a0,a1),HR+.12,.9,.7)
    for a in(135,300,340): edicule(k,*pol(11.5,a,X,Y),HR,.55,1.2)
    linge(k,*pol(10.5,262,X,Y),*pol(10.8,236,X,Y),HR,seed=5);reservoir(k,*pol(9.4,5,X,Y),HR,1.5,2.4,PET)
    for a in(214,326,20,160): k.applique(*pol(R+.27,a,X,Y),6.4 if a in(214,326) else 6,a,170,SOD,1,'gros',1.7)
    # ================= CUISINES
    P_=sect_a(*CUI,2);Q=P_.buffer(-.2);dr=disque(X,Y,R);ln=orient(Q).exterior.difference(dr.buffer(.05));ln=shapely.ops.linemerge(ln) if ln.geom_type!='LineString' else ln;vk=Voie(list(ln.coords));Uk=lambda x,y:vk.proche(x,y);h=5.
    o=[O(Uk(*pol(75.8,92.5)),3.2,0,3.3,'cintre',OCR),O(Uk(*pol(70,79)),1.8,0,2.8,'porte',OCR),O(Uk(*pol(70,101)),1.8,0,2.8,'porte',OCR)];k.porte('quai_cuisine',vk,o[0],0,'badge');k.porte('cuisine_jardin',vk,o[1],0);k.porte('cuisine_ouest',vk,o[2],0)
    for a in(82,85,88.5,97.5): o.append(O(Uk(*pol(75.8,a)),1.5,1.9,3.3,'coins',PETL,barre=1 if a!=97.5 else 0))
    k.mur_v(vk,0,h-.3,.4,o,ext(h-.3,CRMD),inte(h-.3,'#8fb3ab','#dcd8c4',OCR,WTILE,WTILE,2.2),haut=False,bouts=False);corniche(k,vk,h+.05,CRMD)
    Pin=P_.difference(disque(X,Y,R));k.dalle(Pin.buffer(.0).difference(T0),-.02,0,'#93a29a',TILE,le='int',dessous=False,chant=False,dec=[(secteur(71.6,71.9,80,100),'#2a3b3d',PLATE)])
    k.dalle(Pin,h-.3,h,'#6d7a74',CONC,'#c9d2c6',CONC,CRMD,'ext','int')
    r0,r1,a0,a1=CUI;k.col_sect(r0+2.2,r1-.05,a0+.1,a1-.1,h-.3,h);acrotere(k,vk,h,.38,CRMD)
    r0,r1,b0,b1=T_CUI;k.garde(Voie(arcpts(0,0,r0-.1,b0,b1)),0,0,1.05);k.garde(Voie([pol(r0-.1,b1+.05),pol(r1+.1,b1+.05)]),0,0,1.05)
    for i,a in enumerate((83.5,86.3,89.1,93.4,96.2)): k.prop('petit','cuisiniere' if i%2==0 else 'plan_prep',*pol(69.6,a),0,a+90);k.prop('petit','plan_inox' if i%2 else 'plan_prep',*pol(70.7,a),0,a-90)
    hv=Voie(arcpts(0,0,70.1,82,97.5));k.balaye(hv,[(1.0,2.75),(1.05,2.9),(.45,3.5),(-.45,3.5),(-1.05,2.9),(-1.0,2.75)],STL,METAL,'petit',bouts=True);k.balaye(hv,[(-1.15,2.56),(1.15,2.56)][::1],DRK,METAL,'petit') if 0 else None
    for a in(85,91,95): k.tour('petit',[(.35,3.4),(.35,4.7)],*pol(70.1,a),0,STL,METAL,10);k.tour('gros',[(.45,0),(.45,1.6),(.6,1.62),(.6,1.8),(.2,2.1),(0,2.1)],*pol(70.1,a),h,STL,METAL,12);k.cyl(*pol(70.1,a),.5,h,h+2)
    for a in(95,96.7,98.4): k.prop('petit','frigo',*pol(75.1,a),0,a-90)
    for r,a,n,ro in((67,80.2,'etagere',80.2+180),(73.5,99.9,'etagere',100),(66.2,99.6,'plan_inox',100),(68.4,99.9,'sac',0),(65.6,81.2,'baril_bleu',0),(72.3,80.9,'caisse',12)): k.prop('petit',n,*pol(r,a),0,ro)
    for a in(82,86,90,94,98): k.neon(*pol(72.6 if a>84 else 71.5,a),h-.3,a+90,70);k.neon(*pol(66.8,a),h-.3,a+90,55) if a in(82,98) else None
    for r,a,d in((68.5,84,90),(68.5,86.5,90),(68.4,93.2,90),(71.9,84,270),(71.9,88.8,270),(71.9,93.5,270),(67.5,98.2,10),(74,98,90)): k.spot('travail',*pol(r,a),0,a=d,lieu='cuisine')
    gaine(k,arcpts(0,0,73.4,82,98),h+.1,.8,.6);gaine(k,[pol(66.5,84),pol(73,84)],h+.1,.8,.6,PETL)
    for a in(82,97.5): k.applique(*pol(76.02,a+1.2),4.1,a,150,SOD,1,'gros',1.5)
    k.prop('petit','caisse',*pol(77.2,95),0,8);k.prop('petit','caisse',*pol(77.4,96),0,30);k.prop('petit','baril',*pol(77,97),0);k.prop('petit','caisse',*pol(77.25,95.4),.8,20,.8)
    k.ent('passage',*pol(66,90),h-1,0,id='')if 0 else None
    # ================= INFIRMERIE
    F=sect_a(*INF,3);vi=Voie.poly(F.buffer(-.25));Ui=lambda r,a:vi.proche(*pol(r,a));h=5.2;r0,r1,a0,a1=INF
    o=[O(Ui(36,121),2.6,0,3.1,'cintre',OCR),O(Ui(50,131.5),1.9,0,2.8,'porte',OCR),O(Ui(46,110),1.9,0,2.8,'porte',OCR)]
    for q,i in zip(o,('infirmerie','infirmerie_ouest','infirmerie_est')): k.porte(i,vi,q,0)
    for r,a in((36,115.5),(36,126.5),(58,127),(58,122.5),(58,118),(41,131.5),(55,110),(40.5,110)): o.append(O(Ui(r,a),1.5,1.2,3.1,'plein',PETL,barre=0 if a==127 else 1,verre=0))
    k.mur_v(vi,0,h-.3,.5,o,ext(h-.3,'#c3cbbd',PET,MNT if 0 else OCR),inte(h-.3,'#8fb3ab','#d5dacd',PETL,WTILE,CONC,1.6),haut=False);corniche(k,vi,h+.05,'#c3cbbd');acrotere(k,vi,h,.4,'#c3cbbd')
    sky=[pol(47,116),pol(47,122),pol(41,121)];sk=unary_union([disque(*p,1.25,n=16) for p in sky])
    k.dalle(F.buffer(-.1).difference(T0),-.02,0,'#9fb3aa',TILE,le='int',dessous=False,chant=False,dec=[(secteur(36,42.3,110,131.5),'#8a9d95',CHECK),(secteur(49.6,49.9,112,131),PETL,CONC)])
    k.dalle(F.buffer(-.05).difference(sk),h-.3,h,'#6d7a74',CONC,'#d5dacd',CONC,PIE,'ext','int')
    tr=[(math.hypot(*p)-1.05,math.hypot(*p)+1.05,math.degrees(math.atan2(p[1],p[0]))-math.degrees(1.05/math.hypot(*p)),math.degrees(math.atan2(p[1],p[0]))+math.degrees(1.05/math.hypot(*p))) for p in sky]
    k.col_sect(r0+.3,r1-.1,a0+1.5,a1-1.5,h-.3,h,tr);[k.col_sect(r0+2.5,r1-2.5,a,b,h-.3,h) for a,b in((a0+.1,a0+1.5),(a1-1.5,a1-.1))]
    for i,p in enumerate(sky):
        k.tour('ext',[(1.45,0),(1.45,.4),(1.22,.44)],*p,h,PIE,CONC,16);k.tour('int',[(1.22,.44),(1.22,-.3)],*p,h,CRMD,CONC,16);k.col_mur(Voie.arc(*p,1.33,0,360),h-.3,h+.42,.22)
        for a in range(0,180,60): k.tige('ext',[(*pol(1.25*math.cos(t),a,*p),h+.42+.6*math.sin(t)) for t in np.linspace(0,math.pi,7)],.04,PETD,4)
        if i!=1: k.tour('verre',[(1.25,.42),(.9,.85),(0,1.02)],*p,h,'#7fb0aa',METAL,16);k.cyl(*p,1.2,h+.4,h+.9,1)
    ci=[(1.6,'#8fb3ab',WTILE),(1.68,PETL,METAL),(h-.3,'#d5dacd',CONC)]
    w=Voie.arc(0,0,42.4,a0+.5,a1-.5);oo=[O(w.L*.5,2.4,0,3.,'porte',PETL),O(w.L*.16,1.7,0,2.8,'porte',PETL),O(w.L*.86,1.7,0,2.8,'porte',PETL)];k.mur_v(w,0,h-.3,.18,oo,ci,ci,'int','int',haut=False)
    w=Voie([pol(42.4,125.6),pol(57.6,125.6)]);k.mur_v(w,0,h-.3,.18,[O(w.L*.8,1.7,0,2.8,'porte',PETL),O(w.L*.35,2.6,1.1,2.6,'coins',PETD,verre=1)],ci,ci,'int','int',haut=False)
    t=T_INF;k.garde(Voie(arcpts(0,0,t[0]-.1,t[2],t[3])),0,0,1.05);k.garde(Voie([pol(t[0]-.1,t[2]-.05),pol(t[1]+.1,t[2]-.05)]),0,0,1.05)
    for i,(r,a) in enumerate(((44.4,112.4),(47.4,112.3),(44.6,118.6),(47.6,118.4),(51.5,118.4),(52,122.6))): k.prop('petit','lit_medical',*pol(r,a),0,a+(0 if i<2 else 90) if 0 else a+90);k.prop('petit','perfusion',*pol(r+.75,a-(1.1 if i%2 else -1.1)),0) if i%2 else None;k.spot('infirmerie',*pol(r-1.0,a),0,vers=pol(r,a))
    for r in(45.9,): k.tige('petit',[(*pol(r,111.2),2.3),(*pol(r,115),2.3)],.02,STL,4)
    for r,a,n,ro in((37.1,123.5,'bureau',123.5+90),(37.0,118.7,'classeur',118.7+90),(41.7,112.7,'banc',112.7-90),(41.7,128.6,'banc',128.6-90),(56.3,129.2,'armoire_med',129.2-90),(43.2,128.6,'armoire_med',128.6+90),(49.5,130.2,'bureau',130.2),(52.9,130.6,'classeur',130.6),(46.6,127.8,'lit_medical',127.8+90),(43.1,122.2,'armoire_med',122.2+90),(43.1,115.6,'armoire_med',115.6+90),(57.2,125.0,'lavabo',125-90)): k.prop('petit',n,*pol(r,a),0,ro)
    k.spot('infirmerie',*pol(49.5,128.4),0,a=130,id='emeri');k.prop('petit','horloge',*pol(42.52,123.8),.9,123.8+90)
    for r,a in((39.2,114),(39.2,121),(39.2,128),(46,113.6),(50.5,114),(46,121),(51,121.5),(46.5,128.5),(54,128.5)): k.neon(*pol(r,a),h-.3,a+90,62)
    c=pol(36-.0,124.2);
    p=L();p.box(1.3,.05,.42,0,-.03,-.21,RED,b=0);p.box(.42,.05,1.3,0,-.03,-.65,RED,b=0);k.put('gros',p,*pol(35.98,117.9),3.9,117.9+270+0) if 0 else k.put('gros',p,*pol(35.97,118.2),4.0,118.2-90+0+0)
    k.enseigne(vi,1,.5,'INFIRMERIE',Ui(36,121),3.75,.6,PETD,'ext')
    k.applique(*pol(35.98,124.4),3.7,124.4+180,150,SOD,1,'gros',1.5);k.applique(*pol(58.02,125),4,125,140,SOD,1,'gros',1.5)
    gaine(k,arcpts(0,0,52.5,112.5,128),h+.1,.9,.65);gaine(k,[pol(44,126),pol(52,126)],h+.1,.8,.6,PETL)
    for r,a in((40,114),(54.8,128.8),(55.5,115)): edicule(k,*pol(r,a),h)
    reservoir(k,*pol(43.6,129),h,1.2,1.8,PETL)
    # planche d'élan infirmerie -> réfectoire
    A_,B_=pol(46,111.3),pol(R+.2,195,X,Y);pont_leger(k,A_,h+.0,B_,HR);pont_leger(k,pol(73.2,83.2),5.,pol(R-.1,48,X,Y),HR)
    # ================= entités
    [k.zone('refectoire','Le réfectoire',X-w,Y-h_,X+w,Y+h_,-.5,HR+1.8,1,'a_kitchen') for w,h_ in((13.4,5.6),(9.6,9.6),(5.6,13.4))];k.zone_sect('cuisines','Les cuisines',64.5,75.7,79.3,100.7,-.5,4.7,1,'a_kitchen',5);k.zone_sect('infirmerie','L\'infirmerie',36.3,57.7,110.3,131.2,-.5,4.9,1,'a_lab',5)
    k.spot('garde',*pol(11.6,262,X,Y),0,a=90);k.spot('garde',*pol(39.2,115.4),0,a=300)
    k.ent('patrouille',X+7.2,Y,0,id='ronde_refectoire',pts=[[round(pol(7.2,a,X,Y)[0],2),0,round(-pol(7.2,a,X,Y)[1],2)] for a in range(0,360,30)],boucle=1)
    for x,y,z,d,i in((*pol(13.2,20,X,Y),6.2,200,0),(*pol(13.2,200,X,Y),6.2,20,1),(*pol(75.3,91),4.1,271,2),(*pol(42.7,117.5),4.2,118,3)): k.ent('camera',x,y,z,k.cap(*pol(1,d)),id='cam_nord%d'%i)
    k.ent('eclat',X,Y,HR+6,id='ec_lanterne');k.ent('eclat',*pol(66.5,80.8),h+1,id='ec_cuisine')
    k.ent('eclat',*pol(66.2,98),6.2,id='ec_buee');k.ent('course',*pol(47,113),5.2,id='course_nord',nom='La vapeur',pts=[[round(p[0],2),p[2],round(-p[1],2)] for p in((*pol(55.5,125),5.2),(*pol(46,113),5.2),(*pol(12.6,195,X,Y),8.6),(*pol(11.9,125,X,Y),8.6),(*pol(66.8,93),5.),(*pol(72.3,83),5.27),(*pol(9.9,50,X,Y),8.6),(*pol(12.5,275,X,Y),8.6),(*pol(22,90),15.),(*pol(9.5,60),20))])
    return k
def pont_leger(k,A,za,B,zb,w=1.5,lot='ext'):
    """passerelle de planches entre deux toits (rampe), garde-corps d'un seul côté"""
    if zb<za: A,za,B,zb=B,zb,A,za
    v=Voie([A,B]);n=max(3,int(v.L/.6))
    for i in range(n):
        u0,u1=v.L*(i+.04)/n,v.L*(i+.96)/n;z=lambda u:za+(zb-za)*u/v.L;q=[(*v.P(u0,-w/2),z(u0)),(*v.P(u0,w/2),z(u0)),(*v.P(u1,w/2),z(u1)),(*v.P(u1,-w/2),z(u1))];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);nn/=np.linalg.norm(nn)
        if nn[2]<0: q=q[::-1];nn=-nn
        k.tri(lot,[q[m] for m in(0,1,2,0,2,3)],nn,hexv(WOD)*(.8+.25*((i*7)%5)/4),WOOD);b=[(x,y,z_-.07) for x,y,z_ in q[::-1]];k.tri(lot,[b[m] for m in(0,1,2,0,2,3)],-nn,hexv(WOD)*.6,WOOD)
    for o in(-w/2,w/2): k.tige(lot,[(*v.P(0,o),za-.1),(*v.P(v.L,o),zb-.1)],.09,OCR,5,bouts=True)
    k.garde(v,w/2,lambda u:za+(zb-za)*u/v.L,1.0,lot='petit',pas=2.2);k.rampe(*A,*B,w,za,zb)
if __name__=='__main__': construire()
