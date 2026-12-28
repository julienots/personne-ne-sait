"""Sous-sol : galerie en anneau, rayons, labo d'Émeri, mitard, chaufferie, Fosse, réserves, raccord du lac."""
from commun import *
def libre():
    A=secteur;c=lambda a,r0,r1,w: affinity.rotate(rect(r0,-w/2,r1,w/2),a,origin=(0,0))
    z={}
    z['anneau']=secteur(29,33,0,360);z['tour']=disque(0,0,6.95);z['r45']=c(45,5,30,3.);z['r225']=c(238,5,30,3.)
    z['lac']=rect(-60,18,-24,22);z['pied1']=disque(*C1,9.35);z['pied2']=disque(*C2,9.35);z['lien2']=c(211,32,40,3.)
    z['labo']=disque(*pol(47,121),8.6);z['labo2']=secteur(36.6,57.1,113,124.6);z['l_lab']=c(121,32,40,3.2)
    z['obs']=disque(*pol(47,104.5),4.6);z['l_obs']=c(104.5,0,0,0) if 0 else Polygon([pol(46,107),pol(48.4,107),pol(48.4,114),pol(46,114)])
    z['l_cui']=c(90,32,66,3.);z['res']=sect_a(64.5,75.3,80.5,97,1.2)
    z['chauf']=sect_a(37,50.5,-17,20,2.);z['l_ch1']=c(-10,32,38,3.);z['l_ch2']=c(12,32,38,3.);z['e_ch']=secteur(43.8,46.2,19,36.6)
    z['fosse']=disque(*FOS,);z['l_fos']=c(314,32,42,3.2);z['e_ate']=secteur(54.5,59.2,300,316)
    z['mit']=secteur(42.2,45.4,219,252);z['l_mit']=c(238,32,43,3.);z['p2m']=Polygon([pol(42.2,212),pol(45.4,212),pol(45.4,222),pol(42.2,222)])
    z['e_adm']=secteur(54.8,57.1,250,263.5);z['l_adm']=secteur(44,57.1,249.4,252.6)
    # cellules rondes du mitard
    cel=[];
    for i,a in enumerate((224.5,229.8,235.1,240.4,245.7)): cel.append((a,disque(*pol(48.2,a),1.95)));z['m%d'%i]=cel[-1][1];z['md%d'%i]=c(a,45,47.2,1.75)
    l1=pol(47,121);d=math.hypot(l1[0]-C1[0],l1[1]-C1[1]);z['fis']=affinity.translate(affinity.rotate(rect(8,-1.2,d-7.5,1.2),math.degrees(math.atan2(l1[1]-C1[1],l1[0]-C1[0])),origin=(0,0)),*C1)
    # égout est : deuxième sortie vers le puits de la cour
    z['egout']=secteur(74,77,-24,3);z['l_eg']=c(-6,50,75.5,2.6);z['puits']=disque(*pol(75.5,3.5),2.4)
    return z,cel
def construire():
    k=K('prison_sous_sol');Z,cel=libre();U=unary_union(list(Z.values())).buffer(.2,join_style=1).buffer(-.4,join_style=1).buffer(.2,join_style=1).simplify(.02)
    if U.geom_type!='Polygon': print('SOUS-SOL EN MORCEAUX',[round(g.area) for g in U.geoms]);U=max(U.geoms,key=lambda g:g.area)
    T=trous_poly();pit=disque(*FOS[:2],6.2,n=36)
    # sols par secteur
    B=lambda n,d=.0:Z[n].buffer(d)
    dec=[(B('labo'),'#8fa39c',TILE),(B('obs'),'#8fa39c',TILE),(B('tour'),'#6f827c',CHECK),(secteur(30.9,31.1,0,360),OCR,METAL),(unary_union([B('chauf')]),'#6a5a4c',PLATE),(B('res'),'#8d9b90',TILE),(unary_union([d for _,d in cel]),'#58645f',CONC),(B('mit'),'#5d6e6a',CONC),(secteur(75.2,75.8,-24,3),'#24363a',TILE)]
    k.dalle(U.difference(pit),SS-.4,SS,'#5f7672',CONC,le='int',dec=dec,chant=False,dessous=False)
    k.MORC=dict(int=6,petit=6);k.gain=3.2;R_=disque(0,0,96,n=48);k.plaque(R_.difference(U.buffer(-.06)),PL+.06);k.plaque(R_,SS-2.4);w_=Voie(list(R_.exterior.coords)[:-1],True);k.occ.append(np.array([q for a,b in zip(w_.p[:-1],w_.p[1:]) for q in((*a,-10.),(*b,-10.),(*b,PL+.1),(*a,-10.),(*b,PL+.1),(*a,PL+.1))],'f4'))
    k.dalle(U.difference(T).difference(Z['puits'].buffer(-1.2)),PL,PL+.2,'#51625e',CONC,le='int',dessus=False,chant=False)
    for g in [U.exterior,*U.interiors]:
        v=Voie(list(g.coords),True);rg=Polygon(g)
        mid=v.P(v.L*.31,-.3);ins=U.contains(Point(*mid))     # l'intérieur (libre) est à gauche si contour antihoraire
        s=v if ins else Voie(list(g.coords)[::-1],True)
        o=[];
        if g is U.exterior: o=[O(s.proche(-60,20),4.-.02,0,PL-SS-.02,'rect',None)]
        k.mur_v(s,SS,PL,.4,[],None,inte(PL-SS,'#2b4f50','#7d918a',OCR,PEEL,BRICK),haut=False,col=False) if not o else mur_raccord(k,s,o)
        col=s
        for j in range(len(s.t)):
            m=s.P((s.u[j]+s.u[j+1])/2,.2-.0)
            if abs(m[0]+60)<.35 and 17.5<m[1]<22.5: continue
            k.box(*s.P((s.u[j]+s.u[j+1])/2,0),(s.u[j+1]-s.u[j])/2+.05,.2,SS-1.6,PL+.05,math.degrees(math.atan2(s.t[j][1],s.t[j][0])))
    # collisions du sol : grand disque plein moins la Fosse (cylindre local)
    fr,fa=49,314;k.col_sect(0,58,0,360,SS-1.,SS,[(fr-6.6,fr+6.6,fa-8,fa+8)]);[k.col_sect(57.9,b,c,d,SS-1.,SS) for b,c,d in((77,78,100),(78.5,-27,7),(60,248,266))];k.box(-57,20,3,2.3,SS-1.,SS);k.col_sect(6.15,12,0,360,SS-3,SS,cx=FOS[0],cy=FOS[1]);k.cyl(*FOS[:2],6.4,SS-3,SS-1.5)
    # la Fosse : arène en creux, gradin circulaire, corde ocre
    x,y=FOS[:2];k.dalle(disque(x,y,6.2,n=36),SS-1.6,SS-1.5,'#a8875c',CONC,le='int',dec=[(disque(x,y,.9),OCR,CONC),(disque(x,y,3.3,n=36).difference(disque(x,y,3.15,n=36)),CRMD,CONC)],dessous=False,chant=False)
    vf=Voie.arc(x,y,6.2,0,360);tr=[(vf.proche(*pol(6.2,a,x,y))-1.,vf.proche(*pol(6.2,a,x,y))+1.) for a in(134,314)]
    k.balaye(Voie(arcpts(x,y,6.2,360,0,n=36),True),[(0,SS-1.5),(0,SS)],OCRD,PLATE,'int');k.garde(vf,.25,SS,1.0,[t for t in tr],lot='petit',c=RST,main=OCR,pas=2.2)
    for a in(134,314):
        d=pol(1,a);w=Voie([(x+d[0]*3.4,y+d[1]*3.4),(x+d[0]*6.25,y+d[1]*6.25)]);k.escalier(w,-.95,.95,SS-1.5,SS,'int','#6b4a33',WOOD,OCR,plein=SS-1.5)
    for i in range(10):
        a=i*36+20
        if min(abs((a-q+180)%360-180) for q in(134,314))<16: continue
        k.prop('petit','banc',*pol(8.0,a,x,y),SS,a+90)
    k.prop('petit','enceinte',*pol(8.6,60,x,y),SS,60-90);k.prop('petit','enceinte',*pol(8.6,190,x,y),SS,190-90)
    for i in range(6): k.put('petit',k.modele('cloche'),*pol(3.6,i*60,x,y),PL-.75);k.tige('petit',[(*pol(3.6,i*60,x,y),PL-.5),(*pol(3.6,i*60,x,y),PL)],.012,DRK,3)
    for i in(0,2,4): k.lampe(*pol(3.6,i*60,x,y),PL-.9,170,SOD)
    k.tige('petit',[(*pol(5.9,a,x,y),PL-.35) for a in range(0,360,20)],.04,OCR,5,ferme=True)
    k.texte('petit','LA FOSSE',*pol(9.26,226,x,y),SS+2.6,.55,226+180,SOD,.8)
    for i,a in enumerate((20,80,200,250,350)): k.prop('petit',['caisse','baril','caisse','sac','baril_bleu'][i],*pol(8.7,a,x,y),SS,a)
    # escaliers vers la surface
    def esc(t,sens,lot='int',c='#8a968f',cx=0,cy=0):
        r0,r1,a0,a1=t;rm=(r0+r1)/2;v=Voie(arcpts(cx,cy,rm,*( (a0,a1) if sens>0 else (a1,a0)),n=max(6,int((a1-a0)*rm/57/1.3))));h=(r1-r0)/2-.01;k.escalier(v,-h,h,SS,0,lot,c,CONC,OCR,plein=SS);return v
    esc(T_TOUR,1);esc(T_INF,1);esc(T_CUI,-1);esc(T_ATE,-1);esc(T_ADM,1);esc(T_CHA,1);esc(trou_c(1),1 if phi(1,162)<phi(1,85) else -1,cx=C1[0],cy=C1[1]);esc(trou_c(2),1 if phi(2,162)<phi(2,85) else -1,cx=C2[0],cy=C2[1])
    # parois des trémies : du plancher au plafond du sous-sol, tournées vers le vide
    for g in T.geoms:
        c_=list(g.exterior.coords)
        if g.exterior.is_ccw: c_=c_[::-1]
        k.balaye(Voie(c_,True),[(0,PL),(0,-1.1)],'#6f827c',PEEL,'int');k.balaye(Voie(c_,True),[(0,-1.1),(0,-.98)],OCR,METAL,'int');k.balaye(Voie(c_,True),[(0,-.98),(0,.002)],PIE,CONC,'int')
    # puits de l'égout : échelle dans un cheminée, dalle ouverte dans la cour (grille)
    px,py=pol(75.5,3.5)
    for i in range(24): k.tige('petit',[(px-.3,py-1.1,SS+.3+i*.3),(px+.3,py-1.1,SS+.3+i*.3)],.022,OCR,4)
    for s in(-.3,.3): k.tige('petit',[(px+s,py-1.1,SS),(px+s,py-1.1,.0)],.03,PETD,4)
    k.balaye(Voie(arcpts(px,py,1.2,360,0,n=18),True),[(0,PL),(0,0)],'#4c5c58',BRICK,'int')
    # nervures et tuyaux de la galerie en anneau
    for i in range(24):
        a=i*15+5;nerv(k,a)
    for rr_,z,c,r in((29.35,PL-.28,RST,.13),(29.7,PL-.2,PETL,.08),(32.6,PL-.3,STL,.16),(32.65,PL-.75,OCR,.06)):
        k.tige('petit',[(*pol(rr_,a),z) for a in range(0,360,8)],r,c,5,ferme=True)
        for a in range(4,360,24): k.tige('petit',[(*pol(rr_,a),z-r*1.25),(*pol(rr_,a),PL)],.018,DRK,3)
    for i in range(12): a=i*30+12;k.neon(*pol(31,a),PL,a+90,70 if i%3 else 45,NEO if i%3 else SOD)
    for a,t in((45,'TOUR'),(121,'LABO'),(141,'LAC'),(90,'RÉSERVES'),(12,'CHAUFFERIE'),(314,'ATELIERS'),(238,'MITARD'),(211,'BLOC')): x_,y_=pol(33-.24,a+5.2);panneau(k,x_,y_,SS+2.35,a+185,1.9,.42,PETD,t=t,th=.2)
    for a in range(0,360,45): k.texte('petit',str(a//45+1),*pol(29.0,a+3),SS+2.1,.8,a+3,CRMD) if 0 else None
    # couloirs : lumière
    for x_,y_,a,f,c in((*pol(18,45),45,60,NEO),(*pol(18,238),238,55,SOD),(-52,20,0,60,'#a8e8e0'),(-31.5,20,0,60,SOD),(*pol(50,90),90,60,SOD),(*pol(40,90),90,55,NEO),(*pol(60,90),90,55,NEO),(*pol(36,238),238,50,SOD),(*pol(57,-6),-6,55,SOD),(*pol(67,-6),-6,45,NEO),(*pol(75.5,-15),75,50,'#8fd8c8'),(*pol(50,251),251,50,SOD),(*pol(36,211),211,50,SOD),(*pol(40,20),110,1,SOD)):
        if f>1: k.neon(x_,y_,PL,a,f,c)
    # pied de tour : machinerie de l'Œil
    k.tour('petit',[(1.6,0),(1.6,.3),(1.1,.6),(.8,1.2),(.8,3.6)],0,0,SS,PETD,METAL,18);k.cyl(0,0,1.6,SS,PL)
    for z in(.9,1.7,2.5): k.tour('petit',[(.82,z-.06),(.92,z),(.82,z+.06)],0,0,SS,MNT,METAL,18,emit=1)
    for i,n in enumerate(('console','generateur','casier','console')): a=(262+i*34)%360;k.prop('petit',n,*pol(6.0 if n!='generateur' else 5.7,a),SS,a-90)
    k.lampe(0,3.2,PL-.5,60,MNT);k.suspension(*pol(3.6,300),PL,60,SOD,.5)
    # chaufferie
    for a in(-9,5): x_,y_=pol(44.8,a);k.prop('petit','chaudiere',x_,y_,SS,a+90);k.tige('petit',[(x_,y_,SS+2.6),(x_,y_,PL)],.2,STL,8);k.lampe(*pol(42.4,a-2),SS+1.,45,'#ff7a35')
    for a in(-14,15): k.prop('petit','cuve',*pol(48.4,a),SS,a-90)
    k.prop('petit','etagere',*pol(49.9,-3),SS,-3-90);k.prop('petit','fusibles',*pol(37.24,-2),SS,-2+90);k.prop('petit','bureau',*pol(38.2,2.6),SS,90+3)
    for i in range(5): a=-13+i*7;k.tige('petit',[(*pol(37.4,a),PL-.35),(*pol(50.2,a),PL-.35)],.14 if i%2 else .09,[RST,PETL,STL][i%3],6)
    for a in(-12,-2,9): k.suspension(*pol(40.6,a),PL,75,SOD,.5)
    k.neon(*pol(48.8,-2),PL,88,50)
    # labo du docteur Émeri
    lx,ly=pol(47,121)
    k.tour('petit',[(2.6,0),(2.6,.14),(2.45,.16),(0,.16)],lx,ly,SS,PETL,PLATE,28);k.cyl(lx,ly,2.6,SS,SS+.16,2)
    k.prop('petit','lit_medical',lx,ly,SS+.16,31);k.tour('petit',[(1.1,0),(1.15,.1),(.7,.35),(.3,.4),(0,.4)],lx,ly,PL-.85,STL,METAL,20);k.tour('petit',[(0,0),(1.0,.0)][::1],lx,ly,PL-.86,'#dff',METAL,20) if 0 else None
    for i in range(6): k.tour('petit',[(0,-.02),(.17,0)],*pol(.65,i*60,lx,ly),PL-.82,'#e8fffa',METAL,8,emit=1)
    k.tige('petit',[(lx,ly,PL-.5),(lx,ly,PL)],.09,STL,6);k.lampe(lx,ly,PL-1.1,150,'#d9fff4')
    for i,a in enumerate((121-62,121-38,121+0,121+38,121+62)):
        if i!=2: k.prop('petit','cuve_verre',*pol(7.2,a,lx,ly),SS,a-90);k.lampe(*pol(5.6,a,lx,ly),SS+1.6,40,MNT)
    k.prop('petit','console',*pol(7.6,121,lx,ly),SS,121-90)
    for a,n in((121+110,'armoire_med'),(121+128,'armoire_med'),(121-112,'classeur'),(121-128,'frigo')): k.prop('petit',n,*pol(7.75,a,lx,ly),SS,a-90)
    k.prop('petit','perfusion',*pol(1.7,170,lx,ly),SS+.16);ox,oy=pol(47,104.5);k.prop('petit','fauteuil',ox,oy,SS,20);k.prop('petit','bureau',*pol(3.9,104.5-60,ox,oy),SS,104.5-60-90);k.prop('petit','miroir',*pol(3.9,104.5,ox,oy),SS,104.5-90);k.prop('petit','pile_dossiers',*pol(3.7,200,ox,oy),SS);k.suspension(ox,oy,PL,60,SOD,.6)
    for i in range(6): a=104.5-20+i*8;panneau(k,*pol(4.39,a,ox,oy),SS+1.8+.35*(i%2),a+180,.34,.44,[CRM,WHT,CRMD][i%3],ep=.012)
    # mitard
    for i,(a,p) in enumerate(cel):
        x_,y_=pol(48.2,a);k.solid('petit',.75,1.7,.42,*pol(49.35,a),SS,'#5a6a66',CONC,a,.05,fl=2);k.prop('petit','poubelle',*pol(1.4,a+100,x_,y_),SS);k.lampe(x_,y_,PL-.35,16 if i!=2 else 30,'#a8d8d0');k.tour('petit',[(0,-.03),(.12,0),(.14,.05)],x_,y_,PL-.05,'#dffcf0',METAL,8,emit=1)
        x2,y2=pol(45.85,a);n=k.cap(-math.cos(math.radians(a)),-math.sin(math.radians(a)));k.ent('porte',x2,y2,SS,n,id='mitard%d'%(i+1),w=1.5,h=2.5,type='lourde');panneau(k,*pol(45.18,a+1.9),SS+2.2,a+180,.5,.5,OCR,t='M%d'%(i+1),th=.24)
        k.spot('mitard',*pol(48.0,a),SS,a=a+180,id='mitard_%d'%(i+1));k.solid('int',.3,1.7,.86,x2,y2,SS+2.72,'#4c5c58',CONC,a,.02)
        for j in range(9): dx=(j%5)*.05;k.tige('petit',[(*pol(1.92,a+60+j*1.6,x_,y_),SS+1.3),(*pol(1.92,a+60+j*1.6,x_,y_),SS+1.55)],.008,CRMD,3)
    k.prop('petit','bureau',*pol(42.75,232),SS,232+90);k.prop('petit','casier',*pol(42.6,226),SS,226+90)
    for a in(222,230.5,242): k.neon(*pol(43.8,a),PL,a+90,42,'#a8d8d0')
    # réserves de la cuisine
    for a in(82.5,86.5): k.prop('petit','etagere',*pol(65.15,a),SS,a+90)
    for a in(92.5,95): k.prop('petit','rail_viande',*pol(67.5 if a<94 else 71,a),SS,a)
    k.prop('petit','frigo',*pol(74.7,92.5),SS,2.5);k.prop('petit','frigo',*pol(74.7,93.4),SS,3.4);k.row=None
    for i,(r,a,n) in enumerate(((66,96,'sac'),(68,81.6,'caisse'),(70,81.5,'caisse'),(69,96.2,'baril_bleu'),(72,95.8,'caisse'))): k.prop('petit',n,*pol(r,a),SS,a+i*13)
    for a in(84,94): k.neon(*pol(69.5,a),PL,a,65)
    # galerie du lac : rails, wagonnet, eau qui suinte
    for s in(-.45,.45): k.tige('petit',[(-59.9,20+s,SS+.04),(-27,20+s,SS+.04)],.035,RST,4)
    for i in range(22): k.g['petit'].box(.16,1.3,.05,-59+i*1.5,20,SS,'#5a3f2a',WOOD,b=0)
    k.prop('petit','chariot',-55,20,SS+.05,90);k.prop('petit','gravats',-57.6,21.3,SS,10);k.texte('petit','LAC',-49,21.98,SS+2.1,.5,270,CRM);k.prop('petit','gravats',*pol(76.4,-22),SS,30);k.prop('petit','baril',*pol(74.6,-20),SS)
    for n,x_,y_,a in(('fusibles',*pol(32.96,30),30+180),('extincteur',*pol(32.96,75),75+180),('fusibles',*pol(32.96,170),350),('extincteur',*pol(32.96,280),100),('alarme',*pol(32.96,335),155)): k.prop('petit',n,x_,y_,SS,a+90)
    for a,n in((60,'caisse'),(63,'baril'),(155,'generateur'),(195,'caisse'),(285,'chariot'),(340,'etagere'),(100,'baril_bleu')): k.prop('petit',n,*pol(32.35 if n not in('generateur','etagere','chariot') else 32.2,a),SS,a-90)
    A_=math.atan2(ly-C1[1],lx-C1[0]);f=pol(10.6,math.degrees(A_),*C1);k.ent('fissure',*f,SS,k.cap(math.cos(A_),math.sin(A_)),id='fis_labo',w=2.4,h=2.7,ep=.3);k.solid('int',.3,2.4,.92,*f,SS+2.7,'#4c5c58',BRICK,math.degrees(A_),.02);k.neon(*pol(13.5,math.degrees(A_),*C1),PL,math.degrees(A_),30,'#8fd8c8')
    for x_,y_,q,f,c in((-47.5,-24,60,75,SOD),(-41,-24.5,60,60,SOD),(-45,22,120,60,SOD),(-42,30,130,60,NEO),(-18,36.5,60,50,SOD),(31,-48,40,45,SOD),(44.5,12,100,60,NEO),(70,-28,20,45,SOD)): k.neon(x_,y_,PL,q,f,c)
    # zones, entités
    k.zone('galeries','Les galeries',-62,-80,80,78,-9,PL,1,'a_boiler')
    x_,y_=lx,ly;k.zone('labo','Laboratoire du docteur Émeri',x_-9,y_-9,x_+9,y_+9,-9,PL,1,'a_lab');k.zone('observation','Salle d\'observation',ox-5,oy-5,ox+5,oy+5,-9,PL,1,'a_lab');k.zone('fosse','La Fosse',FOS[0]-10,FOS[1]-10,FOS[0]+10,FOS[1]+10,-10,PL,1,'a_rotunda')
    k.zone_sect('mitard','Le mitard',42.2,50.2,220,249,-9,PL,1,'a_cells',6);k.zone('chaufferie','La chaufferie',35,-15,51,18,-9,PL,1,'a_boiler');k.zone('reserves','Les réserves',-11,64,14,76,-9,PL,1,'a_kitchen');k.zone('pied_tour','La machinerie de l\'Œil',-7,-7,7,7,-9,PL,1,'a_tower')
    k.spot('fosse',FOS[0],FOS[1],SS-1.5,a=134,id='fosse_centre')
    for i,a in enumerate((60,100,170,250,290)): k.spot('fosse',*pol(7.2,a,*FOS[:2]),SS,vers=FOS[:2])
    k.spot('garde',*pol(43.8,247),SS,a=160);k.spot('garde',*pol(31,121),SS,a=301);k.spot('garde',*pol(47,113.6),SS,a=121);k.spot('infirmerie',*pol(5,150,lx,ly),SS+0,vers=(lx,ly),id='labo_1');k.spot('infirmerie',*pol(2.2,300,ox,oy),SS,vers=(ox,oy),id='labo_2');k.spot('travail',*pol(41.5,-3),SS,a=0,id='chaufferie_1');k.spot('travail',*pol(41.5,9),SS,a=0,id='chaufferie_2')
    k.ent('patrouille',*pol(31,0),SS,id='ronde_galerie',pts=[[round(pol(31,a)[0],2),SS,round(-pol(31,a)[1],2)] for a in range(0,360,20)],boucle=1)
    k.ent('patrouille',*pol(43.8,223),SS,id='ronde_mitard',pts=[[round(pol(43.8,a)[0],2),SS,round(-pol(43.8,a)[1],2)] for a in(222,228,234,240,246,249)],boucle=0)
    for i,(x_,y_,a) in enumerate(((*pol(32.6,150),300),(*pol(44.9,249),160),(*pol(8.3,190,lx,ly),10),(*pol(29.4,20),60))): k.ent('camera',x_,y_,-3.9,k.cap(*pol(1,a)),id='cam_ss%d'%i)
    k.ent('eclat',-58.8,20,SS+1,id='ec_raccord');k.ent('eclat',*pol(75.5,-22.5),SS+1,id='ec_egout');k.ent('eclat',*pol(49.9,17.6),SS+1,id='ec_chaufferie');k.ent('eclat',*pol(48.2,245.7),SS+1,id='ec_mitard')
    k.ent('carnet',*pol(1.3,235.1+40,*pol(48.2,235.1)),SS+.1,id='carnet_mitard')
    k.ent('reveil',0,0,0) if 0 else k.spot('reveil',*pol(47.6,235.1),SS,a=55,id='reveil_mitard')
    for t,L_ in(('caisse',((31,200),(31.6,292),(66.5,90),(39.5,18))),('baril',((30.2,66),(47.5,0),(73,94)))):
        for r,a in L_: k.ent(t,*pol(r,a),SS)
    return k
def nerv(k,a):
    """arc de soutènement en travers de l'anneau"""
    q=[(29.12,SS),(29.12,-4.6),(29.5,-3.9),(30.2,-3.56),(31,-3.5),(31.8,-3.56),(32.5,-3.9),(32.88,-4.6),(32.88,SS)];k.tige('int',[(*pol(r,a),z) for r,z in q],.17,'#4a5f5b',5,CONC)
def mur_raccord(k,s,o):
    """dessine le mur sauf l'embouchure vers le lac"""
    J=[j for j in range(len(s.t)) if abs(s.p[j][0]+60)<.4 and abs(s.p[j+1][0]+60)<.4]
    keep=[];n=len(s.t);j0=J[-1]+1 if J else 0
    idx=[(j0+i)%n for i in range(n)];idx=[i for i in idx if i not in J];pts=[s.p[idx[0]]]+[s.p[i+1] for i in idx];k.mur_v(Voie(pts),SS,PL,.4,[],None,inte(PL-SS,'#2b4f50','#7d918a',OCR,PEEL,BRICK),haut=False,col=False,bouts=False)
if __name__=='__main__':
    k=construire();print(k.ntri(),{c:len(v) for c,v in k.col.items()},len(k.ents))
