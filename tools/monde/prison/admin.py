"""Administration sur porche, rotonde du directeur Carrel, archives, salle des écrans ; bibliothèque de Basile."""
from commun import *
from sudest import fissure
H1=5.;HT=9.6
def construire():
    k=K('prison_admin');T0=trous_poly();r0,r1,a0,a1=ADM;cx,cy,cr=CAR;S=sect_a(*ADM,3.);gx=3.7
    W=arrondi(S.intersection(rect(-99,-99,-gx,0)),1.2);E=arrondi(S.intersection(rect(gx,-99,99,0)),1.2);HAUT=S.union(disque(cx,cy,cr,n=48)).buffer(-.6).buffer(1.2).buffer(-.6)
    ie=lambda z:inte(z,'#6b3f28','#cfc3a4',YEL,WOOD,CONC,1.25);ia=lambda z:inte(z,'#2f5c5b','#b5b19a',OCR)
    ci=lambda z,b,c:[(1.25,b,PEEL),(1.33,OCR,METAL),(z,c,CONC)]
    # ================= REZ-DE-CHAUSSÉE
    for n,(F,nm) in enumerate(((W,'ouest'),(E,'est'))):
        v=Voie.poly(F.buffer(-.25));s=-1 if n==0 else 1;U=lambda x,y:v.proche(x,y);am=259.5 if n==0 else 280.5
        o=[O(U(s*gx,-50),2.,0,3.,'porte',OCR),O(U(*pol(r0,am+ (1.5 if n==0 else -1.))),2.4,0,3.,'cintre',OCR),O(U(*pol(50,250 if n==0 else 290)),1.8,0,2.8,'porte',OCR)]
        for q,i in zip(o,('porche','place','pignon')): k.porte('admin_%s_%s'%(nm,i),v,q,0,'badge' if i!='place' else 'libre')
        if n==0: fx=O(U(*pol(r1,263.9)),2.4,0,2.7,'rect',None);o.append(fx);fissure(k,v,fx,0,'fis_archives',.5)
        for r,a in (((58,253.5),(58,257),(58,260.5),(42,254.5),(42,265)) if n==0 else ((58,277),(58,280.5),(58,284),(58,287),(42,286))): o.append(O(U(*pol(r,a)),1.4,1.3,3.4,'plein',PETL,barre=1 if a not in(280.5,) else 0))
        for y in(-46,-54): o.append(O(U(s*gx,y),1.2,1.4,3.2,'plein',PETL,barre=1))
        k.mur_v(v,0,H1-.3,.5,o,ext(H1-.3,CRMD,PETD,OCR,1.4,BRICK if 0 else CONC),(ia if n==0 else ie)(H1-.3),haut=False)
        k.dalle(F.buffer(-.1).difference(T0),-.02,0,'#8d8468' if n else '#74867e',CHECK if n else TILE,le='int',dessous=False,chant=False)
    # porche : sol sous la voûte (l'enceinte s'arrête à l'emprise), colonnes, soffite
    so=S.union(disque(cx,cy,cr)).buffer(.06).difference(W.buffer(-.1)).difference(E.buffer(-.1)).difference(T0);k.dalle(so,-.05,-.012,'#8b8f80',CONC,le='ext',dessous=False,chant=False,dec=[(rect(-3.1,-70,3.1,-30),'#565d5b',CONC),(rect(-3.3,-70,3.3,-30),CRM,CONC)])
    for a in(47,133,18,162): x,y=pol(6.9,a,cx,cy);k.tour('ext',[(.62,0),(.62,.4),(.42,.6),(.38,3.9),(.55,4.4),(.7,4.7)],x,y,0,PIE,CONC,14);k.cyl(x,y,.42,0,H1-.3)
    for y in(-44.5,-50.5,-55.5): k.suspension(0,y,H1-.3,150,SOD,.7,g=1.3,nuit=1)
    for s in(-1,1): k.enseigne(Voie([(s*gx,-60),(s*gx,-40)] if s<0 else [(s*gx,-40),(s*gx,-60)]),1,0,'REGARDE DEVANT TOI',15.4 if s<0 else 4.6,3.85,.38,PETD,'ext') if 0 else None
    # ================= ÉTAGE
    UH=S.union(disque(cx,cy,cr,n=48));hE=(55.,57.35,275,284.6);hW=(42.65,44.8,253,264.2);tE,tW=secteur(*hE),secteur(*hW)
    PL_=HAUT.buffer(-.05);mid=PL_.difference(W.buffer(-.3)).difference(E.buffer(-.3))
    k.dalle(PL_.difference(tE).difference(tW),H1-.3,H1,'#7d5a3c',WOOD,le='int',dessous=False,chant=False,dec=[(disque(cx,cy,7.4).difference(disque(cx,cy,6.3)),'#5a3320',WOOD),(disque(cx,cy,3.6),OCRD,CLOTH),(disque(cx,cy,4.).difference(disque(cx,cy,3.6)),YEL,CLOTH),(secteur(44.9,47.7,250,263.6),'#7f8f86',TILE),(secteur(45.6,54.6,275,290),'#4f6664',TILE)])
    k.dalle(mid,H1-.3,H1,cb=CRMD,c=CRMD,le='ext',dessus=False,chant=False);k.dalle(unary_union([W.buffer(-.3),E.buffer(-.3)]).difference(tE).difference(tW),H1-.3,H1,CRMD,le='int',dessus=False,chant=False)
    for t in(tE,tW): k.balaye(Voie(list(orient(t).exterior.coords)[::-1],True),[(0,H1-.3),(0,H1)],OCR,METAL,'int')
    k.col_sect(r0+.1,r1-.1,a0+2.6,a1-2.6,H1-.3,H1,[hE,hW]);[k.col_sect(r0+2.6,r1-2.6,a,b,H1-.3,H1) for a,b in((a0+.1,a0+2.6),(a1-2.6,a1-.1))];k.cyl(cx,cy,cr-.05,H1-.3,H1)
    v=Voie.poly(HAUT.buffer(-.25));U=lambda x,y:v.proche(x,y);o=[]
    for a,w in((90,3.4),(52,1.9),(128,1.9),(18,1.7),(162,1.7)): o.append(O(U(*pol(cr,a,cx,cy)),w,.55 if a==90 else .8,3.6,'plein',YEL if a==90 else OCR,verre=1 if a!=18 else 0))
    for a in(252.6,255.6,258.6,261.6,265,270,275,278.4,281.4,284.4,287.4): o.append(O(U(*pol(r1,a)),1.5,.95,3.2,'plein',PETL,verre=1 if a not in(265,) else 0))
    for r,a in((42,253),(42,257),(42,284),(42,287.5),(46.4,250),(52,250),(52,290),(47,290)): o.append(O(U(*pol(r,a)),1.4,.95,3.1,'plein',PETL,verre=1 if (r,a)!=(46.4,250) else 0))
    k.mur_v(v,H1,HT-.3,.5,o,[(HT-.3-H1,PIE,CONC)],ie(HT-.3-H1),haut=False);corniche(k,v,H1+.02,PIE,OCR,.45);corniche(k,v,HT+.05,PIE,OCR,.5)
    k.dalle(PL_.difference(secteur(55.,57.35,278.2,284.6)).difference(disque(cx,cy,4.,n=30)),HT-.3,HT,'#6d7a74',CONC,'#d5cdb2',CONC,PIE,'ext','int',dec=[(disque(cx,cy,6.6).difference(disque(cx,cy,6.2)),OCR,CONC),(secteur(49.6,50.2,250,290),'#8a968c',CONC)])
    hR=(55.,57.35,278.2,284.6);sq=(37.4,42.1);k.col_sect(r0+.1,r1-.1,a0+2.6,a1-2.6,HT-.3,HT,[hR,(41.5,48.8,264.9,275.1)]);[k.col_sect(r0+2.6,r1-2.6,a,b,HT-.3,HT) for a,b in((a0+.1,a0+2.6),(a1-2.6,a1-.1))];k.col_sect(4.,cr-.05,0,360,HT-.3,HT,cx=cx,cy=cy)
    k.box(0,-49.2,4.3,.0+.6,HT-.3,HT)
    u=U(0,-37.4);acrotere(k,v,HT,.42,trous=[(u-1.6,u+1.6)])
    # coupole du directeur
    k.tour('ext',[(4.25,0),(4.25,.45),(4.,.5)],cx,cy,HT,PIE,CONC,30);k.tour('int',[(4.,.5),(4.,-.3)],cx,cy,HT,CRMD,CONC,30);k.col_mur(Voie.arc(cx,cy,4.1,0,360),HT-.3,HT+.5,.25)
    pr=[(4.05*math.cos(t),HT+.5+2.1*math.sin(t)) for t in np.linspace(0,math.pi/2,6)]
    for i in range(12): k.tige('ext',[(*pol(r,i*30,cx,cy),z) for r,z in pr],.07,YEL,4)
    for r,z in pr[1:4]: k.tige('ext',[(*pol(r,a,cx,cy),z) for a in range(0,360,15)],.045,YEL,4,ferme=True)
    k.tour('verre',pr,cx,cy,0,'#7fb0aa',METAL,24);k.tour('verre',pr[::-1],cx,cy,0,'#7fb0aa',METAL,24);k.tour('gros',[(.5,2.45),(.35,2.9),(.1,3.),(.06,5.4),(0,5.5)],cx,cy,HT,YEL,METAL,12)
    for (ra,z),(rb,zb) in zip(pr,pr[1:]): k.cyl(cx,cy,(ra+rb)/2+.15,z-.02,(z+zb)/2+.05,1)
    # escaliers
    for vz,s in(((Voie(arcpts(0,0,43.72,253,264.2)),1),1),):
        w=vz[0];k.escalier(w,-1.02,1.02,0,H1,'int','#8a968c',CONC,OCR,cs=PET);k.garde(w,1.,lambda u:H1*u/w.L,1.05,pas=2.)
    k.garde(Voie(arcpts(0,0,44.9,253,264.2)),0,H1,1.05);k.garde(Voie([pol(42.6,252.95),pol(44.9,252.95)]),0,H1,1.05)
    we=Voie(arcpts(0,0,56.17,275,284.6));k.escalier(we,-1.13,1.13,0,H1,'int','#8d8468',CONC,OCR,cs='#6b3f28');k.garde(we,-1.1,lambda u:H1*u/we.L,1.05,pas=2.);k.escalier(we,-1.13,1.13,H1,HT,'int','#8d8468',CONC,OCR,cs='#6b3f28');k.garde(we,-1.1,lambda u:H1+(HT-H1)*u/we.L,1.05,pas=2.)
    k.garde(Voie(arcpts(0,0,54.9,275,284.6)),0,H1,1.05);k.garde(Voie([pol(54.9,275),pol(57.4,275)]),0,H1,1.05) if 0 else None
    for q in(Voie(arcpts(0,0,54.85,277.8,284.8)),Voie(arcpts(0,0,57.5,277.8,284.8)),Voie([pol(54.75,277.8),pol(57.6,277.8)])): k.mur_v(q,HT,HT+2.6,.2,[],[(2.6,OCRD,PEEL)],[(2.6,OCRD,PEEL)],haut=False)
    k.dalle(secteur(54.5,57.85,277.3,285.6),HT+2.6,HT+2.8,PETD,PLATE,CRMD,CONC,OCR,'ext','int');k.col_sect(54.5,57.85,277.3,285.6,HT+2.6,HT+2.8);k.ent('porte',*pol(56.17,285),HT,k.cap(*pol(1,15)),id='admin_toit',w=2.2,h=2.5,type='libre');k.lampe(*pol(56.2,281),HT+2.2,40)
    # cloisons de l'étage
    zc=HT-.3;cc=ci(zc-H1,'#6b3f28','#cfc3a4')
    def clo(q,oo): k.mur_v(q,H1,zc,.2,oo,cc,cc,'int','int',haut=False)
    q=Voie(arcpts(cx,cy,7.25,197,343));d=O(q.proche(cx,cy-7.25),2.4,0,3.1,'cintre',YEL);clo(q,[d]);k.porte('porte_carrel',q,d,H1,'badge')
    q=Voie(arcpts(0,0,47.8,250.4,264));oo=[O(q.proche(*pol(47.8,a)),1.6,0,2.7,'porte',YEL) for a in(253,260)];clo(q,oo);[k.porte('bureau_%d'%i,q,x,H1) for i,x in enumerate(oo)]
    clo(Voie([pol(47.8,264),pol(57.5,264)]),[]);clo(Voie([pol(47.8,257),pol(57.5,257)]),[O(5.,1.6,0,2.7,'porte',YEL)])
    q=Voie([pol(45.4,275.6),pol(54.8,275.6)]);d=O(4.6,2.,0,2.8,'porte',YEL);clo(q,[d]);k.porte('porte_ecrans',q,d,H1,'badge');q=Voie(arcpts(0,0,45.4,275.6,289.6));d=O(q.L*.72,1.7,0,2.8,'porte',YEL);clo(q,[d]);k.porte('porte_ecrans_2',q,d,H1,'badge')
    # mobilier : rotonde de Carrel
    k.prop('petit','bureau_dir',cx,cy+2.2,H1,180);k.spot('objet',cx+.35,cy+2.1,H1+.83,a=270,id='dossier_carrel');k.prop('petit','fauteuil',cx,cy+4.1,H1,0,solide=False)
    for a in(-14,194): k.prop('petit','rayon',*pol(6.75,a,cx,cy),H1,a-90)
    for a in(212,328): k.prop('petit','rayon',*pol(6.7,a,cx,cy),H1,a-90)
    for s in(-1,1): k.prop('petit','fauteuil',cx+s*1.6,cy-1.6,H1,180+s*20)
    k.tour('petit',[(.35,0),(.3,.1),(.05,.2),(.05,.75)],cx-4.6,cy+3.6,H1,YEL,METAL,10);p=L();p.sph(.42,0,0,1.15,PET,n=22);p.tor(.48,.02,0,0,1.15,YEL,rot=(70,0,0),n=24);k.put('petit',p,cx-4.6,cy+3.6,H1);k.cyl(cx-4.6,cy+3.6,.42,H1,H1+1.6,2);k.prop('petit','arbre',cx+4.7,cy+3.6,H1,0,.8)
    k.suspension(cx,cy,HT+2.4,260,SOD,3.2,g=1.9);k.spot('bureau',cx,cy+3.4,H1,a=270,id='carrel');k.spot('bureau',cx+1.2,cy-.6,H1,a=90,id='visiteur_carrel');k.lampe(cx-4,cy-3.5,H1+2.6,50,SOD)
    # bureaux ouest, salle des écrans, vestibule
    for r,a,n,ro in((55,253.6,'bureau',253.6-90),(56.9,255.6,'classeur',255.6-90),(50,251.2,'casier',251+90+0),(55,260.5,'bureau',260.5-90),(56.8,262.8,'classeur',262.8-90),(49.2,262.8,'rayon',263.4+180),(52,258.2,'pile_dossiers',0),(56.6,268,'banc',178),(56.6,272,'banc',182),(53.6,264.9,'arbre',0)): k.prop('petit',n,*pol(r,a),H1,ro,1 if n!='arbre' else .8)
    for a in(278,281.2,284.4,287.2): k.prop('petit','console',*pol(53.2,a),H1,a-90)
    for i in range(12):
        a=277.6+i%6*1.85;x,y=pol(54.62,a);k.dalle(Polygon([pol(54.55,a-.75),pol(54.62,a-.75),pol(54.62,a+.75),pol(54.55,a+.75)]),0,0,'#000') if 0 else None;p=L();p.box(1.5,.1,.95,0,-.05,0,DRK,b=.02);p.box(1.38,.02,.83,0,-.11,.06,['#8fd8c8','#7fb8b0','#ffcf8a'][(i*5)%3],b=0,emit=.75);k.put('petit',p,*pol(54.6,a),H1+1.35+(i//6)*1.05,a-90)
    k.mur_v(Voie(arcpts(0,0,54.72,276.6,288.6)),H1,H1+3.6,.14,[],cc,cc,'int','int',cb=PETD)
    for a in(279.5,285.5): k.prop('petit','fauteuil',*pol(51.8,a),H1,a+90)
    for r,a in((49.5,278.8),(47.2,287.2)): k.prop('petit','casier' if a>280 else 'table_ronde',*pol(r,a),H1,a+90)
    for r,a,f,c in((46.3,253,60,NEO),(46.3,260,60,NEO),(53,253.7,65,SOD),(53,260.5,65,SOD),(54.5,270,75,SOD),(50,279.5,38,'#8fe0d0'),(50,286,38,'#8fe0d0'),(43.8,279,55,NEO),(43.8,286,55,NEO),(56.2,287.2,45,SOD)): k.neon(*pol(r,a),zc,a+90,f,c)
    k.spot('bureau',*pol(56.2,253.6),H1,a=73,id='greffier') if 0 else k.spot('bureau',*pol(53.6,253.6),H1,a=253,id='comptable');k.spot('garde',*pol(51.,281.2),H1,a=281,id='ecrans');k.spot('garde',*pol(54.2,269),H1,a=90,id='vestibule')
    # ================= archives (ouest) et greffe (est)
    for r in(48.4,51.2):
        for a in(253.8,256.3,258.8,261.3): k.prop('petit','rayon',*pol(r,a),0,a+90);k.prop('petit','rayon',*pol(r+.56,a),0,a-90)
    k.prop('petit','bureau',*pol(53.6,264.3),0,264.3-90);k.prop('petit','pile_dossiers',*pol(55.6,265.4),0,20);k.prop('petit','pile_dossiers',*pol(46.6,251.6),0,60);k.prop('petit','classeur',*pol(56.9,250.9),0,250-90) if 0 else None;k.prop('petit','caisse',*pol(53.4,251.4),0,20,.8)
    t=T_ADM;k.garde(Voie(arcpts(0,0,t[0]-.1,t[2],t[3])),0,0,1.05);k.garde(Voie([pol(t[0]-.1,t[2]-.05),pol(t[1]+.1,t[2]-.05)]),0,0,1.05)
    for r,a,f in((46.4,254,70),(46.4,261,70),(50,257.5,60),(53.8,254,70),(53.8,261,70)): k.neon(*pol(r,a),H1-.3,a+90,f,SOD if r>50 else NEO)
    k.spot('bureau',*pol(52.3,264.2),0,a=264,id='archiviste');k.enseigne(Voie.poly(W.buffer(-.25)),1,.5,'ARCHIVES',Voie.poly(W.buffer(-.25)).proche(*pol(42,261)),3.55,.42,PETD,'ext');vE=Voie.poly(E.buffer(-.25));k.enseigne(vE,1,.5,'GREFFE',vE.proche(*pol(42,279.5)),3.55,.42,PETD,'ext')
    w=Voie(arcpts(0,0,47.6,277.2,283));k.balaye(w,[(.3,0),(.35,1.05),(-.35,1.05),(-.3,0)],'#6b3f28',WOOD,'petit',lisse=2);k.balaye(w,[(.42,1.05),(.42,1.12),(-.42,1.12),(-.42,1.05)],YEL,WOOD,'petit',lisse=2);k.col_mur(w,0,1.1,.75,(),2)
    for r,a,n,ro in((49.6,278.8,'bureau',98),(44,289,'banc',290-90) if 0 else (43.2,284.6,'banc',284.6+90),(53.6,287.6,'casier',287.6-0),(51.9,288.2,'casier',288+180-90) if 0 else (56.8,288,'casier',288-90),(56.9,287.2,'casier',287-90),(56.9,286.4,'casier',286-90),(50.5,284.8,'table_ronde',0),(45.6,288.5,'distributeur',290+180-90) ): k.prop('petit',n,*pol(r,a),0,ro)
    for r,a in((45,278),(45,285),(50.5,281),(52.5,286.5)): k.neon(*pol(r,a),H1-.3,a+90,65,SOD if a<280 else NEO)
    k.spot('bureau',*pol(48.9,280.2),0,a=100,id='greffe');k.spot('garde',*pol(45.4,281.2),0,a=280,id='greffe_garde')
    # toit : antennes, parabole, gaines, réservoir, enseigne lumineuse
    gaine(k,arcpts(0,0,53.6,252.5,276),HT+.12,.9,.7);gaine(k,[pol(46,284),pol(53,284)],HT+.12,.8,.6,PETL);antenne(k,*pol(55.8,253),HT,8);antenne(k,*pol(45,287),HT,5);reservoir(k,*pol(47,255.5),HT,1.5,2.2,PET);edicule(k,*pol(47,261),HT);edicule(k,*pol(51,280),HT)
    x,y=pol(47,280.5);k.tige('gros',[(x,y,HT),(x,y,HT+1.6)],.1,STL,6);p=P();p.lathe([(0,0),(.7,.12),(1.25,.45),(1.5,.8),(1.42,.8),(.65,.2),(0,.08)],0,0,0,CRM,n=20,rot=(-55,0,30));k.put('gros',p,x,y,HT+1.7);k.cyl(x,y,.9,HT,HT+2.6)
    for a in(253,262): k.applique(*pol(41.98,a),4.1,a+180,120,SOD,1,'gros',1.4)
    for a in(279,288): k.applique(*pol(41.98,a),4.1,a+180,120,SOD,1,'gros',1.4)
    for a in(254,286): k.applique(*pol(58.02,a),4.2,a,170,SOD,1,'gros',1.7)
    # ================= BIBLIOTHÈQUE
    bx,by,br=BIB;v=Voie.arc(bx,by,br-.25,0,360,s=.02);U=lambda a:v.proche(*pol(br-.25,a,bx,by));o=[O(U(60),2.2,0,3.,'cintre',OCR),O(U(240),2.,0,2.9,'porte',OCR)];k.porte('biblio',v,o[0],0);k.porte('biblio_jardin',v,o[1],0)
    for a in(15,105,150,195,285,330): o.append(O(U(a),1.5,1.9 if a!=330 else 1.,4.,'plein',PETL,verre=0 if a==330 else 1))
    k.mur_v(v,0,4.8,.5,o,ext(4.8,OCRD,PETD,CRM,1.3,BRICK),inte(4.8,'#6b3f28','#cfc3a4',YEL,WOOD,CONC,1.),haut=False);corniche(k,v,5.05,PIE,OCR,.45);pilastres(k,v,[U(a) for a in range(-7,350,45)],0,4.7,.24,PIE,.2)
    k.dalle(disque(bx,by,br-.3),-.02,0,'#7d5a3c',WOOD,le='int',dessous=False,chant=False,dec=[(disque(bx,by,1.2),YEL,CLOTH),(disque(bx,by,2.7),OCRD,CLOTH),(disque(bx,by,3.),CRM,CLOTH)])
    dp=[(br+.05,5.),(br-.6,5.25),(6.3,6.3),(4.4,7.15),(2.2,7.6)];k.tour('ext',dp,bx,by,0,PET,PLATE,36);k.tour('int',[(2.2,7.3),(4.3,6.9),(6.2,6.05),(7.4,4.8)],bx,by,0,CRMD,WOOD,30);k.tour('ext',[(2.35,7.55),(2.35,8.),(2.1,8.05)],bx,by,0,OCR,METAL,24);k.tour('int',[(2.1,8.05),(2.1,7.3)],bx,by,0,CRMD,CONC,24)
    for r,z0,z1 in((8.,4.7,5.1),(7.2,5.1,5.55),(6.6,5.55,6.),(6.1,6.,6.4),(5.3,6.4,6.8),(4.3,6.8,7.2),(3.3,7.2,7.5)): k.col_sect(2.2,r,0,360,z0,z1,cx=bx,cy=by)
    k.col_sect(2.05,2.4,0,360,7.3,8.05,cx=bx,cy=by);k.cyl(bx,by,2.1,8.,8.5,1);k.tour('verre',[(2.1,8.),(1.5,8.5),(0,8.8)],bx,by,0,'#7fb0aa',METAL,20)
    for a in range(0,180,45): k.tige('ext',[(*pol(2.1*math.cos(t),a,bx,by),8.+.8*math.sin(t)) for t in np.linspace(0,math.pi,7)],.045,YEL,4)
    for i in range(12): a=i*30+15;k.tige('int',[(*pol(7.35,a,bx,by),4.6),(*pol(6.15,a,bx,by),5.95),(*pol(4.3,a,bx,by),6.8),(*pol(2.15,a,bx,by),7.25)],.1,'#6b3f28',5,WOOD)
    for a in(82,127,172,217,263,307,350): k.prop('petit','rayon',*pol(7.1,a,bx,by),0,a-90)
    for a,n,r in((20,'fauteuil',3.6),(150,'fauteuil',3.4),(285,'table_ronde',4.3),(195,'bureau',4.3),(110,'pile_dossiers',4.6),(335,'pile_dossiers',5.4),(240,'arbre',5.0) if 0 else (320,'arbre',6.3)): k.prop('petit',n,*pol(r,a,bx,by),0,a-90,1 if n!='arbre' else .75)
    k.suspension(bx,by,8.,230,SOD,3.8,g=1.7);k.lampe(*pol(5,195,bx,by),2.6,50,SOD);k.lampe(*pol(5,20,bx,by),2.6,45,SOD);k.enseigne(v,1,.5,'BIBLIOTHÈQUE',U(60),3.65,.45,CRM,'ext')
    k.spot('basile',*pol(5.3,195,bx,by),0,vers=(bx,by),id='basile');k.spot('basile',*pol(2.2,195,bx,by),0,vers=pol(5,195,bx,by),id='lecteur');k.applique(*pol(br+.02,85,bx,by),3.5,85,120,SOD,1,'gros',1.3)
    # ================= entités
    k.zone('carrel','Bureau du directeur Carrel',cx-7.6,cy-7.4,cx+7.6,cy+7.6,H1-.3,HT-.1,1,'a_archives');k.zone('biblio','La bibliothèque de Basile',bx-6.8,by-6.8,bx+6.8,by+6.8,-.5,6.5,1,'a_archives');k.zone_sect('archives','Les archives',42.3,57.7,250.4,265.4,-.5,H1-.3,1,'a_archives',5);k.zone_sect('greffe','Le greffe',42.3,57.7,274.6,289.6,-.5,H1-.3,1,'a_archives',5);k.zone_sect('admin_etage','Administration',42.3,57.7,250.4,289.6,H1-.3,HT-.2,1,'a_archives',5)
    k.ent('patrouille',*pol(46.3,252),H1,id='ronde_admin',pts=[[round(x,2),z,round(-y,2)] for (x,y),z in((pol(46.3,252),H1),(pol(46.3,256),H1),(pol(46.3,261),H1),(pol(55,266),H1),(pol(54.6,270),H1),(pol(55,274),H1))],boucle=0)
    for x,y,z,d,i in((*pol(57,267),HT-.8,90,0),(*pol(45.8,288.9),HT-.8,250,1),(*pol(57.1,264.8),4.,120,2),(3.4,-56.5,4.2,140,3)): k.ent('camera',x,y,z,k.cap(*pol(1,d)),id='cam_admin%d'%i)
    k.ent('eclat',cx,cy,HT+6,id='ec_coupole');k.ent('eclat',bx,by,9.3,id='ec_biblio');k.ent('carnet',*pol(56.4,252.2),H1+.1,id='carnet_admin') if 0 else None
    P3=lambda r,a,z:[round(pol(r,a)[0],2),z,round(-pol(r,a)[1],2)]
    k.ent('course',*pol(55,288),HT,id='course_sud',nom='La voix du directeur',pts=[P3(55,287.5,HT),P3(52.5,282,HT),P3(50,276,HT),P3(51.5,270,HT),P3(51.5,263,HT),P3(51.5,257,HT),P3(47,252,HT),P3(47,237,8.5),P3(47.5,216,12.),P3(55,200,12.)]);k.ent('course',*pol(56,205),12.,id='course_bloc',nom='Au-dessus des dormeurs',pts=[P3(55.2,205.3,12.),P3(54,190,12.),P3(54,172,12.),P3(52.5,155,12.),P3(43.3,144.4,12.),P3(40.6,150,12.),P3(40.6,165,12.),P3(38,180,12.),P3(24,180,15.8),P3(9.5,180,20.)])
    for t,L_ in(('caisse',((60,262),(60.4,276),(56,288.6))),('baril',((59.8,284),))):
        for r,a in L_: k.ent(t,*pol(r,a),0)
    return k
