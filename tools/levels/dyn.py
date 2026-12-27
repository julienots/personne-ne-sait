"""Objets dynamiques (instanciés par le moteur), même modeleur."""
from props import *
DYN={}
def dyn(f): DYN[f.__name__]=f; return f
@dyn
def porte(p):   # vantail 1.5 m centré, coulisse selon x
    p.box(1.5,.12,2.25,0,0,0,PET,b=.04); p.box(1.3,.15,.5,0,0,.15,PETL,b=.03); p.tor(.24,.04,0,-.07,1.55,STL,rot=(90,0,0),n=24); p.tor(.24,.04,0,.07,1.55,STL,rot=(90,0,0),n=24); p.cyl(.23,.14,0,0,1.55,'#8fd8c8',axis='y',n=22,b=0,emit=.35)
    p.box(1.5,.14,.1,0,0,.8,OCR,b=.01); 
    for x in(-.68,.68):
        for z in(.1,2.1): p.sph(.03,x,-.06,z,STL,n=6)
@dyn
def porte_verrou(p):
    p.box(.22,.1,.3,0,0,0,DRK,b=.03); p.box(.14,.02,.1,0,-.055,.15,RED,b=.01,emit=1)
@dyn
def porte_ouverte(p):
    p.box(.22,.1,.3,0,0,0,DRK,b=.03); p.box(.14,.02,.1,0,-.055,.15,MNT,b=.01,emit=1)
@dyn
def grille(p):  # 2 m
    for z in(.12,1.1,2.1): p.tube([(-1,0,z),(1,0,z)],.03,PETD)
    for i in range(11): p.tube([(-.95+i*.19,0,0),(-.95+i*.19,0,2.25)],.022,STL,m=6)
    p.box(.3,.1,.34,.6,0,.95,PETD,b=.03)
@dyn
def mur_fissure(p):  # 2 m
    p.box(2,.4,2.6,0,0,0,'#7d8d87',CONC,b=.03)
    rnd=random.Random(1)
    for k in range(7):
        a=k*.9+.3;pts=[(0,-.205,1.15)];x,z=0,1.15
        for i in range(4): a+=rnd.uniform(-.6,.6);x+=math.cos(a)*.22;z+=math.sin(a)*.24;pts.append((max(-.95,min(.95,x)),-.205,max(.05,min(2.5,z))))
        p.tube(pts,[.035,.026,.02,.014,.006],'#0c1719',CONC,m=5)
    p.sph(.16,0,-.18,1.15,'#0c1719',CONC,sc=(1.2,.3,1),n=10)
@dyn
def mur_bloc(p): p.box(.42,.36,.34,0,0,-.17,'#7d8d87',CONC,b=.05,seg=1)
@dyn
def camera_tete(p):
    p.box(.2,.42,.18,0,-.12,-.09,WHT,b=.05,seg=3); p.cyl(.075,.1,0,-.35,0,DRK,axis='y',n=16); p.cyl(.05,.03,0,-.4,0,RED,axis='y',n=14,emit=1,b=.005); p.box(.24,.3,.03,0,-.18,.1,PETD,b=.01)
@dyn
def camera_pied(p):
    p.cyl(.05,.12,0,0,-.08,DRK,n=12); p.tube([(0,0,-.05),(0,.1,-.2),(0,.3,-.25)],.03,PETD); p.cyl(.12,.05,0,.32,-.25,PETD,axis='y',n=16)
@dyn
def drone(p):
    p.sph(.26,0,0,0,WHT,sc=(1,1,.86),n=22); p.tor(.27,.035,0,0,0,PETD,n=26); p.sph(.13,0,-.17,0,DRK,n=16); p.sph(.075,0,-.255,0,RED,n=12,emit=1)
    for a in(45,135,225,315): x,y=math.cos(math.radians(a))*.42,math.sin(math.radians(a))*.42; p.tor(.13,.02,x,y,.02,PETD,n=16,m=6); p.tube([(x*.6,y*.6,0),(x*.75,y*.75,.02)],.025,STL)
@dyn
def drone_helice(p):
    for a in(0,90): p.box(.23,.03,.008,0,0,0,DRK,b=0,rot=(0,0,a))
@dyn
def badge(p): p.box(.22,.03,.32,0,0,-.16,CRM,b=.012); p.box(.1,.035,.1,-.04,0,.0,PETL,b=.01); p.box(.2,.034,.06,0,0,-.13,OCR,b=.005); p.tor(.06,.01,0,0,.2,STL,rot=(90,0,0),n=14,m=5)
@dyn
def dossier(p):
    p.box(.32,.05,.42,0,0,-.21,OCR,CLOTH,b=.012); p.box(.28,.056,.36,.01,0,-.17,CRM,CLOTH,b=.005); p.box(.16,.06,.06,0,0,.02,DRK,b=0)
@dyn
def photos(p):
    for i,a in enumerate((-14,0,13)): p.box(.2,.012,.26,(i-1)*.09,i*.014,-.13,WHT,CLOTH,b=.004,rot=(0,a,0)); p.box(.15,.014,.15,(i-1)*.09,i*.014-.004,-.06,[PETL,OCR,'#8b9d7a'][i],CLOTH,b=0,rot=(0,a,0))
@dyn
def eclat(p):
    p.lathe([(0,-.24),(.1,-.02),(.085,.06),(0,.26)],c='#b8ffe8',n=6,emit=.75,smooth=10); p.lathe([(0,-.12),(.05,-.02),(.04,.03),(0,.14)],.12,.02,-.04,'#58f5c6',n=5,emit=.8,smooth=10,rot=(0,24,0))
@dyn
def levier_socle(p): p.box(.5,.2,.7,0,-.1,.75,PETL,b=.04); p.box(.12,.03,.46,0,-.21,.87,DRK,b=.01); p.cyl(.03,.03,.16,-.21,1.35,SOD,axis='y',n=10,emit=.8)
@dyn
def levier_manche(p): p.tube([(0,0,0),(0,-.3,.22)],.025,STL); p.sph(.06,0,-.32,.24,RED,n=12)
@dyn
def vanne(p): p.tor(.32,.04,0,0,0,RED,rot=(90,0,0),n=26,m=8); p.sph(.07,0,0,0,STL,n=12); [p.tube([(0,0,0),(math.cos(a)*.31,0,math.sin(a)*.31)],.022,RED) for a in(0,1.571,3.142,4.712)]
@dyn
def vanne_pied(p): p.cyl(.13,.9,0,.2,0,PETL,n=16); p.sph(.15,0,.2,.95,PETL,n=14); p.cyl(.05,.25,0,.05,1.05,STL,axis='y',n=12); p.tor(.16,.03,0,.2,.3,PETD,n=18,m=6); p.tor(.16,.03,0,.2,.03,PETD,n=18,m=6)
@dyn
def terminal(p): pupitre(p)
@dyn
def laser_poteau(p):
    p.cyl(.07,2.1,0,0,0,DRK,n=14); p.cyl(.14,.06,0,0,0,PETD,n=16)
    for z in(.35,.9,1.45): p.sph(.05,0,0,z,RED,sc=(1.6,1.6,.8),n=10,emit=1)
@dyn
def caisse_dyn(p): caisse(p)
@dyn
def baril_dyn(p): baril(p)
@dyn
def chariot_dyn(p): chariot(p)
@dyn
def casier_dyn(p): casier(p)
@dyn
def casse_debris(p): p.box(.3,.05,.12,0,0,-.06,WOD,WOOD,b=.012,seg=1)
@dyn
def pales(p):
    p.sph(.14,0,0,0,DRK,n=12)
    for i in range(5): a=i*72; p.box(1.15,.03,.34,math.cos(math.radians(a))*.72,0,math.sin(math.radians(a))*.72-.17*0,STL,b=.02,rot=(18,-a,0),seg=1)
@dyn
def drap(p): p.box(1.8,.02,1.7,0,0,0,WHT,CLOTH,b=0)
@dyn
def trappe(p): p.box(1.3,1.3,.08,0,0,0,PETD,PLATE,b=.03); p.box(1.05,1.05,.05,0,0,.06,PETL,PLATE,b=.02); p.tor(.12,.02,.25,0,.12,STL,n=14)
@dyn
def ascenseur(p):
    p.cyl(1.15,.1,0,0,0,PETD,PLATE,n=36,b=.03); p.tor(1.1,.04,0,0,.1,MNT,n=40,m=6,emit=.9)
@dyn
def oeil_corps(p):
    p.sph(1.5,0,0,0,WHT,n=36,sc=(1,1,.95)); p.tor(1.52,.12,0,0,0,PETD,n=40,m=8); p.tor(.95,.12,0,-1.18,0,PETD,rot=(90,0,0),n=36,m=8)
    for a in range(8): x,z=math.cos(a*.785)*1.15,math.sin(a*.785)*1.15; p.tube([(x*.85,-1.05,z*.85),(x*1.12,-.6,z*1.08),(x*1.2,.2,z*1.15)],.05,STL)
@dyn
def oeil_iris(p):
    p.sph(.86,0,0,0,'#0c2a2c',n=28,sc=(1,.45,1)); p.tor(.6,.09,0,-.33,0,SOD,rot=(90,0,0),n=32,m=8,emit=1); p.sph(.36,0,-.24,0,'#fff0d8',n=20,sc=(1,.5,1),emit=1)
@dyn
def paupiere(p):
    p.lathe([(1.62*math.sin(a*math.pi/18),1.62*math.cos(a*math.pi/18)) for a in range(0,10)],c=PETL,n=36,smooth=80)
@dyn
def miroir_dyn(p): miroir(p)
@dyn
def enceinte_dyn(p): enceinte(p)
@dyn
def coeur(p): p.cyl(.08,.1,0,0,-.05,WHT,n=12); p.box(.12,.02,.04,0,-.08,-.02,RED,b=0,emit=.4); p.box(.04,.02,.12,0,-.08,-.06,RED,b=0,emit=.4)
def make(n):
    p=P(); DYN[n](p); return p.data()
