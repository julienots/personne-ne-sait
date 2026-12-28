"""Bloc cellulaire : couronne à bouts ronds, 3 niveaux, atrium sous verrière, 60 cellules."""
from commun import *
from sous_sol import *
NIV=[0,4.,8.];TOIT=12.;EP=.3
SO=62/16;SI=62/12
PASS=(0,8,15);CEL_O=[i for i in range(16) if i not in PASS];CEL_I=[1,2,3,4,7,8,9]
ao=lambda i:BA0+SO*(i+.5)
ai=lambda i:BA0+SI*(i+.5)
def fsec(c,r0,r1,f0,f1): a,b=phi(c,f0),phi(c,f1);C=(C1,C2)[c-1];return secteur(r0,r1,min(a,b),max(a,b),*C)
def farc(c,r,f0,f1): C=(C1,C2)[c-1];return arcpts(*C,r,phi(c,f0),phi(c,f1))
def pf(c,r,f): C=(C1,C2)[c-1];return pol(r,phi(c,f),*C)
RM=8.05                        # rayon des volées
def construire():
    k=K('prison_bloc');v=Voie.poly(bloc_poly(.25));ex=[(4.,PIE,CONC)]
    U=lambda a,r:v.proche(*pol(r,a))
    noms={0:[],1:[],2:[]}
    # ---------- murs de façade par niveau
    for n,z in enumerate(NIV):
        o=[]
        for i in range(16):
            u=U(ao(i),BR+BL-.25)
            if i in PASS: w=O(u,2.6,0,3.1,'porte',OCR) if n==0 else O(u,2.4,.5,3.1,'plein',OCR)
            else: w=O(u,1.25,1.55,2.95,'coins',PETL,barre=1)
            o.append(w)
            if i in PASS and n==0: k.porte('bloc_mur_%d'%i,v,w,z,'libre')
            if i not in PASS and i in(5,12) and n==1: w['barre']=0;k.ent('fenetre',*v.P(u),z+1.55,v_yaw(v,u),id='fen_o%d'%i,w=1.25,h=1.4)
        for i in range(12):
            u=U(ai(i),BR-BL+.25)
            if i in(5,6): continue
            w=O(u,1.25,1.55,2.95,'coins',PETL,barre=1)
            if i==11 and n==0: w=O(u,2.2,0,2.9,'porte',OCR);k.porte('bloc_cour_11',v,w,z,'badge')
            if i==0: w=O(u,1.6,2.2,3.1,'coins',PETL,verre=1)
            o.append(w)
        u=U(180,BR-BL+.25);w=O(u,4.6,0,3.55,'cintre',OCR) if n==0 else O(u,5.,.35,3.2,'coins',OCR,verre=1);o.append(w)
        if n==0: k.porte('bloc_principale',v,w,0,'libre')
        for c in(1,2):
            for f in ((77,172) if n==0 else ()):
                w=O(v.proche(*pf(c,BL-.25,f)),2.2,0,2.9,'porte',OCR);o.append(w);k.porte('bloc_bout%d_%d'%(c,f),v,w,0,'libre')
            for f in (20,46,108,134) if n==0 else (18,42,77,108,142,166):
                o.append(O(v.proche(*pf(c,BL-.25,f)),1.7,1.2 if n else 1.6,3.2,'plein',PETL,verre=0 if (n,f) in((1,77),(2,142)) else 1))
        dn=(.22,.24) if n else (0,0)
        k.mur_v(v,z,z+4,.5,o,ext(4.) if n==0 else ex,inte(4.,['#2f5c5b','#7d4a2c','#2b4a58'][n],'#a9b8a8',[OCR,CRMD,YEL][n]),haut=False)
        if n: k.balaye(v,[(.24,z-.16),(.36,z-.1),(.36,z+.06),(.24,z+.12)],PETL,CONC,'ext')
    corniche(k,v,TOIT+.05);
    us=[U(BA0+SO*i,BR+BL) for i in range(0,17)]+[U(BA0+SI*i,BR-BL) for i in range(0,13) if i!=6]+[v.proche(*pf(c,BL,f)) for c in(1,2) for f in(32,60,92,122,155)];pilastres(k,v,us,0,TOIT-.4,.24,CRMD,.2)
    u6=U(180,BR-BL);k.balaye(v.coupe(u6-3.3,u6+3.3),[(.2,3.75),(1.5,3.95),(1.55,4.12),(.2,4.2)],OCR,METAL,'ext',bouts=True);enseigne_toit(k)
    for c in(1,2):   # bandes ocre et grand chiffre sur les bouts
        u=v.proche(*pf(c,BL,60));k.enseigne(v,1,.5,'B%d'%c,u,6.3,2.2,OCR,'ext',off=.02)
    # ---------- planchers
    vide=unary_union([secteur(BR-3.9,BR+3.9,BA0-.1,BA1+.1),disque(*C1,3.9),disque(*C2,3.9)]);inn=bloc_poly(.3)
    pont=secteur(BR-4,BR+4,178.3,181.7);T0=trous_poly()
    dec=[(secteur(BR-.12,BR+.12,BA0,BA1),OCR,CONC),(unary_union([disque(*C1,2.2),disque(*C2,2.2)]),OCRD,CHECK),(unary_union([secteur(BR-3.6,BR+3.6,BA0,BA1),disque(*C1,3.6),disque(*C2,3.6)]),'#a3aa98',CHECK),(unary_union([secteur(BR+6.6,BR+BL,ao(i)-SO/2,ao(i)+SO/2) for i in CEL_O]),'#5d706c',CONC),(unary_union([secteur(BR-BL,BR-6.6,ai(i)-SI/2,ai(i)+SI/2) for i in CEL_I]),'#5d706c',CONC),(secteur(BR-BL,BR-6.6,BA0,BA0+SI),'#9db4ae',WTILE)]
    k.dalle(inn.difference(T0),-.02,0,'#7d8f86',CONC,le='int',dec=dec,chant=False,dessous=False)
    for n in(1,2):
        z=NIV[n];p=inn.difference(vide).difference(unary_union([fsec(c,6.5,12,0,180) for c in(1,2)]))
        add=[pont]+[fsec(c,6.4,11.45,*((69,85) if n==1 else (134,150))) for c in(1,2)]
        if n==2: add+=[fsec(c,6.4,11.45,3,20) for c in(1,2)]
        p=unary_union([p,*add]).intersection(inn).simplify(.004)
        dec=[(pont,'#6f827c',PLATE),(unary_union([secteur(BR+6.6,BR+BL,ao(i)-SO/2,ao(i)+SO/2) for i in CEL_O]+[secteur(BR-BL,BR-6.6,ai(i)-SI/2,ai(i)+SI/2) for i in CEL_I]),['','#6f6a5c','#5b6f74'][n],CONC),(secteur(BR-BL,BR-6.6,ai(5)-SI/2,ai(6)+SI/2),'#8a5a3a',WOOD),(secteur(BR-BL,BR-6.6,BA0,BA0+SI),'#9db4ae',WTILE)]
        k.dalle(p,z-EP,z,'#72857f',PLATE,'#8c9a90',CONC,OCR if n==1 else PETL,'int',dec=dec)
        for a,b in((BR-BL,BR-3.9),(BR+3.9,BR+BL)): k.col_sect(a+.1,b-.1 if b>BR else b,BA0,BA1,z-EP,z)
        k.col_sect(BR-4,BR+4,178.3,181.7,z-EP,z)
        for c,C in((1,C1),(2,C2)):
            q=lambda r0,r1,f0,f1:k.col_sect(r0,r1,min(phi(c,f0),phi(c,f1)),max(phi(c,f0),phi(c,f1)),z-EP,z,cx=C[0],cy=C[1])
            q(3.9,6.5,0,180);q(6.4,11.4,*((69,85) if n==1 else (134,150)));
            if n==2: q(6.4,11.4,3,20)
        # garde-corps des coursives
        for o,s in((-3.82,1),(3.82,1)):
            w=Voie.arc(0,0,BR+o,BA0,BA1);m=w.L/2;hp=(BR+o)*math.radians(1.7);k.garde(w,0,z,1.08,[(m-hp,m+hp)],c=PETL,main=OCR,pas=2.4,plaque=None)
        for a in(178.4,181.6): k.garde(Voie([pol(BR-3.82,a),pol(BR+3.82,a)]),0,z,1.08,pas=2.5)
        for c in(1,2):
            k.garde(Voie(farc(c,3.82,0,180)),0,z,1.08,pas=2.4)
            w=Voie(farc(c,6.42,0,180));L_=w.L;fu=lambda f:L_*f/180
            t=[(fu(69),fu(85))] if n==1 else [(fu(134),fu(150)),(fu(3),fu(20))]
            k.garde(w,0,z,1.08,t,pas=2.4)
            for f in ((85.,) if 0 else ()): pass
            for f0,f1,r0,r1 in (((69.2,69.2,9.35,11.3),(84.8,84.8,9.35,11.3)) if n==1 else ((134.2,134.2,9.35,11.3),(149.8,149.8,6.5,11.3),(3.2,3.2,6.5,11.3),(19.8,19.8,9.35,11.3))): k.garde(Voie([pf(c,r0,f0),pf(c,r1,f1)]),0,z,1.08,pas=2.)
    # ---------- volées et trous
    for c in(1,2):
        for z0,f0,f1 in((0,20,69),(4,85,134),(8,20,69)):
            w=Voie(farc(c,RM,f0,f1));k.escalier(w,-1.15,1.15,z0,z0+4,'int','#7a8d86',PLATE,OCR,cs=PETD)
            Z=lambda u,z0=z0,L_=w.L:z0+4*u/L_
            for o in((-1.1,1.1)): k.garde(w,o,Z,1.05,lot='petit',pas=2.0)
        t=T_C;w=Voie(farc(c,6.8,85,162));k.garde(w,0,0,1.05,pas=2.);w=Voie(farc(c,9.3,85,162));k.garde(w,0,0,1.05,pas=2.);k.garde(Voie([pf(c,6.8,161.8 if c else 0),pf(c,9.3,161.8)]),0,0,1.05,pas=2.5)
        q=pf(c,9.9,70)
    # ---------- toit
    hut={c:fsec(c,6.85,9.25,27,69.5) for c in(1,2)};tp=bloc_poly(.12).difference(vide).difference(unary_union(list(hut.values())))
    k.dalle(tp,TOIT-EP,TOIT,'#6d7a74',CONC,'#9aa79b',CONC,PIE,'ext','int',dec=[(secteur(BR+6.3,BR+6.9,BA0,BA1),'#8a968c',CONC),(secteur(BR-6.9,BR-6.3,BA0,BA1),'#8a968c',CONC),*[(secteur(BR+4.3,BR+11,a,a+.35),'#59665f',CONC) for a in range(152,211,6)]])
    for a,b in((BR-BL,BR-3.9),(BR+3.9,BR+BL)): k.col_sect(a,b,BA0,BA1,TOIT-EP,TOIT)
    for c,C in((1,C1),(2,C2)):
        fa,fb=phi(c,27),phi(c,69.5);k.col_sect(3.9,BL,min(phi(c,0),phi(c,180)),max(phi(c,0),phi(c,180)),TOIT-EP,TOIT,[(6.85,9.25,min(fa,fb),max(fa,fb))],cx=C[0],cy=C[1])
    um=U(180,BR-BL);acrotere(k,v,TOIT,trous=[(um-1.7,um+1.7)])
    ve=Voie.arc(0,0,BR,BA0,BA1);verriere(k,ve,-3.95,3.95,TOIT+.35,2.7)
    for o in(-3.95,3.95): k.balaye(ve if o>0 else Voie(arcpts(0,0,BR,BA1,BA0),0),[(3.95+.12,TOIT),(3.95+.12,TOIT+.3),(3.95,TOIT+.42),(3.95-.14,TOIT+.42),(3.95-.14,TOIT-EP)],CRMD,CONC,'ext');k.col_mur(Voie.arc(0,0,BR+o,BA0,BA1),TOIT-EP,TOIT+.4,.25)
    for c,C in((1,C1),(2,C2)):
        w=Voie(farc(c,3.95,0,180));s=1 if c==2 else 1
        a0,a1=sorted((phi(c,0),phi(c,180)));w=Voie(arcpts(*C,3.95,a0,a1));k.balaye(w,[(.12,TOIT),(.12,TOIT+.3),(0,TOIT+.42),(-.14,TOIT+.42)],CRMD,CONC,'ext');k.balaye(w,[(-.14,TOIT+.42),(-.14,TOIT-EP)],CRMD,CONC,'int');k.col_mur(w,TOIT-EP,TOIT+.4,.25)
        pr=[(3.95*math.cos(t),TOIT+.35+2.7*math.sin(t)**.75) for t in np.linspace(0,math.pi/2,4)];k.tour('verre',pr,*C,0,'#7fb0aa',METAL,12,a0,a1);k.tour('verre',pr[::-1],*C,0,'#7fb0aa',METAL,12,a0,a1)
        for i in range(0,13,2):
            a=a0+15*i;k.tige('ext',[(*pol(r,a,*C),z) for r,z in pr],.06,PETD,5)
        for r,z in pr[:-1]: k.tige('ext',[(*pol(r,a,*C),z) for a in np.linspace(a0,a1,13)],.05,PETD,4)
        for i in range(8):
            a=a0+22.5*(i+.5)
            for (r0,z0),(r1,z1) in zip(pr,pr[1:]): k.rampe(*pol(r0,a,*C),*pol(max(r1,.05),a,*C),2*r0*math.tan(math.radians(11.25))+.05,z0,z1,1)
        # cabanon d'escalier courbe
        w=[Voie(farc(c,6.72,26,70)),Voie(farc(c,9.38,26,70))]
        for q in w: k.mur_v(q,TOIT,TOIT+2.75,.22,[],[(2.75,OCRD,PEEL)],[(2.75,OCRD,PEEL)],haut=False)
        k.mur_v(Voie([pf(c,6.6,26),pf(c,9.5,26)]),TOIT,TOIT+2.75,.22,[],[(2.75,OCRD,PEEL)],[(2.75,OCRD,PEEL)],haut=False)
        k.dalle(fsec(c,6.4,9.7,24.5,72.5),TOIT+2.75,TOIT+2.95,PETD,PLATE,CRMD,CONC,OCR,'ext','int');k.col_sect(6.4,9.7,*sorted((phi(c,24.5),phi(c,72.5))),TOIT+2.75,TOIT+2.95,cx=C[0],cy=C[1])
        x,y=pf(c,RM,60);k.applique(*pf(c,9.27,60),TOIT+2.2,phi(c,60)+180,45);k.ent('porte',*pf(c,RM,70.5),TOIT,k.cap(*[(q-p) for p,q in zip(pf(c,RM,70),pf(c,RM,72))]),id='bloc_toit%d'%c,w=2.4,h=2.7,type='libre')
    # ---------- cloisons et façades de cellules
    inL=[inte(3.7,'#2f5c5b','#a9b8a8'),inte(3.7,'#7d4a2c','#b5b19a',CRMD),inte(3.7,'#2b4a58','#a3b2b0',YEL)]
    num=0
    for n,z in enumerate(NIV):
        st=inL[n];zt=z+3.7
        ci=[(2.95,['#a9b8a8','#b5b19a','#a3b2b0'][n],PEEL),(3.7,'#8c9a90',CONC)]
        for r0,r1,N,S,cel,al in((BR+6.6,BR+BL-.5,16,SO,CEL_O,ao),(BR-BL+.5,BR-6.6,12,SI,CEL_I,ai)):
            ext_=r0>BR;rf=r0 if ext_ else r1
            for i in range(N+1):
                l=i-1 in cel;r=i in cel
                if not(l or r) and not(i in(1,) and not ext_): continue
                a=BA0+S*i;q=Voie([pol(r0,a),pol(r1,a)]);k.mur_v(q,z,zt,.18,[],ci,ci,'int','int',haut=False)
            wf=Voie.arc(0,0,rf,BA0,BA1);o=[];iv=[]
            for i in cel:
                u=wf.L*(i+.5)/N;d=O(u+(-.42 if ext_ else .42),1.6,0,2.65,'porte',PETD,c2=PETD);w=O(u+(1.0 if ext_ else -1.0),.62,1.05,2.45,'coins',None,barre=1);o+=[d,w];iv.append((wf.L*i/N,wf.L*(i+1)/N))
            # douches et poste
            segs=[]
            for a,b in iv:
                if segs and abs(segs[-1][1]-a)<1e-3: segs[-1][1]=b
                else: segs.append([a,b])
            for a,b in segs:
                q=wf.coupe(a-.09,b+.09);oo=[dict(x,u=x['u']-a+.09) for x in o if a<x['u']<b];e_,i_=(ci,st) if ext_ else (st,ci);k.mur_v(q,z,zt,.2,oo,e_,i_,'int','int',haut=False)
            for i in cel:
                num=NUM[(n,ext_,i)];a=al(i);cellule(k,z,ext_,a,num,wf,i,N)
    # ---------- pièces du rang intérieur
    for n,z in enumerate(NIV):
        a=ai(0)            # douches (ouvertes)
        for d in(-1.4,0,1.4): q=pol(BR-BL+.62,a+d);k.tige('petit',[(*q,z+2.3),(*pol(BR-BL+.95,a+d),z+2.35)],.02,STL,4);k.tour('petit',[(.12,-.04),(.02,.03)],*pol(BR-BL+.95,a+d),z+2.33,STL,METAL,8);k.tour('int',[(.16,0),(0,.004)][::1],*pol(BR-BL+1.,a+d),z+.004,DRK,METAL,8)
        k.prop('petit','banc',*pol(BR-7.4,a-.6),z,a-90);k.neon(*pol(BR-9.2,a),z+3.7,a+90,42)
        a=ai(10)           # poste de garde de niveau
        k.prop('petit','console',*pol(BR-BL+1.1,a),z,a+90);k.prop('petit','casier',*pol(BR-BL+.95,a-2.),z,a+90);k.prop('petit','fauteuil',*pol(BR-BL+2.2,a),z,a-90);k.neon(*pol(BR-9.2,a),z+3.7,a+90,46);k.spot('garde',*pol(BR-7.3,a),z,a=a)
        w=Voie.arc(0,0,BR-6.6,a-SI/2,a+SI/2);k.mur_v(w,z,z+1.0,.16,[O(w.L*.75,1.5,0,1.0,'rect',None)],[(1.,PETD,PEEL)],[(1.,PETD,PEEL)],'int','int',cb=OCR)
        if n: 
            for a,p in((ai(5),'table_ronde'),(ai(6)+.3,'rayon' if n==2 else 'table_ronde')):
                if p=='rayon': k.prop('petit',p,*pol(BR-9,ai(6)+SI/2-.55),z,ai(6)+SI/2+180);k.prop('petit','fauteuil',*pol(BR-9.4,ai(6)-.4),z,200)
                else: k.prop('petit',p,*pol(BR-9.2,a),z,20)
            k.prop('petit','banc',*pol(BR-BL+1.1,180),z,90+180);k.suspension(*pol(BR-9.2,ai(5)),z+3.7,60,SOD,.9);k.neon(*pol(BR-9.2,ai(6)),z+3.7,ai(6)+90,45)
            for i in PASS: k.prop('petit','banc',*pol(BR+8.2,ao(i)+1.3),z,ao(i)+180) ;k.neon(*pol(BR+9,ao(i)),z+3.7,ao(i),40);k.prop('petit','arbre' if i==8 and n==1 else 'poubelle',*pol(BR+10.3,ao(i)-(0 if i==8 and n==1 else 1.2)),z)
        else:
            for i in PASS: k.neon(*pol(BR+9,ao(i)),3.7,ao(i),45);k.applique(*pol(BR+BL+.05,ao(i)),3.75,ao(i),150,SOD,1,g=1.4)
    # ---------- rez-de-chaussée de l'atrium : vie
    k.tour('petit',[(1.9,0),(1.9,1.0),(1.98,1.02),(1.98,1.1),(1.86,1.12)],*pol(BR,176.2),0,PETD,PEEL,20,20,340+0);k.tour('petit',[(1.86,1.1),(1.7,1.12),(1.7,0)],*pol(BR,176.2),0,PETL,METAL,20,20,340)
    cx,cy=pol(BR,176.2)
    for a in range(20,341,40): k.tige('petit',[(*pol(1.86,a,cx,cy),1.1),(*pol(1.86,a,cx,cy),2.6)],.03,PETD,4)
    k.tour('petit',[(2.2,2.6),(2.2,2.72),(.5,3.15),(0,3.2)],cx,cy,0,OCR,METAL,20);k.tour('petit',[(0,2.6),(2.2,2.6)],cx,cy,0,CRMD,METAL,20);k.col_sect(1.68,1.95,20,340,0,1.1,cx=cx,cy=cy,fl=2);k.tour('verre',[(1.86,1.1),(1.86,2.6)],cx,cy,0,'#7fb0aa',METAL,20,20,340)
    k.box(cx,cy,1.9,1.9,2.6,2.9,0,0);k.prop('petit','console',cx-1.15,cy,0,-90,.8,solide=False);k.lampe(cx,cy,2.3,60,NEO);k.spot('garde',cx+.4,cy,0,a=180)
    for a,n,d in((158,'table_ronde',0),(163.5,'table_ronde',1.2),(170,'table_ronde',-1),(187,'table_ronde',1),(192.5,'table_ronde',-1.1),(198,'table_ronde',.8)): k.prop('petit',n,*pol(BR+d,a),0,a*3)
    # table de ping-pong
    x,y=pol(BR,204);p=L();p.box(2.74,1.52,.05,0,0,.74,PETL,b=.01);p.box(2.7,.03,.006,0,0,.79,CRM,b=0);p.box(.03,1.7,.16,0,0,.79,CRM,CLOTH,b=0)
    for a in(-1,1): p.box(.1,1.2,.74,a*.95,0,0,PETD,b=0)
    k.put('petit',p,x,y,0,204+90);k.box(x,y,1.37,.76,0,.8,204+90,2);k.prop('petit','distributeur',*pol(BR-6.0,182+SI*1.8),0,190+90)
    k.prop('petit','horloge',*pol(BR-6.5,ai(4)+2.5),1.6,ai(4)+2.5+90)
    for a in(153,207): k.prop('petit','banc',*pol(BR-3.1,a),0,a+90);k.prop('petit','poubelle',*pol(BR-3,a+2.5),0)
    for i in PASS:
        if i!=8: k.prop('petit','extincteur',*pol(BR+6.7,ao(i)+(SO/2 if i==0 else -SO/2)),0,ao(i)+(-90 if 0 else 90)) if 0 else None
    # ---------- lampes de l'atrium et des coursives
    for a in(153,162,171,189,198,207): x,y=pol(BR,a);k.suspension(x,y,TOIT+2.6,330,SOD,3.6,g=1.8)
    for c,C in((1,C1),(2,C2)): k.suspension(*C,TOIT+2.4,300,SOD,3.4,g=1.8);[k.applique(*pf(c,11.18,f),2.95 if z==0 else z+3.0,phi(c,f)+180,55 if z else 70) for z,f in((0,60),(0,150),(4,60),(4,122),(8,92),(8,30))]
    for n,z in enumerate(NIV):
        for i in range(0,16,2 if n else 3): a=BA0+SO*(i+1);k.neon(*pol(BR+5.3,a),z+3.7,a+90,34 if i%4 else 26,NEO)
        for i in(1.5,4,8,10.5): a=BA0+SI*i;k.neon(*pol(BR-5.3,a),z+3.7,a+90,34)
    # grande fresque : l'Œil peint par les détenus au bout nord, devise au bout sud
    vi=Voie(arcpts(*C1,11.2,-31,149));um=vi.L*(1-104/180);z=7.
    el=lambda rx,rz,q=26:Polygon([(um+rx*math.cos(t),z+rz*math.sin(t)) for t in np.linspace(0,2*math.pi,q)[:-1]]);am=Polygon([(um-5+10*i/16,z+2.3*math.sin(math.pi*i/16)) for i in range(17)]+[(um+5-10*i/16,z-2.0*math.sin(math.pi*i/16)) for i in range(1,16)])
    for p_,c_,o_ in((am.buffer(.22),PETD,.012),(am,CRM,.02),(el(1.9,1.9).intersection(am),OCR,.028),(el(1.0,1.0),PETD,.036),(el(.32,.32).buffer(0),SOD,.044)): pass
    # (la fresque passe derrière les volées : peinte sur le mur de l'atrium, au-dessus de la porte principale)
    # ---------- toiture : gaines, réservoirs, linge, antennes, ligne de course
    for a0,a1 in((152,170),(188,206)): gaine(k,arcpts(0,0,BR+9.3,a0,a1),TOIT+.12,1.1,.75)
    for a0,a1 in((153,168),(196,208)): gaine(k,arcpts(0,0,BR-9.2,a0,a1),TOIT+.12,.8,.6,PETL)
    for a in(174,186): reservoir(k,*pol(BR+8.2,a),TOIT,1.7,2.6)
    for a in(160,199): gaine(k,[pol(BR+4.6,a),pol(BR+9.3,a)],TOIT+.12,.7,.55)
    for a in(171,190,193): edicule(k,*pol(BR-8,a),TOIT)
    for a,b,s in((153,158,3),(160.5,166,8)): linge(k,*pol(BR+6.4,a),*pol(BR+6.4,b),TOIT,seed=s)
    antenne(k,*pol(BR-10.4,186),TOIT,6);antenne(k,*pol(BR+10.4,180),TOIT,4.5)
    k.prop('petit','caisse',*pol(BR+6.4,196),TOIT,30);k.prop('petit','fauteuil',*pol(BR+10,191),TOIT,120);k.prop('petit','fauteuil',*pol(BR+10,192.6),TOIT,80);k.prop('petit','caisse',*pol(BR+8.9,191.8),TOIT,10,.7)
    for a in(155,205): x,y=pol(BR-BL+.0,a);k.applique(*pol(BR-BL-.02,a),9.2,a+180,170,SOD,1,'gros',1.8)
    for a in(158,178,200): k.applique(*pol(BR+BL+.02,a+1.9),6.6,a+1.9,170,SOD,1,'gros',1.8)
    # ---------- entités
    lim=[pol(r,a) for r in(36,59) for a in range(136,226,6)];xs=[p[0] for p in lim];ys=[p[1] for p in lim]
    for n,z in enumerate(NIV): [k.zone_sect('bloc_%d'%n,['Rez-de-chaussée du bloc B','Premier étage','Deuxième étage'][n],BR-BL+.3,BR+BL-.3,b0,b1,z-.4 if n else -.5,z+3.8 if n<2 else 11.8,1,'a_cells',8) for b0,b1 in((BA0-11,BA1+11),)]
    for n,z in enumerate(NIV):
        r=BR+5.2;P_=[[round(pol(r,a)[0],2),z,round(-pol(r,a)[1],2)] for a in range(150,211,10)]+[[round(pol(BR-5.2,a)[0],2),z,round(-pol(BR-5.2,a)[1],2)] for a in range(210,149,-10)];k.ent('patrouille',P_[0][0],-P_[0][2],z,id='ronde_bloc_%d'%n,pts=P_,boucle=1)
    k.spot('garde',*pol(BR-9,180),0,a=0,id='garde_porte_bloc');k.spot('garde',*pf(1,8,77),4,a=150);k.spot('garde',*pf(2,8,142),8,a=210)
    k.ent('eclat',*pol(52,160),13.3,id='ec_antenne');k.spot('reveil',*pol(38.6,ai(4)+.2),8,a=ai(4),id='reveil_417')
    for i,(a,r,z) in enumerate(((150,BR+3.7,7.4),(210,BR-3.7,7.4),(178,BR+3.7,3.4),(182,BR-3.7,11.2))): k.ent('camera',*pol(r,a),z,k.cap(*pol(1,180 if a<170 or a>190 else a+90)) if 0 else k.cap(pol(BR,180)[0]-pol(r,a)[0],pol(BR,180)[1]-pol(r,a)[1]) if i<2 else k.cap(*pol(1,a+90)),id='cam_bloc%d'%i)
    k.ent('eclat',*pol(BR,180),TOIT+3.6,id='ec_verriere');k.ent('eclat',*pol(BR+8.2,186),TOIT+4.5,id='ec_reservoir')
    k.ent('carnet',*pol(37.0,ai(4)-1.2),8.8,id='carnet_417')
    for t,L_ in(('caisse',((165,BR+10.2,0+0),(182.6,BR+7.6,4),(BA0+2,BR+9.4,0))),('baril',((BA1-2,BR+9.8,0),(205,BR-3,0)))):
        for a,r,z in L_:
            if t=='caisse' and a==165: continue
            k.ent(t,*pol(r,a),z)
    return k
def v_yaw(v,u): n=v.N(u);return round(math.degrees(math.atan2(n[0],-n[1])),1)
NUM={}
for n in range(3):
    c=1
    for i in CEL_O: NUM[(n,True,i)]=(n+2)*100+c;c+=1
    for i in CEL_I: NUM[(n,False,i)]=(n+2)*100+c;c+=1
def cellule(k,z,dehors,a,num,wf,i,N):
    """meuble une cellule ; repère local : t = latéral (sens des angles), d = profondeur depuis la porte"""
    rn=random.Random(num);rf=BR+6.6 if dehors else BR-6.6;s=1 if dehors else -1
    def p(t,d): r=rf+s*d;return pol(r,a+math.degrees(t/r))
    m=1 if dehors else -1      # côté du lit (opposé à la porte)
    L4=num==417
    x,y=p(m*1.12,3.35);k.put('petit',k.modele('lit_c'),x,y,z,a+(180 if dehors else 0));k.put('petit',k.modele('couv_a' if L4 else rn.choice(('couv_a','couv_b','couv_c'))),x,y,z,a+(180 if dehors else 0));k.box(x,y,1.,.45,z,z+.6,a,2)
    q=p(-m*1.28,.75) if 0 else p(-m*1.25,4.05);k.put('petit',k.modele('wc_c'),*q,z,a+(-90 if dehors else 90));k.cyl(*q,.28,z,z+.5,2)
    q=p(-m*1.42,3.05);k.put('petit',k.modele('lav_c'),*q,z,a+(0 if m*1<0 else 180)+(0));k.cyl(*q,.2,z,z+.9,2)
    q=p(m*1.58,1.15)
    if rn.random()<.6 or L4: q=p(m*1.3,1.35);k.put('petit',k.modele('tab_c'),*q,z,a+(0 if m<0 else 180)+(180 if 0 else 0) if 0 else a+(180 if m<0 else 0));k.box(*q,.45,.25,z,z+.78,a,2)
    q=p(m*1.62,2.9);k.put('petit',k.modele('etag_c'),*q,z+1.55,a+(180 if m<0 else 0))
    if rn.random()<.3: k.put('petit',k.modele('radio'),*p(m*1.35,1.3),z+.78,a+90)
    # affiches, dessins, calendrier de traits
    fa=a+(-90 if m>0 else 90);cs=(CRM,OCR,PETL,'#8b9d7a',RED,YEL)
    for j in range(9 if L4 else rn.randint(1,4)):
        d=1.9+rn.random()*2.2 if not L4 else 1.5+(j%5)*.62;h=1.5+rn.random()*.7 if not L4 else 1.35+(j//5)*.62+(j%2)*.12
        w,hh=(rn.uniform(.25,.5),rn.uniform(.3,.6)) if not L4 else (.36,.44);X,Y=p(m*(1.655 if dehors else 1.6),d) if 0 else p(m*(wf.L*0+rad_l(rf+s*d,N)/2-.095),d)
        panneau(k,X,Y,z+h+.3,fa,w,hh,CRM if L4 else rn.choice(cs),ep=.012)
        if L4:   # petits yeux et montagnes au fusain
            tx,ty=pol(1,fa);px,py=X+tx*.02,Y+ty*.02;ux,uy=-ty,tx
            if j%2: P_=[(-.13,-.1),(-.03,.1),(.03,.0),(.08,.07),(.14,-.1)]
            else: P_=[(.13*math.cos(t),.07*math.sin(t)) for t in np.linspace(0,2*math.pi,9)[:-1]]
            k.tige('petit',[(px+ux*b,py+uy*b,z+h+.3+c_) for b,c_ in P_],.009,DRK if j%3 else OCR,3,ferme=not j%2)
            if j%2==0: k.tour('petit',[(0,.0),(.03,0)],0,0,-99,DRK,METAL,5) if 0 else k.tige('petit',[(px-ux*.02,py-uy*.02,z+h+.3),(px+ux*.02,py+uy*.02,z+h+.3)],.02,DRK,4)
    if L4:
        g=p(-m*(rad_l(rf+s*1.5,N)/2-.1),1.7);tx,ty=pol(1,fa+180)
        for j in range(20): b=(j-j//5*.0)*.055+(j//5)*.05-.6;k.tige('petit',[(g[0]-ty*b+tx*.01,g[1]+tx*b+ty*.01,z+1.35),(g[0]-ty*(b+(.02))+tx*.01,g[1]+tx*(b+.02)+ty*.01,z+1.62)],.008,CRM,3)
        k.dalle(disque(*p(-.1,2.2),.75),z,z+.018,OCRD,CLOTH,le='petit',dessous=False)
    q=p(0,2.4);k.put('petit',k.modele('hub'),*q,z+3.69,0);f=rn.choice((14,14,18,0,8));f=22 if L4 else f
    if f: k.lampe(*q,z+3.4,f,rn.choice((SOD,SOD,'#cfe8dc')),0,.2)
    u=wf.L*(i+.5)/N+(-.42 if dehors else .42);X,Y=wf.P(u,-s*.1);n_=wf.N(u)*-s;k.texte('petit',str(num),*wf.P(u,-s*.1),z+2.98,.24,math.degrees(math.atan2(n_[1],n_[0])),SOD if L4 else CRM,.5 if L4 else 0)
    X,Y=wf.P(u);k.ent('porte',X,Y,z,k.cap(*n_),id='c%d'%num,w=1.6,h=2.65,type='cellule')
    lx,ly=p(m*1.12,3.35);X,Y=p(-m*.05,2.6);k.spot('lit',X,Y,z,a=a if not dehors else a+180,id='lit_%d'%num,cellule=num,lit=[round(lx,2),round(z+.58,2),round(-ly,2),round((a+(180 if dehors else 0))%360,1)])
def rad_l(r,N): return r*math.radians(62/N)

def enseigne_toit(k):
    """lettres lumineuses sur châssis, face à la tour"""
    r=BR-BL+.55
    for q,a in zip('BLOC B',(176.4,174.1,171.8,169.4,0,165.6)):
        if q!=' ': x,y=pol(r,a);k.texte('gros',q,x,y,TOIT+2.25,1.75,a+180,SOD,.9)
    for z in(1.2,3.3): k.tige('petit',[(*pol(r+.12,a),TOIT+z) for a in(164.2,169,173.5,178)],.05,PETD,4)
    for a in(164.4,167.6,173.,177.8): k.tige('petit',[(*pol(r+.12,a),TOIT),(*pol(r+.12,a),TOIT+3.4)],.05,PETD,4);k.tige('petit',[(*pol(r+1.6,a),TOIT),(*pol(r+.12,a),TOIT+2.6)],.035,PETD,3)
    k.col_mur(Voie(arcpts(0,0,r+.1,164.2,178)),TOIT+1.1,TOIT+3.4,.12,(),1);k.lampe(*pol(r-1.6,171),TOIT+2.4,120,SOD,1)
