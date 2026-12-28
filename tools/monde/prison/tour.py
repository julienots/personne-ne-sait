"""Tour de l'Œil : hall, spirale, balcon à passerelles, salle de l'Œil, dôme."""
from commun import *
ZB=20.;ZO=40.;RI=6.95
LIENS=((180,36.3,12.),(90,36.3,8.6),(314,36.4,7.),(270,37.7,9.6))     # passerelles : angle, rayon d'arrivée, hauteur du toit
def construire():
    k=K('prison_tour');v=Voie.arc(0,0,7.2,0,360,s=.02);U=lambda a:v.proche(*pol(7.2,a))
    # ---- fût
    od=[O(U(a),2.3,0,3.1,'porte',OCR) for a in(270,0)];k.mur_v(v,0,5,.5,od,ext(5,PIE,hb=1.5),inte(5,'#7d4a2c','#cfc3a4',PETL),haut=False)
    for o,n in zip(od,('sud','est')): k.porte('tour_'+n,v,o,0,'badge')
    ow=[]
    for i in range(12):
        th=20+i*55;a=(AT+2+th*1.0)%360;z=(th/336*20 if th<336 else 20+(th-360)/336*20)+1.5
        if 6<z<37 and not 18.5<z<23.5: ow.append(O(U(a),1.05,z-5,z-3.9,'rond',PETL,verre=1))
    ow.append(O(U(188),1.7,ZB-5,ZB-2.3,'porte',OCR));k.mur_v(v,5,39.7,.5,ow,[(9,PIE,CONC),(9.5,OCR,METAL),(14.2,CRMD,CONC),(24,PIE,CONC),(24.5,OCR,METAL),(34.7,PET,PEEL)],[(9,'#cfc3a4',CONC),(9.12,OCR,METAL),(20,'#9fb0a2',CONC),(20.1,OCR,METAL),(34.7,'#6f8f8c',CONC)],haut=False)
    k.ent('porte',*pol(7.2,188),ZB,k.cap(*pol(1,188)),id='tour_balcon',w=1.7,h=2.7,type='badge')
    k.tour('ext',[(9.3,0),(9.25,.5),(8.6,1.),(8.0,1.25),(7.46,1.5)],0,0,0,PETD,PEEL,32,270+11,360-11);k.tour('ext',[(9.3,0),(9.25,.5),(8.6,1.),(8.0,1.25),(7.46,1.5)],0,0,0,PETD,PEEL,40,11,270-11)
    for a in(270,0):
        for s in(-1,1):
            p=[(7.3,0),(9.3,0),(9.25,.5),(8.6,1.),(8.0,1.25),(7.46,1.5),(7.3,1.5)];an=math.radians(a+s*11);T=tris(Polygon(p));pos=[(r*math.cos(an),r*math.sin(an),z) for r,z in T];nn=np.array([math.sin(an)*s,-math.cos(an)*s,0.]);fn=np.cross(np.array(pos[1])-pos[0],np.array(pos[2])-pos[0]);pos=pos if fn@nn>0 else [q for x in range(0,len(pos),3) for q in pos[x:x+3][::-1]];k.tri('ext',pos,nn,hexv(PETD),PEEL)
    k.col_sect(7.4,9.2,11,259,0,.95);k.col_sect(7.4,9.2,281,349,0,.95)
    # nervures élancées et évasement
    for i in range(12):
        a=15+i*30;k.tige('ext',[(*pol(r,a),z) for r,z in((8.1,1.1),(7.65,3),(7.5,12),(7.5,30),(8.0,33.5),(9.4,36.8),(11.3,39.4))],[.42,.32,.26,.24,.28,.34,.4],CRMD,6,CONC)
    k.tour('ext',[(7.44,31.5),(7.6,33),(8.2,35),(9.4,37.2),(10.9,39),(11.6,39.7)],0,0,0,PET,CONC,40)
    for r0,z in((8.4,35),(9.6,37.2)): k.col_sect(7.3,r0,0,360,z-1.2,z+1.2)
    # ---- hall
    tr=secteur(T_TOUR[0],7,T_TOUR[2],T_TOUR[3]);k.dalle(disque(0,0,7.3).difference(tr),-.02,0,'#c3bda4',TILE,le='int',dessous=False,chant=False,dec=[(disque(0,0,1.9),PETD,METAL),(disque(0,0,4.45).difference(disque(0,0,4.2)),OCR,METAL),(disque(0,0,4.2).difference(disque(0,0,3.0)),PET,TILE)])
    k.garde(Voie(arcpts(0,0,4.42,T_TOUR[2]-1,T_TOUR[3]-.5)),0,0,1.05,pas=1.8);k.garde(Voie([pol(4.42,T_TOUR[2]-1),pol(6.9,T_TOUR[2]-1)]),0,0,1.05)
    # colonne-nerf optique : du sous-sol à l'Œil
    k.tour('int',[(1.5,0),(1.5,.5),(1.1,.8),(.85,1.4),(.85,ZO-1)],0,0,0,PETD,METAL,16);k.cyl(0,0,1.45,0,.8);k.cyl(0,0,.9,.8,ZO)
    for i in range(13): k.tour('petit',[(.87,-.07),(.97,0),(.87,.07)],0,0,2+i*2.95,MNT,METAL,16,emit=1)
    for a in(40,160,280): k.tige('petit',[(*pol(1.02,a),1),(*pol(1.02,a),ZO-.5)],.07,OCR,5)
    for a,n in((292,'pupitre'),(318,'banc'),(340,'casier'),(30,'arbre')): k.prop('petit',n,*pol(5.9 if n!='casier' else 6.4,a),0,a-90)
    k.texte('petit','IL TE VOIT',*pol(6.92,315),3.6,.7,315+180,OCR)
    # ---- spirale
    c='#8d988e'
    for z0,z1 in((0,ZB),(ZB,ZO)):
        for a0,a1 in((202,202+168),(202+168,202+336)):
            zz=lambda a:z0+(a-202)/336*20;w=Voie(arcpts(0,0,5.72,a0,a1,n=30));k.escalier(w,-1.2,1.22,zz(a0),zz(a1),'int',c,CONC,OCR,cs=PET,marche=.19);k.garde(w,-1.15,lambda u,a0=a0,a1=a1:zz(a0)+(zz(a1)-zz(a0))*u/w.L,1.05,pas=2.1)
    k.dalle(secteur(4.5,7.0,178,202.2),ZB-.3,ZB,'#6f827c',PLATE,CRMD,CONC,PET,'int');k.col_sect(4.5,7.0,178,202.2,ZB-.3,ZB);k.garde(Voie(arcpts(0,0,4.56,178,202)),0,ZB,1.05)
    for i in range(9): th=15+i*78;z=(th/336*20 if th<336 else 20+max(0,(th-360))/336*20)+2.6;a=202+th;k.applique(*pol(RI-.02,a),z,a+180,75,SOD if i%2==0 else NEO)
    k.suspension(3.2,-1.5,5.2,1,SOD,.3) if 0 else None;k.lampe(*pol(3.,315),4.2,140,SOD)
    # ---- balcon et passerelles
    bal=disque(0,0,11).difference(disque(0,0,7.4));k.dalle(bal,ZB-.3,ZB,'#6f827c',PLATE,PET,METAL,OCR,'ext');k.col_sect(7.3,11,0,360,ZB-.3,ZB)
    for i in range(12): a=i*30;k.tige('ext',[(*pol(7.45,a),ZB-3),(*pol(8.8,a),ZB-1.2),(*pol(10.8,a),ZB-.25)],.13,PETD,5)
    vb=Voie.arc(0,0,10.85,0,360);hw=1.3;trb=[];
    for a,_,_ in LIENS: u=vb.proche(*pol(10.85,a));trb+=[(u-hw,u+hw)] if hw<u<vb.L-hw else []
    k.garde(vb,0,ZB,1.05,trb,pas=1.9)
    for a,r1,z1 in LIENS: passerelle(k,a,10.8,ZB,r1,z1)
    for a in(45,135,225,350): k.applique(*pol(7.46,a),ZB+3.2,a,190,SOD,1,'gros',1.8)
    # ---- salle de l'Œil
    tro=secteur(4.4,7.0,98-9,178.5);k.dalle(disque(0,0,13.2,n=48).difference(tro),ZO-.3,ZO,'#39565a',CHECK,PET,CONC,OCR,'ext','ext',dec=[(disque(0,0,3.6).difference(disque(0,0,3.3)),MNT,METAL),(disque(0,0,13.2,n=48).difference(disque(0,0,11.4,n=48)),'#6f827c',PLATE),(disque(0,0,9.2).difference(disque(0,0,9.)),OCR,METAL)])
    k.col_sect(1.,13.2,0,360,ZO-.3,ZO,[(4.4,7.0,89,178.5)]);k.garde(Voie(arcpts(0,0,4.3,89,178)),0,ZO,1.05);k.garde(Voie([pol(4.3,89),pol(7.1,89)]+arcpts(0,0,7.1,89,178.5)[0:]),0,ZO,1.05)
    ve=Voie.arc(0,0,11.3,0,360);oe=[O(ve.proche(*pol(11.3,a)),1.8,0,2.7,'rect',None) for a in(225,45,315)];k.mur_v(ve,ZO,ZO+1.05,.24,[dict(o,zt=1.2) for o in oe],[(.9,PETD,PEEL),(1.05,OCR,METAL)],[(.9,PET,PEEL),(1.05,OCR,METAL)],'ext','ext',cb=OCR);k.col_mur(ve,ZO+1.05,ZO+8,.2,[dict(o,zb=-1.05,zt=1.65) for o in oe],1)
    pf=[(11.3,1.05),(11.75,2.6),(11.9,4.4),(11.7,6.4),(11.3,8.)]
    for i in range(24):
        a=i*15+7.5;k.tige('ext',[(*pol(r,a),ZO+z) for r,z in pf],.09 if i%2 else .14,PETD,5)
    for (r,z) in pf[1:-1]: k.tige('ext',[(*pol(r,a),ZO+z) for a in range(0,360,9)],.05,PETD,4,ferme=True)
    for r in(1,-1): k.tour('verre',pf[::r],0,0,ZO,'#7fb0aa',METAL,40)
    k.garde(Voie.arc(0,0,13.05,0,360),0,ZO,1.05,pas=2.2)
    for a in(225,45,315): k.ent('porte',*pol(11.3,a),ZO,k.cap(*pol(1,a)),id='oeil_%d'%a,w=1.8,h=2.7,type='badge')
    k.tour('ext',[(11.2,8.),(13.0,8.0),(13.2,8.2),(13.1,8.5),(12.0,8.9),(9.5,10.1),(6.5,11.2),(3.4,11.9),(1.6,12.1),(1.5,12.7),(1.1,13.1),(.5,13.3),(.12,13.5),(.08,19),(0,19.1)],0,0,ZO,PET,PLATE,40);k.tour('ext',[(0,8.35),(5,8.3),(11.4,8.)],0,0,ZO,'#cfc3a4',METAL,32)
    k.tour('gros',[(13.02,8.02),(13.24,8.1),(13.24,8.3),(13.05,8.42)],0,0,ZO,OCR,METAL,40)
    for r,z0,z1 in((13.1,8.,8.5),(12,8.5,8.9),(10.6,8.9,9.35),(9.6,9.35,9.8),(8.6,9.8,10.2),(7.6,10.2,10.65),(6.2,10.65,11.1),(4.6,11.1,11.5),(3.2,11.5,11.95),(1.3,11.95,13)): k.cyl(0,0,r,ZO+z0,ZO+z1)
    for i in range(3): k.tige('petit',[(*pol(.9-.2*i,a),ZO+14.6+i*1.2) for a in range(0,360,30)],.03,OCR,4,ferme=True)
    k.tour('gros',[(0,-.25),(.25,0),(0,.25)],0,0,ZO+19.1,RED,METAL,8,emit=1)
    # socle de l'Œil : anneaux, câbles, pupitres
    k.tour('gros',[(3.0,0),(3.0,.25),(2.3,.4),(1.6,1.1),(1.2,2.),(1.7,2.7),(1.75,2.8)],0,0,ZO,PETD,METAL,24);k.tour('gros',[(0,2.6),(1.75,2.8)][::-1],0,0,ZO,DRK,METAL,20);k.cyl(0,0,2.6,ZO,ZO+.4);k.cyl(0,0,1.6,ZO+.4,ZO+2.75)
    for r,z in((2.35,.42),(1.76,2.76)): k.tour('gros',[(r,z-.05),(r+.09,z),(r,z+.05)],0,0,ZO,MNT,METAL,24,emit=1)
    for i in range(6): a=20+i*60;k.tige('gros',[(*pol(2.6,a),ZO+.1),(*pol(2.1,a),ZO+1.2),(*pol(3.2,a),ZO+3.4),(*pol(4.6,a),ZO+8.1)],.09,OCR if i%2 else STL,5)
    for i,(a,n) in enumerate(((200,'console'),(235,'console'),(270,'console'),(305,'console'),(340,'console'),(15,'console'),(60,'pupitre'))): k.prop('petit',n,*pol(9.7,a),ZO,a-90)
    for a in(218,288,0): k.prop('petit','fauteuil',*pol(8.3,a),ZO,a+90)
    for i in range(8): a=i*45+10;k.tour('petit',[(0,-.05),(.3,0)],*pol(8.4,a),ZO+8.1,'#ffe2b8' if i%2 else '#dffcf0',METAL,10,emit=1);k.lampe(*pol(8.4,a),ZO+7.7,120,SOD if i%2 else NEO)
    # éclairage nocturne : projecteurs de sol au pied, anneau vert-de-gris sous la couronne
    for i in range(8):
        a=i*45+22.5;p=pol(11.6,a);k.tour('petit',[(.34,.0),(.3,.13),(.22,.15)],*p,.0,PETD,METAL,10);k.tour('petit',[(.22,.15),(0,.19)],*p,.0,'#ffd9a4',METAL,10,emit=1);k.lampe(*p,.75,420,SOD,1)
        if i%2: q=pol(10.4,a);k.lampe(*q,ZB+1.2,240,MNT,1);k.tour('petit',[(.16,.0),(.16,.12),(0,.16)],*q,ZB+.02,'#9ff5dc',METAL,8,emit=1)
    # ---- entités
    k.zone('hall_tour','Hall de la Tour',-7,-7,7,7,-.5,19,1,'a_tower');k.zone('oeil','La salle de l\'Œil',-13,-13,13,13,ZO-.5,ZO+9,1,'a_tower');k.zone('spirale','La spirale',-7,-7,7,7,19,ZO-.5,1,'a_tower')
    k.spot('garde',*pol(4.0,275),0,a=270,id='hall_tour');k.spot('garde',*pol(9.4,150),ZB,a=150,id='balcon_tour');k.spot('garde',*pol(8.2,250),ZO,a=70,id='oeil_1');k.spot('garde',*pol(8.2,325),ZO,a=145,id='oeil_2')
    k.ent('patrouille',*pol(9.4,0),ZB,id='ronde_balcon',pts=[[round(pol(9.4,a)[0],2),ZB,round(-pol(9.4,a)[1],2)] for a in range(0,360,30)],boucle=1)
    k.ent('camera',*pol(6.7,300),4.2,k.cap(*pol(1,120)),id='cam_hall');k.ent('camera',*pol(10.8,20),ZO+7.4,k.cap(*pol(1,200)),id='cam_oeil');k.ent('camera',*pol(7.6,60),ZB+3,k.cap(*pol(1,60)),id='cam_balcon')
    k.ent('eclat',*pol(24,314),14.4,id='ec_passerelle');k.ent('eclat',0,0,ZO+20.2,id='ec_fleche');k.ent('eclat',*pol(12.3,135),ZO+1,id='ec_corniche');k.ent('carnet',*pol(9.7,60),ZO+1.1,id='carnet_oeil');k.ent('oeil',0,0,46,id='oeil',r=2.8)
    return k
def passerelle(k,a,r0,z0,r1,z1):
    """tablier métallique, arc porteur, haubans"""
    p0,p1=pol(r0,a),pol(r1,a);w=Voie([p0,p1]);L_=w.L;Z=lambda u:z0+(z1-z0)*u/L_;n=10;c=hexv('#6f827c')
    def bande(o0,o1,dz0,dz1,cc,lay,up):
        for i in range(n):
            u0,u1=L_*i/n,L_*(i+1)/n;q=[(*w.P(u0,o0),Z(u0)+dz0),(*w.P(u0,o1),Z(u0)+dz1),(*w.P(u1,o1),Z(u1)+dz1),(*w.P(u1,o0),Z(u1)+dz0)];nn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);nn/=np.linalg.norm(nn)
            if nn@np.array(up)<0: q=q[::-1];nn=-nn
            k.tri('ext',[q[m] for m in(0,1,2,0,2,3)],nn,cc*(1.05 if i%2 else .95),lay)
    t=w.n[0];bande(-1.15,1.15,0,0,c,PLATE,(0,0,1));bande(-1.15,1.15,-.22,-.22,c*.6,METAL,(0,0,-1));bande(1.15,1.15,-.22,0,hexv(OCR),METAL,(*t,0));bande(-1.15,-1.15,-.22,0,hexv(OCR),METAL,(*-t,0))
    us=np.linspace(0,L_,11)
    for s in(-1.05,1.05):
        fl=[(*w.P(u,s),Z(u)-.25-2.0*math.sin(math.pi*u/L_)) for u in us];k.tige('ext',fl,.09,PETD,5)
        for i in range(1,10): k.tige('ext',[(*w.P(us[i],s),Z(us[i])-.2),fl[i]],.045,PETD,3);k.tige('ext',[fl[i],(*w.P(us[i+1],s),Z(us[i+1])-.2)],.035,PETD,3) if i<9 else None
        k.garde(w,s,Z,1.05,pas=2.5)
    x,y=pol(r1,a);d=(p1[0]-p0[0])/L_,(p1[1]-p0[1])/L_;e=.0;k.rampe(p1[0],p1[1],p0[0],p0[1],2.3,z1,z0)
    if z0-Z(L_*.55)>0: u=L_*.5;q=w.P(u);k.tige('gros',[(*q,0),(*q,Z(u)-2.2)],[.3,.2],PIE,8,CONC);k.tour('gros',[(.55,0),(.5,.3),(.3,.5)],*q,0,PIE,CONC,10);k.cyl(*q,.3,0,Z(u)-2.2)
