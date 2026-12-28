"""Objets mobiles : objets.json/.bin (même format que game/assets/levels/dyn.*). python objets.py"""
from routes import *
OLV,OLF='#4d6b57','#34493d'
def tourne(p,a):
    d=placer(p.data(),0,0,0,a);q=P();q.pos,q.nor,q.col,q.lay=[[v] for v in d];return q
def carre(q,secs,c,layer,flip=False,n=16,pw=.62,emit=0,seed=0,amp=.05):
    """fuselage : sections (x, demi-largeur, bas, haut) ; section en super-ellipse"""
    t=np.linspace(0,2*math.pi,n+1);sp=lambda v:np.sign(v)*np.abs(v)**pw;G=np.array([[(x,w*sp(np.cos(a)),(b+h)/2+(h-b)/2*sp(np.sin(a))) for a in t] for x,w,b,h in secs]);nappe(q,G,var(c,G,amp,seed),layer,ferme=True,flip=flip,emit=emit);return G
def jeep():
    q=P();q.box(3.5,.12,.12,-.0,.38,.36,DRK,b=0);q.box(3.5,.12,.12,0,-.38,.36,DRK,b=0);[q.cyl(.05,1.5,x,0,.36,DRK,axis='y',n=6,b=0) for x in(1.42,-1.32)];q.box(2.5,1.4,.07,-.62,0,.40,OLF,PLATE,b=0)
    pr=[(-1.92,.44),(.78,.44),(.78,1.12),(.52,1.14),(.34,.80),(-.30,.78),(-.46,1.0),(-1.92,1.04)]
    for y in(-.71,.71): car(q,pr,.07,OLV,b=.02,y=y,arr=.05)
    G=[[(-1.93,-.72,.5),(-1.93,.72,.5)],[(-1.93,-.72,1.03),(-1.93,.72,1.03)]];q.box(.07,1.44,.58,-1.9,0,.45,OLV,b=.02,seg=1);q.box(.06,1.44,.62,.76,0,.46,OLF,b=0)
    # capot, calandre, phares
    carre(q,[(.74,.70,.46,1.14),(1.1,.69,.46,1.13),(1.6,.66,.46,1.08),(1.88,.62,.48,1.02),(1.97,.55,.52,.95)],OLV,METAL,pw=.32,n=20);car(q,[(1.80,.50),(1.98,.50),(1.98,.93),(1.80,.93)],1.12,OLF,b=.03,arr=.04);[q.box(.05,.055,.30,1.99,y,.57,DRK,b=0) for y in np.linspace(-.27,.27,7)]
    for y in(-.43,.43): q.sph(.13,1.98,y,.75,'#fff2cf',CLOTH,sc=(.6,1,1),n=10,emit=1);q.tor(.135,.025,2.0,y,.75,CRM,rot=(0,90,0),n=12,m=4);q.box(.04,.10,.05,2.0,y*1.25,.57,OCR,b=0,emit=.5)
    for z_,x in((.42,2.12),(.55,2.1)): q.tube([(x-.12,-.80,z_),(x,-.62,z_),(x,.62,z_),(x-.12,.80,z_)],.045,DRK,m=6)
    q.cyl(.09,.5,2.04,0,.42,STL,axis='y',n=8,b=0);car(q,[(.95,1.13),(1.7,1.07),(1.7,1.11),(.95,1.17)],.5,OLF,b=.02,arr=.01);[q.box(.10,.02,.05,1.25,y,1.12,DRK,b=0) for y in(-.66,.66)]
    # ailes galbées
    for x,y0,y1 in((1.42,.62,1.0),(-1.32,.70,.99)):
        for s in(-1,1):
            t=np.linspace(math.radians(8),math.radians(172),9);G=np.array([[(x+rr*math.cos(a)*1.05,s*y,.40+rr*math.sin(a)*(1.0)) for a in t] for y,rr in((y0,.54),(y1-.06,.535),(y1,.49))]);nappe(q,G,OLV,METAL,flip=s<0);nappe(q,G*[1,1,1]-[0,0,.025],DRK,METAL,flip=s>0)
    # pare-brise, tableau, volant
    a=(.68,1.12);b=(.52,1.66);q.tube([(a[0],-.68,a[1]),(b[0],-.66,b[1]),(b[0],.66,b[1]),(a[0],.68,a[1])],.035,OLF,m=6);q.tube([(a[0]-.01,0,a[1]),(b[0],0,b[1])],.02,OLF,m=4);G=np.array([[(a[0],y,a[1]),(b[0],y,b[1])] for y in(-.66,.66)]);nappe(q,G,'#bfe0dc',METAL,emit=.10);nappe(q,G-[.012,0,0],'#bfe0dc',METAL,flip=True,emit=.10)
    car(q,[(.42,.92),(.75,.92),(.75,1.13),(.5,1.13)],1.34,DRK,b=.02,arr=.03);[q.cyl(.05,.02,.43,.42+u,1.02,CRM,axis='x',n=8,b=0,emit=.35) for u in(-.12,.12)];q.tube([(.46,.42,.96),(.27,.42,1.09)],.025,DRK,m=5);q.tor(.19,.022,.26,.42,1.10,DRK,rot=(0,-62,0),n=16,m=5);q.box(.03,.34,.035,.26,.42,1.085,DRK,b=0,rot=(0,28,0));q.tube([(.2,.02,.44),(.16,.04,.82)],.018,STL,m=4);q.sph(.04,.16,.04,.84,OCR,n=6)
    # quatre sièges
    for x in(-.12,-1.12):
        for y in(-.40,.40): q.box(.50,.50,.16,x,y,.60,'#8a6242',CLOTH,b=.05,seg=1);q.box(.40,.42,.14,x,y,.47,DRK,b=0);q.box(.13,.48,.56,x-.29,y,.66,'#8a6242',CLOTH,b=.05,seg=1,rot=(0,-9,0));q.box(.02,.40,.03,x-.215,y,.98,'#6b4a32',CLOTH,b=0)
    # arceau, bâche roulée, antenne, roue de secours, bidon, pelle
    q.tube([(-.62,-.66,.98),(-.66,-.64,1.72),(-.66,.64,1.72),(-.62,.66,.98)],.045,DRK,m=6,bend=.22);[q.tube([(-.66,y,1.70),(-1.78,y*1.05,1.04)],.035,DRK,m=5) for y in(-.60,.60)];q.tube([(-1.62,-.62,1.12),(-1.62,.62,1.12)],.10,'#b0976a',CLOTH,m=8);[q.tor(.105,.015,-1.62,y,1.12,BOISF,rot=(90,0,0),n=8,m=3) for y in(-.4,0,.4)]
    q.lathe([(.36,-.10),(.40,-.04),(.40,.06),(.36,.12),(.2,.12),(.18,.06),(0,.06)],-2.08,-.28,.86,'#23231f',CLOTH,n=16,rot=(0,-90,0));q.box(.18,.32,.42,-2.03,.38,.62,OLF,METAL,b=.03,seg=1);q.box(.02,.24,.03,-2.13,.38,.82,CRM,b=0);q.tube([(-1.8,.68,1.0),(-1.95,.70,2.35)],.010,DRK,m=3);q.sph(.03,-1.95,.70,2.37,RED,n=5,emit=.6)
    [q.box(.03,.12,.08,-1.945,y,.52,RED,b=0,emit=.7) for y in(-.62,.62)];q.box(1.9,.012,.09,-.55,.752,.60,OCR,b=0);q.box(1.9,.012,.09,-.55,-.752,.60,OCR,b=0);q.tube([(-1.5,.79,.80),(-.6,.79,.80)],.02,BOISC,WOOD,m=5);q.box(.26,.03,.18,-.48,.79,.71,STL,METAL,b=0);q.cyl(.035,.5,-1.75,-.55,.34,DRK,axis='x',n=6,b=0);return tourne(q,-90)
def roue_jeep():
    q=P();q.lathe([(.24,-.13),(.36,-.125),(.395,-.07),(.40,0),(.395,.07),(.36,.125),(.24,.13)],0,0,0,'#262622',CLOTH,n=22,rot=(0,90,0))
    for i in range(18): a=i*math.pi/9;c,s=math.cos(a),math.sin(a);q.box(.11,.06,.03,(.055 if i%2 else -.055),.388*c-.015*c,.388*s-.015*s,'#171714',CLOTH,b=0,rot=(math.degrees(a)-90,0,0))
    q.lathe([(.25,.10),(.23,.05),(.12,.07),(.10,.12),(.05,.14),(0,.14)],0,0,0,CRM,METAL,n=16,rot=(0,90,0));q.lathe([(0,-.09),(.24,-.09)],0,0,0,DRK,METAL,n=12,rot=(0,90,0));[q.sph(.018,.075,.165*math.cos(a),.165*math.sin(a),STL,n=4) for a in np.arange(0,6.2,1.257)];return q
def helico():
    q=P();C='#3b5560';carre(q,[(2.95,.10,-.42,-.18),(2.75,.45,-.66,.10),(2.3,.78,-.82,.50),(1.6,.98,-.92,.86),(.6,1.05,-.95,1.02),(-.5,1.02,-.92,1.04),(-1.4,.82,-.72,.96),(-2.2,.46,-.25,.80),(-3.0,.26,.18,.70)],C,METAL,n=22,pw=.72)
    carre(q,[(-2.8,.27,.16,.70),(-4.2,.19,.34,.68),(-5.6,.13,.46,.68)],C,METAL,n=12,pw=.9);car(q,[(-5.0,.6),(-5.75,.5),(-6.1,1.35),(-5.85,1.38)],.09,OCR,METAL,b=.02,arr=.03);car(q,[(-4.9,.52),(-5.4,.52),(-5.4,.56),(-4.9,.56)],1.6,C,METAL,b=.015,arr=.01);car(q,[(-5.45,.5),(-5.9,.0),(-5.98,.05),(-5.7,.55)],.07,C,METAL,b=.01,arr=.01)
    # verrière en bulle, montants
    carre(q,[(2.80,.30,-.30,.04),(2.42,.70,-.34,.46),(1.9,.93,-.30,.80),(1.25,1.055,-.22,.985)],'#16323a',METAL,n=22,pw=.72,amp=.0,emit=.05);[q.tube([(2.84,s*.12,.02),(2.4,s*.35,.50),(1.7,s*.45,.90),(1.2,s*.48,1.0)],.03,C,m=4) for s in(-1,1)];[q.tube([(1.25,s*1.06,-.2),(1.25,s*.95,.72),(1.24,s*.6,.97)],.045,OCR,m=5) for s in(-1,1)]
    for s in(-1,1):   # portes, hublots, bande, turbines, patins
        q.box(.95,.03,.95,.35,s*1.045,-.62,'#2f4650',METAL,b=0);q.box(.6,.035,.42,.35,s*1.055,-.02,'#16323a',METAL,b=0);q.box(.55,.03,.4,-.6,s*1.02,-.02,'#16323a',METAL,b=0);q.box(3.0,.02,.10,-.1,s*1.055,-.70,OCR,b=0);q.lathe([(.12,-.5),(.24,-.35),(.26,.3),(.2,.5),(.15,.42)],-.7,s*.42,1.12,'#2f4650',METAL,n=12,rot=(0,90,0));q.tube([(-1.35,s*.45,1.12),(-1.75,s*.55,1.2)],[.13,.16],DRK,m=8)
        q.tube([(2.1,s*1.12,-1.18),(1.75,s*1.12,-1.33),(-1.5,s*1.12,-1.33)],.05,DRK,m=6);[q.tube([(x,s*.7,-.82),(x,s*1.12,-1.33)],.045,DRK,m=5) for x in(1.0,-.9)]
    car(q,[(.6,.98),(-1.2,.98),(-1.5,1.05),(-.9,1.36),(.2,1.36),(.6,1.2)],.62,'#2f4650',METAL,b=.08,arr=.1);q.lathe([(.22,1.3),(.12,1.42),(.08,1.62),(0,1.62)],-.2,0,0,DRK,n=10)
    q.lathe([(0,-.18),(.16,-.17),(.2,-.02),(.17,.05)],1.9,0,-1.02,DRK,n=12,rot=(0,50,0));q.sph(.15,2.0,0,-1.12,'#fff2cf',CLOTH,n=10,emit=1);q.sph(.05,-5.95,0,1.42,RED,n=6,emit=1);q.sph(.05,.2,1.08,-.55,'#58f5c6',n=6,emit=1);q.sph(.05,.2,-1.08,-.55,RED,n=6,emit=1)
    d=tourne(q,-90);p=d.pos[0];p[:,1]-=.2*0;return d
def pale():
    q=P();q.cyl(.16,.16,0,0,-.05,DRK,n=10,b=.02)
    for i in range(4):
        a=math.radians(i*90+8);c,s=math.cos(a),math.sin(a);R_=np.array([.15,.7,1.0,2.6,4.2,4.7]);W=np.array([.05,.06,.15,.16,.15,.09]);Z=np.array([.04,.05,.06,.02,-.06,-.10]);G=np.array([[(c*r-s*o*w,s*r+c*o*w,z+o*.018) for r,w,z in zip(R_,W,Z)] for o in(-1,1)]);C=np.array([[hexc('#2a2f30' if r<4.3 else OCR) for r in R_] for o in(0,1)]);nappe(q,G,C,METAL);nappe(q,G-[0,0,.025],C,METAL,flip=True)
    return q
def queue_():
    q=P();q.cyl(.06,.14,0,0,0,DRK,axis='x',n=8,b=0)
    for i in range(3):
        a=i*2.094;c,s=math.cos(a),math.sin(a);G=np.array([[(.02+o*.015,c*r-s*o*.07,s*r+c*o*.07) for r in(.05,.3,.62,.78)] for o in(-1,1)]);nappe(q,G,'#2a2f30',METAL);nappe(q,G+[.012,0,0],'#2a2f30',METAL,flip=True);G=G[:,2:];nappe(q,G+[.014,0,0],OCR,METAL,flip=True);nappe(q,G-[.002,0,0],OCR,METAL)
    return q
def lentille():
    q=P();pr=[(0,-.62)];U=np.linspace(-.55,.55,8)
    for a,b in zip(U,U[1:]): f=lambda z:math.sqrt(max(0,.66**2-z*z));pr+=[(f(a)*.94+.02,a),(f((a+b)/2)*1.0,(a+b)/2),(f(b)*.94-.0,b-.01)]
    pr+=[(0,.62)];q.lathe(pr,0,0,0,'#ffb45c',CLOTH,n=22,emit=.85);[q.tor(math.sqrt(.66**2-z*z)+.01,.028,0,0,z,PETD,n=22,m=4) for z in(-.42,.42)]
    for i in range(3): a=i*2.094+.5;c_,s_=math.cos(a),math.sin(a);q.cyl(.17,.05,.665*c_,.665*s_,0,'#fff0d0',CLOTH,n=16,b=.01,rot=(0,90,math.degrees(a)),emit=1);q.tor(.19,.035,.67*c_,.67*s_,0,PETD,rot=(0,90,math.degrees(a)),n=16,m=5)
    q.cyl(.12,.16,0,0,.60,PETD,n=10,b=.02);q.cyl(.12,.16,0,0,-.76,PETD,n=10,b=.02);return q
def carnet():
    q=P();q.box(.23,.31,.012,0,0,.0,'#8a3f34',CLOTH,b=0);q.box(.215,.295,.03,.004,0,.012,'#efe6cf',CLOTH,b=.004,seg=1);q.box(.23,.31,.012,0,0,.042,'#a34a3c',CLOTH,b=0);q.cyl(.027,.31,-.112,0,.027,'#7d3428',CLOTH,axis='y',n=8,b=0);q.box(.018,.315,.058,.07,0,-.001,DRK,CLOTH,b=0);q.box(.10,.065,.004,-.01,.05,.054,CRM,CLOTH,b=0,rot=(0,0,-4));q.tube([(-.05,-.10,.066),(.13,-.06,.066)],.008,OCR,WOOD,m=6);q.tube([(.13,-.06,.066),(.148,-.056,.066)],[.008,.001],CRM,WOOD,m=6);return q
def coffre():
    q=P();q.box(1.0,.62,.42,0,0,.02,'#7a5638',PLANCHE,b=.03,seg=1);t=np.linspace(0,math.pi,9);G=np.array([[(x,-.31*math.cos(a),.44+.26*math.sin(a)) for a in t] for x in(-.5,.5)]);nappe(q,G,'#8a6240',PLANCHE);[tri(q,[v for j in range(8) for v in((Q[0],Q[j+1],Q[j]) if s<0 else (Q[0],Q[j],Q[j+1]))][:],'#7a5638',PLANCHE) for s,Q in((-1,G[0][::1]),(1,G[1]))]
    for x in(-.36,.36): q.tube([(x,-.325,.03)]+[(x,-.32*math.cos(a),.44+.27*math.sin(a)) for a in t]+[(x,.325,.03)],.025,RST,METAL,m=4)
    q.box(.16,.05,.18,0,-.33,.36,YEL,METAL,b=.02,seg=1);q.sph(.03,0,-.36,.44,DRK,n=6);return q
def cerf():
    q=P();V=dict(h=(0,1.0),d=(.62,.25),g=(-.62,.25),b=(0,-.7),c=(0,.22));f=lambda n,z:(V[n][0],z,V[n][1])
    for (a,b_,c),col in((('h','c','d'),OCR),(('h','g','c'),CRM),(('b','d','c'),CRM),(('b','c','g'),OCR)): T_=[f(a,-.05 if a=='c' else 0),f(b_,-.07 if b_=='c' else 0),f(c,-.07 if c=='c' else 0)];tri(q,T_,col,CLOTH);tri(q,T_[::-1],col,CLOTH)
    q.tube([f('h',.02),f('b',.02)],.014,BOISC,WOOD,m=4);q.tube([f('g',.02),f('d',.02)],.012,BOISC,WOOD,m=4);pt=[(.10*math.sin(i*1.1),.02+.04*math.cos(i),-.7-.16*i) for i in range(8)];q.tube(pt,.007,CRM,CLOTH,m=3)
    for i in range(1,8): x,y,z=pt[i];tri(q,[(x,y,z),(x+.13,y,z+.05),(x+.13,y,z-.05),(x,y,z),(x-.13,y,z-.05),(x-.13,y,z+.05)],(RED,CRM,OCR)[i%3],CLOTH);tri(q,[(x,y,z),(x+.13,y,z-.05),(x+.13,y,z+.05),(x,y,z),(x-.13,y,z+.05),(x-.13,y,z-.05)],(RED,CRM,OCR)[i%3],CLOTH)
    d=q.data();d[0]=d[0]+[0,0,1.85];return q if 0 else type('D',(),dict(data=lambda s:d))()
def corbeau():
    q=P();B='#23262b';carre(q,[(.20,.012,.135,.155),(.14,.045,.10,.19),(.04,.075,.06,.20),(-.08,.065,.06,.17),(-.20,.03,.08,.12),(-.32,.045,.07,.085)],B,CLOTH,n=10,pw=1.);q.sph(.052,.17,0,.215,B,CLOTH,n=9);q.tube([(.20,0,.212),(.275,0,.198)],[.02,.002],'#3b3a36',METAL,m=5)
    for s in(-1,1): q.sph(.009,.195,s*.036,.23,'#ffd6a0',n=4,emit=.8);G=np.array([[(.08-.32*u,s*(.074-.03*u+.004),.17-.05*u+v*(.03-.01*u)-.045*(v<0)) for u in(0,.4,.75,1.)] for v in(1,-1)]);nappe(q,G,'#2d323b',CLOTH,flip=s>0);q.tube([(.02,s*.03,.07),(.03,s*.035,.0),(.06,s*.038,.0)],.006,'#3b3a36',METAL,m=3)
    return tourne(q,-90)
def corbeau_vol():
    """ailes ouvertes en V : le jeu fait battre en écrasant la hauteur ; corps symétrique haut/bas"""
    q=P();B='#23262b';carre(q,[(.24,.012,-.012,.012),(.17,.045,-.045,.045),(.06,.072,-.07,.07),(-.08,.062,-.06,.06),(-.20,.03,-.03,.03)],B,CLOTH,n=10,pw=1.);q.tube([(.23,0,0),(.31,0,-.008)],[.02,.002],'#3b3a36',METAL,m=5)
    T_=[(-.17,.02,0),(-.36,.10,0),(-.39,0,0),(-.17,.02,0),(-.39,0,0),(-.36,-.10,0),(-.17,.02,0),(-.36,-.10,0),(-.17,-.02,0)];tri(q,T_,B,CLOTH);tri(q,T_[::-1],B,CLOTH)
    for s in(-1,1):
        U=(0,.3,.62,1.);G=np.array([[((.12-.05*u-.16*u*u) if v else (-.10-.03*u-.10*u*u+.03*(i%2)),s*(.05+.47*u),.02+.22*u+.03*math.sin(3*u)) for i,u in enumerate(U)] for v in(1,0)]);nappe(q,G,'#2d323b',CLOTH);nappe(q,G,'#262a32',CLOTH,flip=True)
    return tourne(q,-90)
def bobine():
    """bobine de film : deux flasques ajourés, la pellicule autour du moyeu, une amorce qui pend"""
    q=P();R=.24
    for s in(-1,1):
        z=s*.028;q.tor(R,.012,0,0,z,'#c9c3b2',METAL,n=26,m=5);q.tor(.075,.010,0,0,z,'#c9c3b2',METAL,n=16,m=4)
        for i in range(5): a=i*2*math.pi/5;q.tube([(.065*math.cos(a),.065*math.sin(a),z),(R*math.cos(a),R*math.sin(a),z)],.016,'#b8b1a0',METAL,m=6)
    q.lathe([(.055,-.026),(.19,-.024),(.196,0),(.19,.024),(.055,.026)],0,0,0,'#3a2418',CLOTH,n=26);q.lathe([(.03,-.045),(.055,-.045),(.055,.045),(.03,.045)],0,0,0,'#8a8375',METAL,n=14)
    pt=[(.19*math.cos(a),.19*math.sin(a)) for a in(.2,-.1)]+[(.25,-.08),(.29,-.15),(.30,-.22),(.34,-.245)];G=np.array([[(x,y,z) for x,y in pt] for z in(-.02,.02)]);nappe(q,G,'#5a3a24',CLOTH);nappe(q,G,'#5a3a24',CLOTH,flip=True)
    d=placer(q.data(),0,0,0,0);p_=d[0].copy();n_=d[1].copy();d=list(d);d[0]=np.stack([p_[:,0],p_[:,2],p_[:,1]+.252],1);d[1]=np.stack([n_[:,0],n_[:,2],n_[:,1]],1)
    o=np.arange(len(d[0])).reshape(-1,3)[:,::-1].ravel();return type('D',(),dict(data=lambda s:[v[o] for v in d]))()
def boite():
    """boîte à musique ouverte : le cylindre à picots, le peigne, la manivelle"""
    q=P();q.box(.30,.20,.11,0,0,0,'#7a4a2c',WOOD,b=.012,seg=2);q.box(.27,.17,.012,0,0,.105,'#a33f3a',CLOTH,b=0);q.box(.30,.022,.20,0,.108,.11,'#6b3f26',WOOD,b=.008,seg=2,rot=(-14,0,0));q.box(.25,.004,.15,0,.095,.13,'#e9dcc0',CLOTH,b=0,rot=(-14,0,0))
    q.cyl(.032,.17,-.02,-.01,.148,'#d9a441',METAL,axis='x',n=16,b=.003)
    for i in range(14): a=i*2.4;q.sph(.0055,-.095+.0115*i,-.01+.034*math.cos(a),.148+.034*math.sin(a),'#fff0c0',METAL,n=4)
    q.box(.16,.045,.008,-.02,-.062,.135,'#c9c3b2',METAL,b=.002);q.tube([(.08,-.01,.148),(.175,-.01,.148),(.185,-.01,.10),(.215,-.01,.10)],.007,'#c9c3b2',METAL,m=6);q.sph(.016,.22,-.01,.10,'#7a3226',n=8);[q.cyl(.014,.02,x,y,-.018,'#d9a441',METAL,n=8,b=.002) for x in(-.13,.13) for y in(-.08,.08)];return q
def colis():
    q=P();q.box(.42,.30,.24,0,0,0,'#a9814f',CLOTH,b=.018,seg=2);q.tube([(-.215,0,.0),(-.215,0,.245),(.215,0,.245),(.215,0,.0)],.008,CRM,CLOTH,m=5);q.tube([(0,-.155,.0),(0,-.155,.246),(0,.155,.246),(0,.155,.0)],.008,CRM,CLOTH,m=5)
    for s in(-1,1): q.tube([(0,0,.25),(s*.05,.03,.285),(s*.10,.02,.275),(s*.07,-.02,.255),(0,0,.25)],.007,CRM,CLOTH,m=5)
    q.box(.13,.08,.003,.11,-.07,.24,'#efe6cf',CLOTH,b=0,rot=(0,0,8));return q
def bouquet():
    q=P();rng=np.random.default_rng(4);C=('#f2e9d2','#e9b44c','#c9574a','#8fb8c9')
    for i in range(11):
        a=i*2.4;r=.04+.10*(i/11)**.6;x,y=r*math.cos(a),r*math.sin(a);h=.34-.10*r/.14+.03*rng.random();q.tube([(0,0,.02),(x*.3,y*.3,.14),(x,y,h)],.005,'#4f6b3a',CLOTH,m=4);c=C[i%4]
        for k in range(6): b=k*math.pi/3+i;q.sph(.017,x+.022*math.cos(b),y+.022*math.sin(b),h+.004,c,n=5)
        q.sph(.013,x,y,h+.012,'#f0c65a',n=5)
    q.lathe([(.05,.10),(.028,.13),(.05,.17)],0,0,0,'#d8c9a4',CLOTH,n=10);return q
def balise():
    q=P();q.lathe([(0,-.4),(.55,-.36),(.66,-.05),(.58,.22),(.2,.36),(.13,1.3),(0,1.35)],0,0,0,RED,PLATE,n=16);q.tor(.65,.06,0,0,.0,CRM,n=18,m=5);q.lathe([(.135,.8),(.137,1.0)],0,0,0,CRM,METAL,n=12);q.sph(.14,0,0,1.45,'#ffb066',CLOTH,n=10,emit=1);return q
def wag(): q=P();wagonnet(q,0,0,0,0,False);return q
def bq(): q=P();barque(q);return tourne(q,-90)
OBJ=dict(jeep_caisse=jeep,jeep_roue=roue_jeep,helico_corps=helico,helico_pale=pale,helico_rotor=pale,helico_queue=queue_,lentille_relais=lentille,carnet=carnet,vieux_coffre=coffre,cerf=cerf,corbeau=corbeau,balise=balise,wagonnet=wag,barque=bq,corbeau_vol=corbeau_vol,bobine=bobine,boite_musique=boite,colis=colis,bouquet=bouquet)
if __name__=='__main__':
    SC=2000.;blob=bytearray();J={}
    def put(a):
        while len(blob)%4: blob.append(0)
        o=len(blob);blob.extend(a.tobytes());return o
    for n,f in OBJ.items():
        pos,nor,col,lay=f().data()[:4];nor=nor/np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1e-9);P_=np.stack([pos[:,0],pos[:,2],-pos[:,1]],1);N_=np.stack([nor[:,0],nor[:,2],-nor[:,1]],1);assert np.abs(P_).max()<16.3
        ax=np.abs(nor).argmax(1);u=np.where(ax[:,None]==2,pos[:,:2],np.where(ax[:,None]==0,pos[:,1:],pos[:,[0,2]]))*.5;A=np.zeros(len(pos),dtype=[('p','<i2',4),('n','i1',4),('c','u1',4),('u','<i2',2)])
        A['p'][:,:3]=np.round(P_*SC);A['p'][:,3]=lay;A['n'][:,:3]=np.round(N_*127);A['c'][:,:3]=np.round(np.sqrt(np.clip(col[:,:3],0,1))*255);A['c'][:,3]=np.round(np.clip(col[:,3],0,1)*255);A['u']=np.clip(np.round(u*256),-32767,32767)
        raw=A.view('u1').reshape(len(A),-1);h=np.ascontiguousarray(raw).view([('',raw.dtype)]*raw.shape[1]).ravel();_,fi,inv=np.unique(h,return_index=True,return_inverse=True);A=A[fi];t=inv.ravel().astype('<u4');J[n]=dict(n=len(A),v=put(A),i=put(t),ni=int(t.size),lo=P_.min(0).round(3).tolist(),hi=P_.max(0).round(3).tolist());print('%-16s'%n,t.size//3,J[n]['lo'],J[n]['hi'])
    for f,b in(('objets.bin',bytes(blob)),('objets.json',json.dumps(dict(scale=SC,stride=20,items=J),separators=(',',':')).encode())): open(OUT+f+'.tmp','wb').write(b);os.replace(OUT+f+'.tmp',OUT+f)
    print(len(blob)//1024,'Ko')
