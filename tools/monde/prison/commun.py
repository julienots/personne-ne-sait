"""commun.py : plan de masse de La Pupille (coordonnées polaires autour de la tour, 90 = nord, 180 = ouest) et pièces partagées."""
from forme import *
SS=-7.0; PL=-3.4                 # sol et plafond du sous-sol
# bloc : couronne à bouts ronds
BR=47.5;BL=11.7;BA0,BA1=149,211;C1=pol(BR,BA0);C2=pol(BR,BA1)
def phi(c,f): return (-31+f) if c==1 else (31-f)     # angle local le long des bouts : f=0 côté tour, 180 côté mur (monde)
REF=(0,50.);REFR=14.            # réfectoire
INF=(36,58,110,131.5);ADM=(42,58,250,290);ATE=(36,60,298,330);BUA=(65,80,300,326);CUI=(62,76,79,101);BIB=(*pol(47,237),8.)
CAR=(*pol(45,270),7.6)          # rotonde de Carrel
FOS=(*pol(49,314),9.5)          # la Fosse
AT=200                          # angle du palier de départ de la tour
# trous du sol (escaliers) : secteurs (r0,r1,a0,a1) autour de l'origine
T_TOUR=(4.5,6.95,AT-150,AT-24)
T_INF=(54.6,57.0,113.2,124.4);T_CUI=(72.9,75.2,80.6,89.2);T_ATE=(57.,59.2,300.2,311.4);T_ADM=(54.8,57.1,252.4,263.4);T_CHA=(43.8,46.2,22,36.5)
TROUS=[T_TOUR,T_INF,T_CUI,T_ATE,T_ADM,T_CHA]
T_C=(6.9,9.2,85,162)            # trou local (r0,r1,f0,f1) dans chaque bout du bloc
def trou_c(c):
    a,b=phi(c,T_C[2]),phi(c,T_C[3]);return (T_C[0],T_C[1],min(a,b),max(a,b))
def trous_poly():
    L_=[secteur(*t) for t in TROUS]
    for c,C in((1,C1),(2,C2)): L_.append(secteur(*trou_c(c),*C))
    return unary_union(L_)
def sect_a(r0,r1,a0,a1,rc): return arrondi(secteur(r0,r1,a0,a1),rc)
def bloc_poly(d=0):
    """couronne à bouts ronds, retrait d"""
    return unary_union([secteur(BR-BL+d,BR+BL-d,BA0-.01,BA1+.01),disque(*C1,BL-d),disque(*C2,BL-d)]).simplify(.004)
# styles de murs : [(haut de bande, couleur, couche)]
def ext(z,c=PIE,bas=PETD,l=OCR,hb=1.15,lay=CONC): return [(hb,bas,PEEL),(hb+.12,l,METAL),(z,c,lay)]
def inte(z,b='#2f5c5b',h='#9fb0a2',l=OCR,wl=PEEL,hl=CONC,hb=1.25): return [(.14,DRK,METAL),(hb,b,wl),(hb+.08,l,METAL),(z,h,hl)]
def pilastres(k,v,us,z0,z1,r=.32,c=PIE,o=.12,lot='ext',col=False,n=7):
    for u in us:
        x,y=v.P(u,o);nn=v.N(u);a=math.degrees(math.atan2(nn[1],nn[0]));k.tour(lot,[(r*1.35,z0),(r*1.35,z0+.35),(r,z0+.6),(r,z1-.5),(r*1.3,z1-.15),(r*1.3,z1)],x,y,0,c,CONC,n,a-100,a+100)
def corniche(k,v,z,c=PIE,l=OCR,p=.35,lot='ext'):
    """couronnement mouluré avec filet ocre et goutte d'eau"""
    k.balaye(v,[(-.02,z-.55),(p*.45,z-.42),(p*.5,z-.3)],c,CONC,lot);k.balaye(v,[(p*.5,z-.3),(p*.62,z-.3),(p*.62,z-.18),(p*.5,z-.18)],l,METAL,lot,lisse=2);k.balaye(v,[(p*.5,z-.18),(p,z-.05),(p,z+.1),(p*.8,z+.16)],c,CONC,lot)
def acrotere(k,v,z,h=.42,c=PIE,t=.28,o=0,lot='ext',trous=(),chap=PETL):
    """muret de rive arrondi + collision ; franchissable d'un pas"""
    iv=[(0,v.L)]
    for a,b in sorted(trous): iv=[w for x,y in iv for w in((x,min(y,a)),(max(x,b),y)) if w[1]-w[0]>.1]
    for a,b in iv:
        w=v if (a,b)==(0,v.L) else v.coupe(a,b);k.balaye(w,[(o+t/2,z-.02),(o+t/2,z+h-.1)],c,CONC,lot);k.balaye(w,[(o-t/2,z+h-.1),(o-t/2,z-.02)],c,CONC,lot);k.balaye(w,[(o+t/2,z+h-.1),(o+t/2+.05,z+h-.08),(o+t/2+.03,z+h),(o-t/2-.03,z+h),(o-t/2-.05,z+h-.08),(o-t/2,z+h-.1)],chap,METAL,lot,lisse=.6);k.col_mur(w,z,z+h,t+.08)
def gaine(k,pts,z,w=.8,h=.6,c=STL,lot='petit',pieds=True,col=True):
    """gaine de toiture à coins ronds, sur plots ; on court dessus"""
    v=Voie(pts);r=.12;pr=[(w/2-r,z),(w/2,z+r),(w/2,z+h-r),(w/2-r,z+h),(-w/2+r,z+h),(-w/2,z+h-r),(-w/2,z+r),(-w/2+r,z),(w/2-r,z)];k.balaye(v,pr,c,METAL,lot,lisse=.6,bouts=True)
    n=max(1,int(v.L/2.4))
    for i in range(n+1):
        u=min(v.L-.02,max(.02,v.L*i/n));q=v.coupe(max(0,u-.05),min(v.L,u+.05)) if v.L>.2 else v;k.balaye(q,[(w/2+.04,z-.02),(w/2+.04,z+h+.03),(-w/2-.04,z+h+.03),(-w/2-.04,z-.02)],PETL,METAL,lot,lisse=2)
    if col: k.col_mur(v,z,z+h,w)
def edicule(k,x,y,z,r=.45,h=1.,c=STL,lot='petit'):
    """champignon d'aération"""
    k.tour(lot,[(r*.6,0),(r*.6,h*.6),(r,h*.62),(r*.95,h*.8),(r*.4,h),(0,h*1.04)],x,y,z,c,METAL,12);k.cyl(x,y,r,z,z+h,2)
def antenne(k,x,y,z,h=5,lot='petit'):
    k.tige(lot,[(x,y,z),(x,y,z+h)],.035,STL,5)
    for i in range(4): w=.9-.17*i;zz=z+h*(.62+.1*i);k.tige(lot,[(x-w/2,y,zz),(x+w/2,y,zz)],.014,DRK,3)
    for a in(0,120,240): p=pol(1.2,a,x,y);k.tige(lot,[(*p,z),(x,y,z+h*.6)],.008,DRK,3)
    k.cyl(x,y,.08,z,z+h,3)
def reservoir(k,x,y,z,r=1.6,h=2.6,c=RST,lot='gros',pied=.9):
    k.tour(lot,[(r*.96,pied),(r,pied+.1),(r,pied+h),(r*.9,pied+h+.12),(0,pied+h+.55)],x,y,z,c,METAL,18)
    for q in(.3,.62,.92): k.tour(lot,[(r+.0,pied+h*q-.05),(r+.05,pied+h*q-.03),(r+.05,pied+h*q+.03),(r,pied+h*q+.05)],x,y,z,PETD,METAL,18)
    for a in range(45,405,90): p=pol(r*.75,a,x,y);k.tige(lot,[(*p,z),(*p,z+pied+.05)],.09,PETD,5)
    k.cyl(x,y,r,z+pied,z+pied+h+.3);k.cyl(x,y,r*.75,z,z+pied)
    k.tige('petit',[pol(r+.15,20,x,y)+(z,),pol(r+.15,20,x,y)+(z+pied+h,)],.02,OCR,4);k.tige('petit',[pol(r+.15,34,x,y)+(z,),pol(r+.15,34,x,y)+(z+pied+h,)],.02,OCR,4)
def linge(k,x0,y0,x1,y1,z,h=2.1,n=5,seed=1):
    """fil à linge : poteaux, draps et chemises en légère courbe"""
    rn=random.Random(seed);L_=math.hypot(x1-x0,y1-y0);tx,ty=(x1-x0)/L_,(y1-y0)/L_
    for x,y in((x0,y0),(x1,y1)): k.tige('petit',[(x,y,z),(x,y,z+h+.1)],.04,PETD,5);k.tige('petit',[(x-ty*.4,y+tx*.4,z+h),(x+ty*.4,y-tx*.4,z+h)],.025,PETD,4);k.cyl(x,y,.06,z,z+h,3)
    for s in(-.32,.32): k.tige('petit',[(x0+tx*L_*q-ty*s,y0+ty*L_*q+tx*s,z+h-.12*math.sin(math.pi*q)) for q in(0,.25,.5,.75,1)],.008,DRK,3)
    for i in range(n):
        q=(i+.5)/n;w=min(L_/n*.8,1.5)*rn.uniform(.7,1);hh=rn.uniform(.8,1.45);s=.32*rn.choice((-1,1));c=rn.choice((WHT,CRM,OCR,PETL,'#8b9d7a',WHT));zz=z+h-.12*math.sin(math.pi*q);N=5;P0=[];
        for j in range(N+1):
            f=(j/N-.5)*w;b=.07*math.sin(j*1.9+i);P0.append((x0+tx*(L_*q+f)-ty*(s+b),y0+ty*(L_*q+f)+tx*(s+b)))
        for j in range(N):
            a,b=P0[j],P0[j+1];A,B,C,D=(*a,zz-hh),(*b,zz-hh),(*b,zz),(*a,zz);nn=np.array([-(b[1]-a[1]),b[0]-a[0],0.]);nn/=np.linalg.norm(nn)
            k.tri('petit',[A,B,C,A,C,D],-nn,hexv(c)*.96,CLOTH);k.tri('petit',[A,C,B,A,D,C],nn,hexv(c)*.9,CLOTH)
def verriere(k,v,o0,o1,z,h,n=6,pas=3,lot='ext',cy=PETD,vit='#7fb0aa'):
    """voûte vitrée le long d'une voie : arceaux, pannes, vitres, collision en rampes transversales"""
    prof=[(o0+(o1-o0)*i/n,z+h*math.sin(math.pi*i/n)**.75) for i in range(n+1)]
    for i,u in enumerate(np.linspace(0,v.L,max(2,int(v.L/pas))+1)): k.tige(lot,[(*v.P(u,o),zz) for o,zz in prof],.075 if i%2==0 else .045,cy,5)
    for o,zz in prof: k.balaye(v,[(o-.05,zz-.05),(o+.05,zz-.05),(o+.05,zz+.05),(o-.05,zz+.05),(o-.05,zz-.05)],cy,METAL,lot)
    for q in(1,-1):
        for (a,b) in zip(prof,prof[1:]): d=np.array([b[1]-a[1],-(b[0]-a[0])]);d=d/np.linalg.norm(d)*.0*q;pr=[(a[0],a[1]),(b[0],b[1])];k.balaye(v,pr if q<0 else pr[::-1],vit,METAL,'verre')
    J=range(len(v.t))
    for j in J:
        u=(v.u[j]+v.u[j+1])/2;l=(v.u[j+1]-v.u[j])
        for (a,b) in zip(prof,prof[1:]):
            p,q=(a,b) if b[1]>=a[1] else (b,a);w=max(np.linalg.norm(v.P(v.u[j],o)-v.P(v.u[j+1],o)) for o in(a[0],b[0]))+.05
            if abs(p[1]-q[1])<.05: m=v.P(u,(a[0]+b[0])/2);k.box(*m,w/2,abs(b[0]-a[0])/2,p[1]-.1,p[1],v.yaw(u),1)
            else: k.rampe(*v.P(u,p[0]),*v.P(u,q[0]),w,p[1],q[1],1)
def lampadaire(k,x,y,z=0,a=0,h=6.2,force=260,bras=2,c=SOD):
    """mât courbe à lanternes sodium"""
    k.tour('gros',[(.28,0),(.28,.15),(.16,.3),(.11,.9),(.07,h)],x,y,z,PETD,METAL,8);k.cyl(x,y,.16,z,z+h)
    for i in range(bras):
        A=a+i*360/bras;q=[(*pol(d,A,x,y),z+hh) for d,hh in((0,h-.4),(.25,h+.25),(.8,h+.55),(1.35,h+.45))];k.tige('gros',q,.045,PETD,5);p=pol(1.45,A,x,y);k.tour('gros',[(.1,-.05),(.3,.02),(.26,.14),(.08,.3),(0,.32)],*p,z+h+.2,PETD,METAL,10);k.tour('gros',[(0,-.04),(.2,-.02),(.27,.03)],*p,z+h+.2,'#ffd9a4',METAL,10,emit=1);k.lampe(*p,z+h+.0,force,c,1,.2)
def panneau(k,x,y,z,a,w,h,c,lot='petit',ep=.04,t=None,ct=CRM,th=None):
    """plaque murale (normale a) avec texte"""
    p=L();p.box(w,ep,h,0,-ep/2,-h/2,c,b=.02);k.put(lot,p,x,y,z,a+90)
    if t: dx,dy=pol(ep,a);k.texte(lot,t,x+dx,y+dy,z,th or h*.5,a,ct)
