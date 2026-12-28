"""Enceinte ronde, miradors, porte sud, poterne, sol de la cour et ses vies."""
from commun import *
RW=109.4;TW=3.;ZW=7.4;MIR=[22.5+45*i for i in range(8)];ESC=[8.,97.,188.,330.]       # chemin de ronde
GC=((7.6,-110.),(-7.6,-110.));GR=5.
da=lambda a,b:abs((a-b+180)%360-180)
def emprises():
    return unary_union([bloc_poly(0),disque(*REF,REFR),sect_a(*INF,3),sect_a(*ADM,3.),disque(*CAR),sect_a(*ATE,3),sect_a(*BUA,2.5),sect_a(*CUI,2),disque(*BIB),disque(0,0,7.6)])
def construire():
    k=K('prison_enceinte');rn=random.Random(5)
    # ================= SOL
    B=emprises();hole=unary_union([secteur(*T_CHA),disque(*pol(75.5,3.5),1.2,n=18)]);S=disque(0,0,112,n=144).difference(B).difference(hole)
    A=secteur;c0='#8b8f80';dec=[]
    court=affinity.translate(affinity.rotate(rect(-6.6,-12,6.6,12),8,origin=(0,0)),*pol(62,8));cc=pol(62,8);inC=lambda p:p.intersection(court)
    lg=lambda g:dec.append((g,CRM,CONC))
    lc=lambda x,y:(cc[0]+x*math.cos(math.radians(8))-y*math.sin(math.radians(8)),cc[1]+x*math.sin(math.radians(8))+y*math.cos(math.radians(8)))
    rc=lambda a,b,c,d:Polygon([lc(a,b),lc(c,b),lc(c,d),lc(a,d)])
    for q in(rc(-6.6,-12,-6.5,12),rc(6.5,-12,6.6,12),rc(-6.6,-12,6.6,-11.9),rc(-6.6,11.9,6.6,12),rc(-6.6,-.05,6.6,.05),disque(*cc,1.85).difference(disque(*cc,1.75)),rc(-1.9,-12,-1.8,-6.2),rc(1.8,-12,1.9,-6.2),rc(-1.9,6.2,-1.8,12),rc(1.8,6.2,1.9,12),rc(-1.9,-6.3,1.9,-6.2),rc(-1.9,6.2,1.9,6.3)): lg(q)
    dec+=[(disque(*cc,1.75),OCR,CONC),(unary_union([disque(*lc(0,-10.6),6.2),disque(*lc(0,10.6),6.2)]).intersection(court),'#a8623a',CONC),(court,'#39686a',CONC)]
    # place centrale : un iris autour de la tour-pupille
    dec+=[(A(28.6,29,0,360),OCR,CONC),(A(9.6,10.4,0,360),'#24363a',TILE)]
    N=48
    for i in range(N):
        a=i*360/N;r=[21.5,25.5,23,27.4][i%4];dec.append((Polygon([pol(10.4,a),pol(10.4,a+360/N),pol(r,a+360/N*.62),pol(r,a+360/N*.38)]),['#3f6e6c','#c07a48','#4f807b','#2f5c5b'][(i*7)%4 if i%3 else 0],TILE))
    dec+=[(A(10.4,28.6,0,360),'#a7a690',TILE)]
    dec+=[(A(33.6,34.0,0,360),'#2a3b3d',PLATE)]                      # rigole
    # route de ronde
    dec+=[(A(101.9,102.05,a,a+1.6),CRM,CONC) for a in range(0,360,4)]
    dec+=[(A(98.2,106.4,0,360),'#565d5b',CONC),(A(97.7,98.2,0,360),'#b9b6a4',CONC),(A(106.4,106.9,0,360),'#b9b6a4',CONC)]
    av=lambda a,r0,r1,w:affinity.rotate(rect(r0,-w/2,r1,w/2),a,origin=(0,0))
    for r in range(64,97,6): dec.append((Polygon([pol(r,270-.9),pol(r,270+.9),pol(r+2.2,270)]),YEL,CONC))
    dec+=[(av(270,29,113,7.6),'#6a716c',CONC),(av(270,29,113,8.4),CRMD,CONC),(av(45,29,113,4.6),'#8f8a76',TILE),(av(143,60,97,3),'#8f8a76',TILE)]
    # secteur sportif, jardin, coin des vieux
    dec+=[(disque(*pol(84,-13),6.4,n=28),'#7a3f34',CLOTH),(disque(*pol(84,-13),6.9,n=28),CRMD,CONC),(disque(*pol(50,51),1.6,n=16),'#5a5136',TERRE),(disque(*pol(50,51),6.2,n=28),'#b98f62',TILE),(disque(*pol(50,51),6.7,n=28),'#2f5c5b',TILE)]
    for r in(69.5,73,76.5,80,83.5): dec.append((A(r,r+1.9,63.5,74),'#5b432c',TERRE))
    dec+=[(sect_a(67.5,88,62.5,75,2),'#7b7a4a',HERBE),(A(84.6,85.9,20,44),'#6d6350',CONC),(A(37,97,-29,61),'#93866a',TERRE)]
    for a0,a1,r0,r1 in((104.5,109.4,62,96),(133,146,64,96),(222.5,229,58.5,95),(246,249.5,40,60),(292,297,40,62),(331,331.8,38,82),(152,210,62,95),(112,130,62,95)): dec.append((sect_a(r0+.5,r1,a0,a1,1.5) if a1-a0>4 else A(r0,r1,a0,a1),'#6f7a4c',HERBE))
    # usure : taches et rustines
    for i in range(46):
        r,a=rn.uniform(33,111),rn.uniform(0,360);q=disque(*pol(r,a),rn.uniform(.6,2.2),n=9);q=affinity.scale(q,1,rn.uniform(.4,1));dec.insert(0,(affinity.rotate(q,rn.uniform(0,180)),rn.choice(('#747a70','#7e8274','#82796a')),CONC)) if da(a,15)>48 and not (r>97) else None
    k.dalle(S,-.02,0,c0,CONC,le='ext',dec=dec,chant=False,dessous=False)
    k.col_sect(3.0,130,0,360,PL,0,TROUS+[(74.2,76.8,2.55,4.45)]+[(36.5,58,*sorted((a0,a1))) for a0,a1 in((132,146),(214,228))]);k.cyl(0,0,3.6,PL,0)
    for a in range(0,360,30): k.box(*pol(75.5,3.5),0,0,0,0) if 0 else None
    px,py=pol(75.5,3.5);k.col_sect(1.2,2.2,0,360,PL,0,cx=px,cy=py)
    for c,C in((1,C1),(2,C2)): k.col_sect(1.,17,0,360,PL,0,[trou_c(c)],cx=C[0],cy=C[1]);k.cyl(*C,2.,PL,0)
    # ================= MUR
    gm=math.degrees(math.asin(11.9/RW));v=Voie.arc(0,0,RW,270+gm,630-gm);U=lambda a,r=RW:v.proche(*pol(r,a))
    pot=O(U(45),2.4,0,3.,'porte',OCR);st=[(1.4,PETD,PEEL),(1.52,OCR,METAL),(5.2,PIE,CONC),(ZW,CRMD,BRICK)]
    fs=O(U(205.5),2.6,0,2.9,'rect',None);k.ent('fissure',*v.P(fs['u']),0,k.cap(*pol(1,205.5)),id='fis_enceinte',w=2.6,h=2.9,ep=TW);k.mur_v(v,0,ZW,TW,[pot,fs],st,st,'ext','ext',bouts=True,cb='#7d8a84');k.porte('poterne',v,pot,0,'badge')
    k.balaye(v,[(1.5,ZW-.5),(1.8,ZW-.3),(1.8,ZW-.08),(1.5,ZW)],PETL,CONC,'ext');rv=Voie(arcpts(0,0,RW,630-gm,270+gm));k.balaye(rv,[(1.5,ZW-.5),(1.8,ZW-.3),(1.8,ZW-.02),(1.5,ZW)],PETL,CONC,'ext')
    # parapet extérieur, interrompu aux miradors
    vp=Voie.arc(0,0,RW+1.28,270+gm,630-gm)
    segs=[];b=0
    for m in sorted(U(a) for a in MIR): segs.append((b,m-3.9));b=m+3.9
    segs.append((b,v.L))
    for a,b in segs:
        w=vp.coupe(a*vp.L/v.L,b*vp.L/v.L);k.mur_v(w,ZW,ZW+1.6,.42,[],[(1.6,PIE,CONC)],[(.12,DRK,METAL),(1.6,PIE,CONC)],'ext','ext',cb=PETL)
        n=int(w.L/4.4)
        for i in range(n+1):
            u=w.L*i/n;p0=w.P(u,.05);p1=w.P(u,.6);k.tige('petit',[(*p0,ZW+1.55),(*p0,ZW+2.05),(*p1,ZW+2.5)],.035,DRK,3)
        for f in(.15,.45,.75,1.): k.balaye(w,[(.05+.55*f-.012,ZW+2.05+.45*f),(.05+.55*f+.012,ZW+2.05+.45*f),(.05+.55*f,ZW+2.07+.45*f),(.05+.55*f-.012,ZW+2.05+.45*f)],STL,METAL,'petit',lisse=.2)
    # garde-corps côté cour, ouvert aux escaliers
    vg=Voie.arc(0,0,RW-1.42,270+gm,630-gm);R_=lambda a:vg.proche(*pol(RW-1.42,a));k.garde(vg,0,ZW,1.05,[(R_(a+6.75),R_(a+8.05)) for a in ESC]+[(R_(a)-3.6,R_(a)+3.6) for a in MIR],pas=3.6,lisses=2)
    # contreforts courbes
    for i in range(48):
        a=i*7.5+3.75
        if da(a,270)<8 or da(a,45)<3 or da(a,205.5)<2.2 or min(da(a,m) for m in MIR)<3: continue
        for s in(1,-1):
            if s<0 and any(-1.<(a-e+180)%360-180<9.5 for e in ESC): continue
            h=math.degrees(.5/RW);w=Voie([pol(RW,a-h*s),pol(RW,a+h*s)]);k.balaye(w,[(3.1,0),(2.55,.9),(2.1,2.3),(1.8,4.2),(1.6,6.2),(1.46,6.9)],PIE if s>0 else CRMD,CONC,'ext',bouts=False)
            pr=[(1.45,0),(3.1,0),(2.55,.9),(2.1,2.3),(1.8,4.2),(1.6,6.2),(1.46,6.9)];T=tris(Polygon(pr))
            for u,sg_ in((0,-1),(w.L,1)):
                pos=[(*w.P(u,o),z) for o,z in T];nn=np.array([*(w.t[0]*sg_),0.]);fn=np.cross(np.array(pos[1])-pos[0],np.array(pos[2])-pos[0]);pos=pos if fn@nn>0 else [q for x in range(0,len(pos),3) for q in pos[x:x+3][::-1]];k.tri('ext',pos,nn,hexv(CRMD),CONC)
            k.box(*pol(RW+s*2.05,a),.65,.5,0,1.8,a);k.box(*pol(RW+s*1.65,a),.25,.5,0,6,a)
    # escaliers du chemin de ronde
    for a in ESC:
        w=Voie(arcpts(0,0,RW-1.5-1.25,a,a+6.6));k.escalier(w,-1.15,1.2,0,ZW,'ext','#97a096',CONC,OCR,plein=0,cs=PIE);k.garde(w,-1.1,lambda u:ZW*u/w.L,1.05,pas=2.6);k.dalle(secteur(RW-3.95,RW-1.45,a+6.6,a+8.1),ZW-3.2,ZW,'#7d8a84',PLATE,PIE,CONC,PIE,'ext');k.col_sect(RW-3.95,RW-1.45,a+6.6,a+8.1,0,ZW);k.mur_v(Voie(arcpts(0,0,RW-3.95,a+6.6,a+8.1)[::-1]),0,ZW-3.2,.02,[],[(3,PIE,CONC),(4.2,PIE,CONC)],None,haut=False,col=False,bouts=False);k.mur_v(Voie([pol(RW-3.95,a+8.1),pol(RW-1.45,a+8.1)][::-1]),0,ZW-3.2,.02,[],[(4.2,PIE,CONC)],None,haut=False,col=False,bouts=False)
        k.garde(Voie(arcpts(0,0,RW-3.85,a+6.6,a+8.05)+[pol(RW-1.5,a+8.05)]),0,ZW,1.05,pas=2.)
    # miradors
    for i,a in enumerate(MIR): mirador(k,a,i)
    porte_sud(k)
    # poterne : auvent, lampe
    q=v.coupe(U(45)-1.9,U(45)+1.9);k.balaye(q,[(1.5,3.15),(2.6,3.35),(2.62,3.5),(1.5,3.6)],OCR,METAL,'ext',bouts=True);k.applique(*pol(RW-1.52,46.6),3.1,45+180,110,SOD,1,'gros',1.4);k.applique(*pol(RW+1.52,46.6),3.1,45,110,SOD,1,'gros',1.4);panneau(k,*pol(RW-1.52,43.3),2.3,225,1.6,.5,PETD,t='SERVICE',th=.24)
    eclairage(k)
    cour(k,cc,lc)
    ents(k)
    return k
def mirador(k,a,i):
    x,y=pol(RW,a);z=ZW;zc=11.3
    k.tour('ext',[(3.0,0),(2.75,.5),(2.6,2),(2.6,4.6),(3.1,5.8),(4.3,6.9),(4.5,7.1),(4.5,ZW)],x,y,0,PIE,CONC,20);k.tour('ext',[(4.5,ZW),(1.5,ZW)],x,y,0,'#7d8a84',PLATE,20);k.cyl(x,y,2.65,0,5);k.cyl(x,y,4.5,6.6,ZW)
    k.tour('ext',[(4.52,6.98),(4.6,7.0),(4.6,7.16),(4.52,7.18)],x,y,0,OCR,METAL,20)
    k.tour('ext',[(1.5,ZW),(1.4,ZW+.3),(1.4,zc-.25)],x,y,0,CRMD,PEEL,14);k.cyl(x,y,1.45,ZW,zc)
    # garde du plateau (ouverte sur le chemin de ronde)
    A0=math.degrees(math.asin(1.7/4.4));tg=a+90
    for s in(0,180): k.garde(Voie(arcpts(x,y,4.4,a+s-90+A0+8,a+s+90-A0-8)),0,ZW,1.05,pas=1.9,c=PETL)
    # hélice
    h0=a+180-150;w=Voie(arcpts(x,y,2.18,h0,h0+158,n=16));k.escalier(w,-.66,.68,ZW,zc,'ext','#6f827c',PLATE,OCR,cs=PETD);k.garde(w,.62,lambda u:ZW+(zc-ZW)*min(u,w.L*.62)/w.L,1.0,trous=[(w.L*.6,w.L)],pas=1.6)
    # cabine
    f0,f1=h0+62,h0+158;fl=disque(x,y,3.6,n=24).difference(secteur(1.42,2.92,f0,f1,x,y));k.dalle(fl,zc-.25,zc,'#7a6a52',WOOD,CRMD,CONC,OCR,'ext');k.col_sect(1.0,3.6,0,360,zc-.25,zc,[(1.42,2.92,f0%360,f0%360+96)],cx=x,cy=y);k.cyl(x,y,1.05,zc-.25,zc)
    vc=Voie.arc(x,y,3.5,0,360);k.mur_v(vc,zc,zc+1.0,.14,[],[(1.,PETD,PEEL)],[(1.,PET,PEEL)],'ext','ext',cb=OCR)
    k.garde(Voie(arcpts(x,y,2.98,f0,f1-2)),0,zc,1.0,pas=1.8)
    for j in range(12): p=pol(3.5,j*30,x,y);k.tige('ext',[(*p,zc+.95),(*p,zc+2.7)],.05,PETD,4)
    k.tour('verre',[(3.5,zc+1.),(3.5,zc+2.65)],x,y,0,'#7fb0aa',METAL,24);k.tour('ext',[(3.5,2.6),(4.2,2.62),(4.25,2.75),(3.4,3.15),(1.7,3.65),(.5,3.8),(0,3.85)],x,y,zc,PET,PLATE,24);k.tour('ext',[(0,2.6),(3.5,2.6)],x,y,zc,CRMD,METAL,20);k.cyl(x,y,3.9,zc+2.62,zc+3.2);k.cyl(x,y,2.2,zc+3.2,zc+3.7);k.col_mur(vc,zc+1.,zc+2.62,.08,(),1)
    k.tour('gros',[(.5,0),(.5,.15),(.18,.25),(.18,.75)],x,y,zc+3.75,DRK,METAL,10);k.prop('petit','fauteuil',*pol(2.3,h0+158+80,x,y),zc,a+90,.8,solide=False);k.lampe(x,y,zc+2.35,70,SOD,1);k.tour('petit',[(0,2.42),(.22,2.5),(.24,2.6)],*pol(1.2,a,x,y),zc,'#ffd9a4',METAL,8,emit=1)
    k.texte('gros',str(i+1),*pol(2.62,a+180,x,y),3.4,1.7,a+180,OCR)
    k.spot('garde',*pol(2.3,h0+158+55,x,y),zc,a=a+180,id='mirador_%d'%(i+1));k.ent('projecteur',x,y,round(zc+4.7,2),k.cap(*pol(1,a+180)),id='proj_%d'%(i+1))
def porte_sud(k):
    """deux tambours, passage voûté en sas, pont du chemin de ronde"""
    H_=12.6;pas=unary_union([disque(*c,GR) for c in GC])
    for s,(x,y) in zip((1,-1),GC):
        v=Voie.arc(x,y,GR-.25,0,360);U=lambda a:v.proche(*pol(GR-.25,a,x,y));dedans=180 if s>0 else 0;deh=0 if s>0 else 180
        o0=[O(U(dedans),1.7,0,2.7,'porte',OCR),O(U(90),1.7,0,2.7,'porte',OCR),O(U(90+45*s),.5,1.4,3.2,'plein',PETL,verre=1),O(U(270-45*s),.45,2.,4.,'plein',PETL,barre=1),O(U(270),.45,2.,4.,'plein',PETL,barre=1)]
        o1=[O(U(deh),1.7,.02,2.6,'porte',OCR),O(U(dedans),1.7,.02,2.6,'porte',OCR)]+[O(U(a),.95,1.,2.7,'plein',PETL,verre=1) for a in(52,90,128,232,270,308)]
        k.mur_v(v,0,ZW,.5,o0,ext(ZW,PIE,hb=1.4),inte(ZW,'#2f5c5b','#a9b8a8'),haut=False);k.mur_v(v,ZW,H_,.5,o1,[(H_-ZW,PIE,CONC)],inte(H_-ZW,'#7d4a2c','#b5b19a',CRMD),haut=False);corniche(k,v,ZW+.0,PIE,OCR,.4);corniche(k,v,H_+.05,PIE,OCR,.5)
        k.porte('porte_tambour%d'%(s%3),v,o0[0],0,'badge',id2=1) if 0 else k.ent('porte',*v.P(o0[0]['u']),0,k.cap(-s,0),id='sas_poste_%s'%('est' if s>0 else 'ouest'),w=1.7,h=2.7,type='badge')
        k.ent('porte',*v.P(o0[1]['u']),0,k.cap(0,1),id='sas_cour_%s'%('est' if s>0 else 'ouest'),w=1.7,h=2.7,type='badge')
        # hélice 0 -> toit (tambour ouest) ; planchers
        k.dalle(disque(x,y,GR-.3),-.02,0,'#8a968c',CHECK,le='int',dessous=False,chant=False)
        if s<0:
            a0=113;t1=214;t2=t1+150;k.escalier(Voie(arcpts(x,y,3.4,a0,a0+t1,n=24)),-1.05,1.05,0,ZW,'int','#7a8d86',PLATE,OCR,cs=PETD);k.garde(Voie(arcpts(x,y,2.4,a0,a0+t1,n=24)),0,lambda u:ZW*u/(math.radians(t1)*2.4),1.05,pas=1.9)
            fl=disque(x,y,GR-.3).difference(secteur(2.3,GR,a0+t1-108,a0+t1,x,y));k.dalle(fl,ZW-.3,ZW,'#8a968c',CHECK,CRMD,CONC,OCR,'int');k.col_sect(1.,GR-.4,0,360,ZW-.3,ZW,[(2.3,GR,(a0+t1-108)%360,(a0+t1-108)%360+108)],cx=x,cy=y);k.cyl(x,y,1.1,ZW-.3,ZW);k.garde(Voie(arcpts(x,y,2.25,a0+t1-108,a0+t1-4)),0,ZW,1.05,pas=1.8);k.garde(Voie([pol(2.25,a0+t1-108,x,y),pol(GR-.55,a0+t1-108,x,y)]),0,ZW,1.05)
            b0=a0+t1+53;k.escalier(Voie(arcpts(x,y,3.4,b0,b0+t2-t1,n=18)),-1.05,1.05,ZW,H_,'int','#7a8d86',PLATE,OCR,cs=PETD);k.garde(Voie(arcpts(x,y,2.4,b0,b0+t2-t1,n=18)),0,lambda u:ZW+(H_-ZW)*u/(math.radians(t2-t1)*2.4),1.05,pas=1.9)
            hs=(b0+t2-t1-92,b0+t2-t1);rf=disque(x,y,GR-.05).difference(secteur(2.3,GR-.5,*hs,x,y));k.dalle(rf,H_-.3,H_,'#6d7a74',CONC,CRMD,CONC,PIE,'ext','int');k.col_sect(1.,GR,0,360,H_-.3,H_,[(2.3,GR-.5,hs[0]%360,hs[0]%360+92)],cx=x,cy=y);k.cyl(x,y,1.1,H_-.3,H_);k.garde(Voie(arcpts(x,y,2.25,hs[0],hs[1]-4)),0,H_,1.05,pas=1.8);k.garde(Voie([pol(2.25,hs[0],x,y),pol(GR-.4,hs[0],x,y)]),0,H_,1.05)
        else:
            k.dalle(disque(x,y,GR-.3),ZW-.3,ZW,'#8a968c',CHECK,CRMD,CONC,OCR,'int');k.cyl(x,y,GR-.3,ZW-.3,ZW);k.dalle(disque(x,y,GR-.05),H_-.3,H_,'#6d7a74',CONC,CRMD,CONC,PIE,'ext','int');k.cyl(x,y,GR-.05,H_-.3,H_)
            k.prop('petit','console',x+.6,y-3.3,0,180+180);k.prop('petit','bureau',x+3.0,y+1.,0,90);k.prop('petit','casier',x+2.9,y-2.4,0,60);k.prop('petit','casier',x+2.5,y+3.0,0,140);k.prop('petit','table_ronde',x+.6,y+.2,ZW,20);k.prop('petit','casier',x-1.9,y+3.7,ZW,205);k.spot('garde',x+.2,y+1.6,0,a=180,id='poste_sas');k.spot('garde',x-1.6,y-2,ZW,a=270)
            antenne(k,x+1.5,y,H_,6)
        k.suspension(x,y,ZW-.3,120,SOD,2.2,g=1.3);k.suspension(x,y,H_-.3,90,SOD,1.2)
        acrotere(k,Voie.arc(x,y,GR-.1,0,360),H_,.9,PIE)
        k.applique(*pol(GR+.02,90,x,y),3.4,90,170,SOD,1,'gros',1.6);k.applique(*pol(GR+.02,270,x,y),5.,270,200,SOD,1,'gros',1.8)
    # façades du passage
    for Y,n in((-105.6,1),(-114.4,-1)):
        v=Voie([(6*n,Y),(-6*n,Y)][::-1]) if 0 else Voie([(-6*n*-1,Y),(6*n*-1,Y)]);o=O(6,6.2,0,5.2,'cintre',OCR);k.mur_v(v,0,ZW,.6,[o],ext(ZW,PIE,hb=1.4),inte(ZW,PETD,'#8fa39c'),'ext','ext');k.porte('porte_sud_%s'%('cour' if n>0 else 'route'),v,o,0,'lourde')
        p=L_fronton();T=tris(p);d=.3*n
        for s in(1,-1): k.tri('ext',[(x,Y+s*.3,z+ZW) for x,z in (T if s<0 else [q for a in range(0,len(T),3) for q in T[a:a+3][::-1]])],(0,s,0),hexv(PIE),CONC)
        cr=[(4.2-8.4*i/16,ZW+1.1+2.*math.sin(math.pi*i/16)) for i in range(17)]
        for a,b in zip(cr,cr[1:]): A,B_,C,D=(a[0],Y-.38,a[1]),(a[0],Y+.38,a[1]),(b[0],Y+.38,b[1]),(b[0],Y-.38,b[1]);nn=np.cross(np.array(B_)-A,np.array(C)-A);nn/=np.linalg.norm(nn);T_=[A,B_,C,A,C,D] if nn[2]>0 else [A,C,B_,A,D,C];k.tri('ext',T_,nn if nn[2]>0 else -nn,hexv(PETL),METAL)
        k.box(0,Y,4.4,.3,ZW,ZW+1.1);k.box(0,Y,2.9,.3,ZW+1.1,ZW+2.5)
        # l'Œil en relief
        yo=Y+n*.32;A_=180 if 0 else (90 if n>0 else 270)
        for r0,r1,c,e in((1.25,1.5,OCR,0),(.62,1.25,CRM,0),(.0,.62,PETD,0)):
            q=disque(0,0,r1,n=20).difference(disque(0,0,r0,n=20)) if r0 else disque(0,0,r1,n=20);T=tris(q);k.tri('ext',[(x,yo+n*(.02 if r0>1 else .0),z+ZW+1.35) for x,z in (T if n<0 else [q_ for a in range(0,len(T),3) for q_ in T[a:a+3][::-1]])],(0,n,0),hexv(c),METAL,e)
        k.sphere_('gros',0,yo+n*.02,ZW+1.35,.26,SOD) if hasattr(k,'sphere_') else k.tour('gros',[(0,-.02),(.24,0)],0,yo+n*.06,ZW+1.35,SOD,METAL,8) if 0 else None
        k.enseigne(v,1,.6,'LA PUPILLE',6,6.35,.62,PETD,'ext')
        k.lampe(0,Y+n*2.2,ZW-.4,160,SOD,1)
    # plafond du sas / tablier du chemin de ronde
    p=rect(-6,-114.5,6,-105.5).difference(pas.buffer(-.1));k.dalle(p,ZW-1.6,ZW,'#7d8a84',PLATE,CRMD,CONC,PIE,'ext');k.box(0,-110,3.0,4.7,ZW-1.6,ZW);[k.box(s*4.2,-110+t*3.9,1.8,.9,ZW-1.6,ZW) for s in(1,-1) for t in(1,-1)]
    for y in(-107.5,-110,-112.5): k.neon(0,y,ZW-1.6,0,110,NEO)
    for x in(-2.4,2.4): k.tige('petit',[(x,-114,ZW-1.75),(x,-106,ZW-1.75)],.07,OCR,5)
    for y in(-107.6,-112.4):
        for x in(-3.05,3.05): k.tour('petit',[(.12,0),(.12,1.),(.09,1.05),(0,1.06)],x,y,0,YEL,METAL,8);k.cyl(x,y,.12,0,1.05,2)
    k.spot('garde',2.1,-103.6,0,a=90,id='porte_1');k.spot('garde',-2.1,-116,0,a=270,id='porte_2')
def L_fronton(): return Polygon([(-4.2,0),(4.2,0),(4.2,1.1)]+[(4.2-8.4*i/16,1.1+2.*math.sin(math.pi*i/16)) for i in range(1,16)]+[(-4.2,1.1)])
def cour(k,cc,lc):
    P8=8+90
    # paniers, gradins courbes
    for y,s in((-11.4,1),(11.4,-1)): x_,y_=lc(0,y);k.prop('petit','panier',x_,y_,0,8+(180 if s>0 else 0),1.12,fl=2)
    for i in range(4):
        r0=89+i*.95;z=.42*(i+1);w=Voie.arc(0,0,r0+.48,-3,19);k.balaye(w.coupe(0,w.L) if 0 else Voie(arcpts(0,0,r0,19,-3)),[(0,z-.42 if i else 0),(0,z-.1),(.06,z-.1),(.06,z)],[OCRD,PETL][i%2],PLANCHE,'gros');k.dalle(secteur(r0-.06,r0+.95,-3,19),z-.1,z,WOD,WOOD,le='gros',dessous=False);k.col_sect(r0,r0+.95,-3,19,0,z)
    w=Voie.arc(0,0,92.8,-3,19);k.mur_v(w,0,2.6,.18,[],[(1.1,PETD,PEEL),(2.6,PIE,CONC)],[(2.6,PIE,CONC)],'ext','ext',cb=OCR)
    for a,s in((-3,-1),(19,1)):
        q=Voie([pol(89,a),pol(92.8,a)] if s<0 else [pol(92.8,a),pol(89,a)]);
        for i in range(4): r0=89+i*.95;k.mur_v(Voie([pol(r0,a),pol(r0+.95,a)][::s]) if 0 else Voie([pol(r0,a),pol(r0+.95,a)] if s<0 else [pol(r0+.95,a),pol(r0,a)]),0,.42*(i+1),.02,[],[(2,PETD,PEEL)],[(2,PETD,PEEL)],'gros','gros',col=False,haut=False)
    # muscu
    mx,my=pol(84,-13)
    for r,a,n,ro in((3.6,30,'banc_muscu',50),(3.4,150,'banc_muscu',170),(3.6,270,'banc_muscu',290),(5.2,90,'barre_traction',90+90),(5.1,205,'barre_traction',205+90),(5.0,330,'barres_dips',60)):
        k.prop('petit',n,*pol(r,a,mx,my),0,ro,solide=n!='barre_traction')
        if n=='barre_traction': x_,y_=pol(r,a,mx,my);k.box(x_,y_,1.25,.04,2.42,2.5,ro,1);[k.cyl(*pol(d,ro,x_,y_),.06,0,2.5,1) for d in(-1.2,0,1.2)]
    for i in range(7): x_,y_=pol(1.4+.2*(i%3),i*51,mx,my);p=L();p.cyl(.035,.5,0,0,.16,STL,axis='x',n=8);p.cyl(.15,.12,-.24,0,.16,DRK,axis='x',n=14);p.cyl(.15,.12,.24,0,.16,DRK,axis='x',n=14);k.put('petit',p,x_,y_,0,i*40)
    k.prop('petit','miroir',*pol(6.6,-13,mx,my),0,-13-90);lampadaire(k,*pol(7.6,167,mx,my),0,167+180,6,240,1)
    # coin des vieux : grand arbre, banc circulaire, échiquiers
    ox,oy=pol(50,51);k.tour('gros',[(1.7,0),(1.75,.1),(1.75,.42),(1.55,.5),(1.5,.4)],ox,oy,0,PIE,CONC,20);k.cyl(ox,oy,1.7,0,.45)
    tr=[(ox,oy,.3),(ox+.1,oy,1.6),(ox-.1,oy+.15,3.0),(ox+.15,oy+.1,4.6)];k.tige('gros',tr,[.42,.3,.24,.14],'#6b4a33',8,ECORCE);k.cyl(ox,oy,.3,.4,4.2)
    for i in range(5): a=i*72+15;k.tige('gros',[(ox,oy,2.6+.25*i),(*pol(1.2,a,ox,oy),3.8+.2*i),(*pol(2.1,a+10,ox,oy),4.7)],[.14,.1,.05],'#6b4a33',5,ECORCE)
    p=L()
    for i,(r,a,z,s) in enumerate(((0,0,5.9,1.7),(1.7,20,5.,1.35),(1.8,95,5.2,1.3),(1.7,165,4.9,1.4),(1.8,235,5.15,1.3),(1.6,305,5.,1.35),(.8,200,6.8,1.1))): p.sph(s,*pol(r,a),z,['#5f7a42','#6f8f4e','#7f9a55'][i%3],CLOTH,sc=(1,1,.72),n=14)
    k.put('gros',p,ox,oy);k.box(ox,oy,1.9,1.9,4.6,6.6,0,2)
    k.dalle(disque(ox,oy,2.7,n=20).difference(disque(ox,oy,2.15,n=20)),.42,.48,WOD,WOOD,cs=WOD,le='petit');k.col_sect(2.15,2.7,0,360,0,.48,fl=2,cx=ox,cy=oy)
    for a in range(0,360,45): k.tige('petit',[(*pol(2.42,a,ox,oy),0),(*pol(2.42,a,ox,oy),.44)],.05,PETD,4)
    for i,a in enumerate((10,130,250)): x_,y_=pol(4.6,a,ox,oy);k.prop('petit','table_ronde',x_,y_,0,a,.9);k.dalle(affinity.rotate(rect(x_-.24,y_-.24,x_+.24,y_+.24),a),.71,.725,CRM,CHECK,le='petit',dessous=False)
    k.put('petit',k.modele('radio'),*pol(2.4,190,ox,oy),.48,100);lampadaire(k,*pol(6.9,231,ox,oy),0,51,5.2,200,1)
    # bras de fer sous parasol
    x_,y_=pol(72,-22);table_bras(k,x_,y_,10);xp,yp=pol(1.25,100,x_,y_);k.cyl(xp,yp,.08,0,3,1);k.tour('gros',[(2.3,2.7),(2.35,2.72),(1.2,3.3),(.1,3.7),(0,3.72)],xp,yp,0,OCR,CLOTH,16);k.tour('gros',[(0,3.55),(2.3,2.7)],xp,yp,0,CRMD,CLOTH,16);k.tige('gros',[(xp,yp,0),(xp,yp,3.7)],.04,STL,5)
    for i in range(3): k.prop('petit','caisse',*pol(3.0,100+i*50,x_,y_),0,i*25,.85)
    # descente de la chaufferie : murets et auvent courbe
    r0,r1,a0,a1=T_CHA
    for r in(r0-.15,r1+.15): w=Voie(arcpts(0,0,r,a0-.4,a1)) if r>r0 else Voie(arcpts(0,0,r,a1,a0-.4));k.mur_v(w,0,1.0,.3,[],[(1.,PIE,CONC)],[(1.,PIE,CONC)],'ext','ext',cb=OCR)
    k.mur_v(Voie([pol(r1+.3,a0-.25),pol(r0-.3,a0-.25)][::-1]),0,1.,.3,[],[(1.,PIE,CONC)],[(1.,PIE,CONC)],'ext','ext',cb=OCR)
    w=Voie(arcpts(0,0,45,a0-.4,a1-5));pr=[(1.7*math.cos(t),2.45+.75*math.sin(t)) for t in np.linspace(0,math.pi,7)];k.balaye(w,pr,PETL,PLATE,'gros');k.balaye(w,[(x,z-.05) for x,z in pr[::-1]],CRMD,METAL,'gros')
    for a in(a0,(a0+a1-5)/2,a1-5.4):
        for r in(r0-.15,r1+.15): k.tige('gros',[(*pol(r,a),1.),(*pol(r+(-.18 if r<45 else .18),a),2.5)],.05,PETD,5)
    k.col_sect(43.3,46.7,a0-.4,a1-5,2.9,3.1);k.applique(*pol(45,a0-.38),2.6,a0-90,60,SOD,1);panneau(k,*pol(43.5,a1-.5),.7,a1+182,.5,.4,YEL,t='!',th=.3)
    # margelle du puits
    px,py=pol(75.5,3.5);k.tour('ext',[(1.55,0),(1.55,.7),(1.6,.72),(1.6,.86),(1.18,.88),(1.18,-.1)],px,py,0,PIE,BRICK,18);k.col_sect(1.2,1.6,0,360,0,.86,cx=px,cy=py);k.tige('petit',[(px-1.4,py,.8),(px-1.4,py,2.5),(px+1.4,py,2.5),(px+1.4,py,.8)],.05,PETD,5);k.tour('petit',[(.13,-.25),(.13,.25)],px,py,2.5,WOD,WOOD,8)
    # grille courbe entre place et cour, trois larges ouvertures
    vg=Voie.arc(0,0,35.2,-27,60);f=lambda a:vg.L*(a+27)/87;tr=[(f(-14),f(-6)),(f(11),f(19)),(f(37),f(45))];iv=[(0,vg.L)]
    for a,b in tr: iv=[w for x,y in iv for w in((x,min(y,a)),(max(x,b),y)) if w[1]-w[0]>.2]
    for a,b in iv:
        w=vg.coupe(a,b);n=round(w.L/.55)
        for z in(.12,1.7,3.3): k.tige('petit',[(*w.P(u),z) for u in w.u],.03,PETD,4)
        for i in range(n+1): p=w.P(w.L*i/n);k.tige('petit',[(*p,0),(*p,3.6)],.05 if i%6==0 else .016,PETD if i%6 else OCR,4 if i%6==0 else 3)
        k.col_mur(w,0,3.4,.08,(),1);[k.tour('gros',[(.3,0),(.3,.3),(.2,.45),(.2,3.7),(.3,3.8),(.3,4.),(0,4.15)],*w.P(u),0,PIE,CONC,12) or k.cyl(*w.P(u),.24,0,4) for u in(0,w.L)]
    # potager et serre en berceau
    for r in(69.5,73,76.5,80):
        for i in range(9):
            a=64.2+i*1.12;x_,y_=pol(r+.95,a);p=L();p.sph(.26,0,0,.12,['#5f8a3e','#7fa04a','#4d7a4a','#a8b05a'][(i+int(r))%4],CLOTH,sc=(1.1,1,.8),n=9);k.put('petit',p,x_,y_,0,i*37)
    w=Voie(arcpts(0,0,84.5,64,73.5));pr=[(1.7*math.cos(t),2.6*math.sin(t)**.8) for t in np.linspace(0,math.pi,9)]
    for u in np.linspace(0,w.L,6): k.tige('petit',[(*w.P(u,o),z) for o,z in pr],.04,CRM,4)
    for o,z in(pr[2],pr[4],pr[6]): k.tige('petit',[(*w.P(u,o),z) for u in np.linspace(0,w.L,5)],.03,CRM,4)
    k.balaye(w,pr,'#7fb0aa',METAL,'verre');k.balaye(w,pr[::-1],'#7fb0aa',METAL,'verre');[k.col_mur(Voie(arcpts(0,0,84.5+o,64,73.5)),0,2.2,.1,(),1) for o in(-1.65,1.65)]
    k.prop('petit','table_pliage',*pol(83.7,68),0,68+90,.9);k.prop('petit','sac',*pol(68.4,63.8),0);k.prop('petit','chariot',*pol(68.6,72),0,70)
    # place : arbres en jardinière, bancs courbes, lampadaires
    for a in(22,68,112,158,202,248,338): k.prop('gros','arbre',*pol(24.5,a),0,a*3,1.25)
    for a in(0,90,180,315):
        for d in(-9,9): x_,y_=pol(20,a+d);k.prop('petit','banc',x_,y_,0,a+d+90)
    for a in range(0,360,45): lampadaire(k,*pol(31.4,a+22.5),0,a+22.5,6.4,280,2)
    for i in range(16):
        a=i*22.5+11.25
        if da(a,270)>8 and da(a,45)>2: lampadaire(k,*pol(97.2,a),0,a,6.8,300,1)
    for a in(-24,40,): lampadaire(k,*pol(68,a),0,a,8,420,2)
    # véhicules de service, barrières, quai
    fourgon(k,*pol(101,300),0,300+90,CRM);fourgon(k,*pol(100.6,82),0,82-90,PETL);fourgon(k,-11.5,-97,0,20,OCRD)
    for x_ in(-5.2,5.2): k.prop('petit','barriere',x_,-99,0,0)
    for r,a,n in((95,262,'caisse'),(95.6,263.2,'caisse'),(94.6,264,'baril'),(104.6,130,'baril_bleu'),(104.8,131,'baril'),(105,215,'caisse'),(94,336,'poubelle'),(60.5,146,'poubelle'),(33,300,'poubelle'),(33,60,'poubelle')): k.prop('petit',n,*pol(r,a),0,a*2)
    for r,a,l_ in((69,143,'BLOC B'),(66,96+9,'RÉFECTOIRE')): pass
    for a,t in((180,'BLOC B'),(90,'RÉFECTOIRE'),(121,'INFIRMERIE'),(314,'ATELIERS'),(15,'COUR'),(237,'BIBLIOTHÈQUE')): k.texte('ext',t,*pol(31.4,a),.012,.95,a+180,CRM,sol=True)
def fourgon(k,x,y,z,a,c):
    """fourgon cellulaire tout en rondeurs"""
    p=L();p.box(5.4,2.1,1.9,-.5,0,.55,c,b=.35);p.box(1.7,2.0,1.15,2.75,0,.5,c,b=.3);p.box(5.5,2.14,.16,-.5,0,1.15,OCR,b=.02);p.box(.1,1.6,.6,2.2,0,1.65,'#24474e',b=.02,rot=(0,-22,0))
    for sx in(-2.1,2.5):
        for sy in(-1,1): p.cyl(.46,.28,sx,sy*.95,.46,DRK,axis='y',n=20,b=.05);p.cyl(.22,.3,sx,sy*.96,.46,STL,axis='y',n=12)
    for i in range(3):
        for sy in(-1,1): p.box(.7,.03,.4,-2.2+i*1.2,sy*1.06,1.6,'#24474e',b=.01)
    p.cyl(.16,.1,.9,0,2.45,RED,n=12,emit=.6)
    for sy in(-.7,.7): p.cyl(.15,.06,3.6,sy,.85,'#ffe9c4',axis='x',n=12,emit=.7)
    k.put('petit',p,x,y,z,a);c_,s=math.cos(math.radians(a)),math.sin(math.radians(a));k.box(x-.5*c_,y-.5*s,2.7,1.05,z,z+2.45,a);k.box(x+2.75*c_,y+2.75*s,.85,1.,z,z+1.6,a)
def table_bras(k,x,y,a):
    """petite table ronde à deux tabourets, pour le bras de fer"""
    p=L();p.cyl(.4,.05,0,0,.71,WOD,WOOD,n=34);p.cyl(.415,.03,0,0,.69,STL,n=34);p.lathe([(.26,0),(.24,.05),(.08,.1),(.06,.69)],c=PETD,n=16)
    for s in(-1,1): p.box(.16,.16,.03,s*.2,s*.1,.76,OCRD,CLOTH,b=0);p.lathe([(.17,0),(.15,.03),(.035,.06),(.035,.4)],s*.62,0,0,PETD,n=14);p.lathe([(.17,.4),(.18,.43),(.15,.46),(0,.46)],s*.62,0,0,OCR,CLOTH,n=16)
    k.put('petit',p,x,y,0,a);k.cyl(x,y,.24,0,.76,2)
def eclairage(k):
    """rempart la nuit : réglettes sodium au pied du mur (deux faces) et veilleuses au ras du chemin de ronde"""
    k.flou=1.6;k.MORC=dict(ext=4,int=1,gros=2,petit=4,verre=1)
    def reglette(x,y,z,a,lar,c,e,d,lot='petit'):
        p=L();lar<.7 or p.box(lar,.12,.16,0,-.06,0,PETD,b=0);p.box(lar-.1,.04,.09,0,-.13 if lar>.7 else -.02,.03,c,b=0,emit=1);k.put(lot,p,x,y,z,a+90);q=pol(d,a);k.lampe(x+q[0],y+q[1],z+.08,e,c,1,.12)
    for i in range(8):
        for a in(45*i,45*i+22.5-7,45*i+22.5+7):
            if da(a,270)>9 and da(a,45)>3 and da(a,205.5)>2: reglette(*pol(RW-1.5,a),5.4,a+180,.9,SOD,230,.7)
            if da(a,270)>9 and da(a,45)>3 and a!=45*i+22.5-7: reglette(*pol(RW+1.5,a),5.4,a,.9,SOD,230,.7)
    for i in range(24):
        a=i*15+7.5
        if da(a,270)>6 and min(da(a,m) for m in MIR)>4: reglette(*pol(RW+1.2,a),ZW+.55,a+180,.6,SOD,60,.35)
def ents(k):
    k.zone('cour','La grande cour',36,-50,97,82,-.5,40,0,'a_yard');k.zone('place','La place de l\'Œil',-29,-29,29,29,-.5,60,0,'a_rotunda');k.zone('enceinte','La Pupille',-112,-116,112,112,-.5,80,0,'a_yard');k.zone('porte_sud','La porte sud',-13,-116,13,-104,-.5,14,0,'a_yard')
    S=[(62,3,95),(62,12,250),(60,8,20),(65,6,190),(58.5,10,300),(79,-15.5,120),(78.6,-9.5,300),(90.4,-12.2,180),(84,-17.3,90),(50,41.8,60),(44.2,49,20),(42.6,54.5,350),(57.8,49,230),(88,4,188),(88,9,188),(88,14,190),(40,0,0),(41,-22,30),(55,-24,10),(78,23,200),(72,33,220),(60,35,250),(48,12,90),(86,28,180)]
    for r,a,d in S: k.spot('cour',*pol(r,a),0,a=d)
    x_,y_=pol(72,-22);k.spot('bras_de_fer',*pol(.62,190,x_,y_),0,vers=(x_,y_),id='bras_de_fer_louis',tabouret=.46);k.spot('bras_de_fer',*pol(.62,10,x_,y_),0,vers=(x_,y_),id='bras_de_fer_joueur',tabouret=.46)
    k.ent('eclat',*pol(RW,300),ZW+1.2,id='ec_ronde');mx,my=pol(84,-13);[k.spot('traction',*pol(.6,a+90,*pol(r,a,mx,my)),0,a=a,id='traction_%d'%(i+1),barre=2.45) for i,(r,a) in enumerate(((5.2,90),(5.1,205)))]
    for r,a,d in((38,15,0),(87,-3.5,180),(94,45,225),(30.5,0,0),(56,-26.5,60)): k.spot('garde',*pol(r,a),0,a=d)
    c=lambda r,L_,z=0:[[round(pol(r,a)[0],2),z,round(-pol(r,a)[1],2)] for a in L_]
    k.ent('patrouille',*pol(103.8,0),0,id='ronde_route',pts=c(103.8,range(0,360,15)),boucle=1);k.ent('patrouille',*pol(17,0),0,id='ronde_place',pts=c(17,range(0,360,30)),boucle=1);k.ent('patrouille',*pol(RW-.6,290),ZW,id='ronde_mur_est',pts=[p for a in range(284,403,7) for p in c(RW-.6,[a],ZW) if min(da(a,m) for m in MIR)>3],boucle=0);k.ent('patrouille',*pol(RW-.6,60),ZW,id='ronde_mur_nord',pts=[p for a in range(48,172,7) for p in c(RW-.6,[a],ZW) if min(da(a,m) for m in MIR)>3],boucle=0);k.ent('patrouille',*pol(RW-.6,250),ZW,id='ronde_mur_ouest',pts=[p for a in range(172,257,7) for p in c(RW-.6,[a],ZW) if min(da(a,m) for m in MIR)>3],boucle=0);k.ent('patrouille',*pol(42,-10),0,id='ronde_cour',pts=c(42,(-24,-10,4))+c(54,(-14,-22))+c(78,(-6,12,24))+c(94,(30,40))+c(66,(40,24)),boucle=1)
    for r,a,z,d in((107.8,42,5.4,210),(107.8,275.5+6,5.6,120),(35.2,-27,4.4,40),(35.2,60,4.4,-60),(97.2,146.25,6.6,250)): k.ent('camera',*pol(r,a),z,k.cap(*pol(1,d)),id='cam_cour_%d'%(a%360))
    k.ent('eclat',*pol(75.5,3.5),3.,id='ec_puits');k.ent('eclat',7.6,-110,14.4,id='ec_porte');k.ent('eclat',*pol(RW,112.5),16.6,id='ec_mirador')
    pass
    for t,L_ in(('caisse',((94.6,266),(95.8,298),(86,-20),(39,-25),(94.6,75),(95.5,120),(63,146.2))),('baril',((95,268),(94.8,301),(96,60),(37.6,57),(80,30)))):
        for r,a in L_: k.ent(t,*pol(r,a),0)
