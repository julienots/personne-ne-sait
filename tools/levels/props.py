"""Catalogue de décors. Chaque fonction renvoie (P, empreinte, hauteur). Empreinte : ('c',r) ou ('r',w,d) ou None. y+ = devant du meuble = -y (vers la caméra)."""
from geo import *
import random
PET='#2f5c5b';PETD='#1d3b3d';PETL='#4d8480';OCR='#c8672e';CRM='#e8dcc0';STL='#93a3a0';DRK='#1f2a2c';RST='#8a4a2c';WOD='#a87547';RED='#c23a32';MNT='#58f5c6';YEL='#e0a93a';SOD='#ffb066';WHT='#dfe6e0';CON='#7f908a'
REG={}
def prop(foot,h):
    def d(f): REG[f.__name__]=(f,foot,h); return f
    return d
@prop(('r',2.05,.95),.6)
def lit(p):
    for x in(-.95,.95):
        for y in(-.4,.4): p.cyl(.035,1.55,x,y,0,PETD,n=10)
    for z in(.35,1.2):
        p.box(2.0,.9,.08,0,0,z,PET,b=.03); p.box(1.9,.84,.16,0,0,z+.07,CRM,CLOTH,b=.07,seg=3)
        p.box(1.25,.88,.1,.28,0,z+.17,OCR if z<1 else '#8b9d7a',CLOTH,b=.05,seg=3); p.box(.4,.6,.13,-.68,0,z+.2,WHT,CLOTH,b=.06,seg=3)
    p.tube([(.95,-.42,.3),(.95,-.42,1.5)],.02,STL);p.tube([(.7,-.42,.3),(.7,-.42,1.5)],.02,STL)
    for i in range(4): p.tube([(.7,-.42,.5+i*.28),(.95,-.42,.5+i*.28)],.016,STL)
@prop(('r',2.05,.95),.6)
def lit_simple(p):
    for x in(-.95,.95):
        for y in(-.4,.4): p.cyl(.04,.5,x,y,0,PETD,n=10)
    p.box(2.0,.9,.08,0,0,.35,PET,b=.03); p.box(1.9,.84,.18,0,0,.42,CRM,CLOTH,b=.08,seg=3)
    p.box(1.2,.9,.11,.3,0,.54,OCR,CLOTH,b=.05,seg=3); p.box(.42,.62,.14,-.66,0,.57,WHT,CLOTH,b=.065,seg=3)
    p.tor(.42,.025,-.97,0,.5,PETD,rot=(0,90,0),n=12,m=6,a0=90,a1=270)
@prop(('c',.32),.5)
def wc(p):
    p.lathe([(.18,0),(.2,.05),(.14,.2),(.24,.38),(.27,.42),(.25,.45),(.19,.44),(.12,.34),(0,.3)],c=STL,n=18); p.box(.42,.16,.42,0,.3,.42,STL,b=.06,seg=3); p.cyl(.03,.03,0,.3,.84,PETL,n=10)
@prop(('r',.5,.4),1.0)
def lavabo(p):
    p.lathe([(.05,.0),(.05,.55),(.12,.7),(.26,.8),(.28,.86),(.25,.87),(.2,.79),(0,.74)],c=WHT,n=18,y=.05); p.tube([(0,.22,.84),(0,.22,1.02),(0,.08,1.02),(0,.08,.96)],.018,STL,bend=.05)
    p.box(.42,.04,.5,0,.24,1.15,PETL,b=.02)
@prop(('r',1.1,.55),.8)
def bureau(p):
    p.box(1.1,.55,.06,0,0,.72,WOD,WOOD,b=.025); p.box(.3,.48,.68,-.36,0,.04,PET,b=.03)
    for i in range(3): p.box(.24,.02,.18,-.36,-.245,.1+i*.21,PETL,b=.01); p.sph(.018,-.36,-.265,.19+i*.21,STL,n=8)
    for y in(-.2,.2): p.cyl(.025,.72,.48,y,0,PETD,n=8)
    p.box(.22,.3,.03,.15,0,.78,CRM,CLOTH,b=.008,rot=(0,0,12)); p.box(.2,.28,.05,.17,.02,.81,OCR,CLOTH,b=.01,rot=(0,0,-8))
@prop(('c',.2),.45)
def tabouret(p):
    p.cyl(.19,.05,0,0,.42,OCR,b=.02); p.cyl(.03,.42,0,0,0,STL,n=8); p.cyl(.15,.03,0,0,0,PETD,b=.01)
@prop(('c',.78),.78)
def table_ronde(p):
    p.cyl(.75,.06,0,0,.72,STL,n=32,b=.025); p.tor(.75,.022,0,0,.75,PETD,n=32,m=6); p.cyl(.07,.72,0,0,0,PETD,n=12); p.cyl(.35,.04,0,0,0,PETD,n=20)
    for i in range(4):
        a=math.pi/4+i*math.pi/2;x,y=math.cos(a)*1.02,math.sin(a)*1.02
        p.tube([(math.cos(a)*.1,math.sin(a)*.1,.18),(x,y,.18),(x,y,.42)],.028,PETD,bend=.12); p.cyl(.18,.05,x,y,.42,OCR,b=.02,n=16)
@prop(('c',.78),.78)
def table_plateaux(p):
    table_ronde(p)
    for a,cc in((.3,CRM),(2.2,CRM),(4.1,CRM)):
        x,y=math.cos(a)*.45,math.sin(a)*.45; p.box(.36,.26,.025,x,y,.785,PETL,b=.01,rot=(0,0,math.degrees(a)+90)); p.lathe([(.05,0),(.08,.05),(.07,.05),(0,.03)],x,y,.81,cc,n=12); p.cyl(.03,.09,x*.75+.06,y*.75,.8,RED,n=10,b=.008)
@prop(('r',1.7,.42),.46)
def banc(p):
    for y in(-.13,.13): p.box(1.7,.2,.06,0,y,.4,WOD,WOOD,b=.025)
    for x in(-.6,.6): p.box(.07,.36,.4,x,0,0,PETD,b=.025)
@prop(('r',.62,.55),2.0)
def casier(p):
    p.box(.6,.5,1.95,0,0,.04,PET,b=.045,seg=3); p.box(.5,.03,1.7,0,-.25,.16,PETL,b=.02)
    for i in range(4): p.box(.28,.015,.025,0,-.272,1.5+i*.07,PETD,b=.006)
    p.cyl(.025,.05,.18,-.27,1.0,STL,axis='y',n=10); p.box(.16,.01,.08,0,-.27,1.32,CRM,CLOTH,b=.004)
@prop(('r',.85,.85),.8)
def caisse(p):
    p.box(.78,.78,.7,0,0,.02,WOD,WOOD,b=.03)
    for z in(.02,.66): p.box(.84,.84,.1,0,0,z,'#7d5533',WOOD,b=.025)
    for x in(-1,1):
        for y in(-1,1): p.box(.1,.1,.76,x*.37,y*.37,.01,'#7d5533',WOOD,b=.02)
    p.box(.3,.01,.2,0,-.395,.3,CRM,CLOTH,b=.004)
@prop(('c',.34),.95)
def baril(p):
    p.lathe([(0,0),(.3,0),(.32,.03),(.32,.28),(.335,.3),(.32,.32),(.32,.58),(.335,.6),(.32,.62),(.32,.88),(.3,.92),(.28,.9),(0,.9)],c=OCR,n=20); p.cyl(.05,.03,.14,.05,.9,DRK,n=10); p.tor(.32,.012,0,0,.45,CRM,n=20,m=5)
@prop(('c',.34),.95)
def baril_bleu(p):
    p.lathe([(0,0),(.3,0),(.32,.03),(.32,.28),(.335,.3),(.32,.32),(.32,.58),(.335,.6),(.32,.62),(.32,.88),(.3,.92),(.28,.9),(0,.9)],c=PETL,n=20); p.cyl(.05,.03,.14,.05,.9,DRK,n=10); p.tor(.32,.012,0,0,.45,YEL,n=20,m=5)
@prop(('c',.25),.6)
def poubelle(p):
    p.lathe([(0,0),(.2,0),(.25,.5),(.27,.52),(.24,.54),(.22,.5),(.18,.06),(0,.06)],c=PETD,n=16); p.sph(.2,0,0,.42,'#6d7a6c',CLOTH,sc=(1,1,.6),n=10)
@prop(('r',1.5,.55),1.9)
def etagere(p):
    for x in(-.7,.7):
        for y in(-.22,.22): p.box(.05,.05,1.85,x,y,0,PETD,b=.012)
    rnd=random.Random(4)
    for z in(.15,.68,1.21,1.72):
        p.box(1.46,.5,.045,0,0,z,STL,b=.015)
        if z<1.7:
            x=-.6
            while x<.55:
                w=rnd.uniform(.18,.34);h=rnd.uniform(.18,.38);p.box(w,.34,h,x+w/2,rnd.uniform(-.03,.03),z+.045,rnd.choice([WOD,OCR,CRM,PETL,'#8b9d7a']),CLOTH,b=.02,rot=(0,0,rnd.uniform(-5,5)));x+=w+.05
@prop(('r',.95,.7),1.0)
def chariot(p):
    for x in(-.36,.36):
        for y in(-.24,.24): p.cyl(.07,.05,x,y,.07,DRK,axis='y',n=12)
    p.box(.9,.62,.62,0,0,.16,CRM,CLOTH,b=.07,seg=3,taper=1.06); p.tor(.3,.0,0,0,0) if 0 else None
    p.tube([(-.48,-.34,.8),(.48,-.34,.8),(.48,.34,.8),(-.48,.34,.8)],.025,STL,closed=True)
    for x,y,c in((-.2,.05,WHT),(.18,-.08,OCR),(.05,.12,'#8b9d7a')): p.sph(.24,x,y,.78,c,CLOTH,sc=(1.1,.9,.55),n=12)
@prop(('r',.95,.85),1.3)
def lave_linge(p):
    p.box(.92,.8,1.25,0,0,.03,WHT,b=.06,seg=2); p.box(.86,.03,.2,0,-.4,1.02,PET,b=.015); p.tor(.27,.05,0,-.41,.58,STL,rot=(90,0,0),n=22,m=6)
    p.sph(.25,0,-.37,.58,'#24474e',sc=(1,.3,1),n=14); p.cyl(.045,.04,-.28,-.43,1.12,CRM,axis='y',n=12)
    for i in range(3): p.cyl(.02,.02,.05+i*.1,-.42,1.12,[MNT,SOD,RED][i],axis='y',n=8,b=.004,emit=.8)
@prop(('r',1.3,1.1),2.1)
def sechoir(p):
    p.box(1.25,1.0,2.05,0,0,.03,PETL,b=.08,seg=3); p.tor(.42,.06,0,-.51,1.0,STL,rot=(90,0,0),n=32); p.sph(.4,0,-.47,1.0,'#24474e',sc=(1,.25,1),n=22); p.box(.8,.03,.2,0,-.51,1.68,DRK,b=.015); p.cyl(.05,.04,.25,-.53,1.78,OCR,axis='y',n=12)
    p.cyl(.16,.5,.3,.2,2.05,STL,n=14)
@prop(('r',2.0,.9),.92)
def table_pliage(p):
    p.box(2.0,.9,.07,0,0,.82,STL,b=.03)
    for x in(-.88,.88):
        for y in(-.34,.34): p.cyl(.035,.82,x,y,0,PETD,n=8)
    p.box(1.8,.7,.04,0,0,.2,STL,b=.015)
    for x,c in((-.65,OCR),(-.2,CRM),(.3,OCR),(.7,CRM)):
        for i in range(3): p.box(.36,.42,.055,x,.05,.89+i*.055,c,CLOTH,b=.024,seg=2,rot=(0,0,i*3-3))
@prop(('r',2.0,.8),.95)
def plan_inox(p):
    p.box(2.0,.8,.86,0,0,.04,STL,b=.03); p.box(2.04,.84,.05,0,0,.88,WHT,b=.02)
    for x in(-.62,0,.62): p.box(.56,.02,.6,x,-.405,.14,'#a9b6b2',b=.012); p.tube([(x-.12,-.44,.68),(x+.12,-.44,.68)],.012,DRK,m=6)
@prop(('r',2.0,.8),.95)
def plan_prep(p):
    plan_inox(p); p.box(.5,.34,.04,-.4,0,.93,WOD,WOOD,b=.012); p.sph(.07,-.45,.03,1.0,RED,n=10);p.sph(.06,-.32,-.04,1.0,'#6f9d4c',n=10); p.lathe([(.1,0),(.2,.14),(.18,.14),(0,.05)],.4,.05,.93,PETL,n=18)
@prop(('r',1.2,.85),1.0)
def cuisiniere(p):
    p.box(1.2,.82,.9,0,0,.03,DRK,b=.04); p.box(.9,.03,.45,0,-.41,.2,'#39484a',b=.02); p.tube([(-.35,-.46,.72),(.35,-.46,.72)],.016,STL)
    for x in(-.3,.3):
        for y in(-.18,.2): p.tor(.13,.018,x,y,.95,STL,n=16,m=6)
    p.lathe([(0,0),(.19,0),(.2,.02),(.2,.28),(.215,.3),(.18,.3),(.17,.2),(0,.2)],-.3,.2,.95,STL,n=20); p.lathe([(0,0),(.14,0),(.15,.16),(.13,.16),(0,.1)],.3,-.18,.95,OCR,n=18)
    for i in range(4): p.cyl(.028,.03,-.4+i*.27,-.43,.84,CRM,axis='y',n=10)
@prop(('r',.95,.85),2.1)
def frigo(p):
    p.box(.95,.8,2.05,0,0,.03,WHT,b=.07,seg=3); p.box(.86,.03,1.2,0,-.4,.75,STL,b=.03); p.box(.86,.03,.55,0,-.4,.14,STL,b=.03); p.tube([(.32,-.45,.95),(.32,-.45,1.6)],.02,DRK); p.box(.18,.01,.09,-.2,-.42,1.75,MNT,b=.004,emit=.7)
@prop(('r',1.5,.5),2.0)
def rail_viande(p):
    for x in(-.75,.75): p.cyl(.04,2.0,x,0,0,STL,n=10); p.cyl(.16,.04,x,0,0,PETD,n=14)
    p.tube([(-.75,0,1.98),(.75,0,1.98)],.03,STL)
    for x in(-.42,.05,.48): p.tube([(x,0,1.98),(x,0,1.75)],.012,DRK,m=5); p.sph(.2,x,0,1.25,'#b5574a',CLOTH,sc=(.85,.62,2.3),n=14); p.sph(.12,x,0,1.62,CRM,CLOTH,sc=(.8,.6,1.3),n=10)
@prop(('c',.3),.5)
def sac(p):
    p.sph(.3,0,0,.24,CRM,CLOTH,sc=(1,.8,.85),n=14); p.sph(.1,0,0,.52,CRM,CLOTH,sc=(1,1,.8),n=10); p.tor(.06,.015,0,0,.47,RST,n=10,m=5); p.sph(.27,.36,.1,.2,'#cdbb93',CLOTH,sc=(1,.8,.78),n=14)
@prop(('r',3.4,1.7),1.9)
def chaudiere(p):
    p.cyl(.8,3.1,0,0,1.0,RST,axis='x',n=28,b=.12); 
    for x in(-1.2,-.4,.4,1.2): p.tor(.81,.045,x,0,1.0,PETD,rot=(0,90,0),n=28,m=6)
    for x in(-1.1,1.1): p.box(.3,1.3,.35,x,0,0,PETD,b=.05)
    p.cyl(.36,.1,-1.6,0,1.0,DRK,axis='x',n=20); p.cyl(.18,.03,-1.665,0,1.0,'#ff8a3c',axis='x',n=16,emit=1); p.cyl(.2,1.0,.8,.2,1.7,STL,n=16); p.lathe([(.12,0),(.12,.06),(0,.08)],0,-.6,1.55,CRM,n=16,rot=(60,0,0)); p.tor(.13,.02,0,-.6,1.55,DRK,rot=(60,0,0),n=16,m=6)
@prop(('c',.85),2.6)
def cuve(p):
    p.lathe([(0,.3),(.6,.3),(.78,.5),(.8,.8),(.8,2.0),(.7,2.35),(.4,2.55),(0,2.6)],c=PETL,n=28)
    for z in(.8,1.4,2.0): p.tor(.81,.03,0,0,z,PETD,n=28,m=6)
    for i in range(4): a=i*math.pi/2+.78;p.cyl(.06,.5,math.cos(a)*.6,math.sin(a)*.6,0,PETD,n=8)
    p.cyl(.14,.05,0,-.82,1.15,CRM,axis='y',n=18); p.tor(.14,.022,0,-.84,1.15,DRK,rot=(90,0,0),n=18,m=6)
@prop(('r',1.7,1.0),1.3)
def generateur(p):
    p.box(1.7,.95,.9,0,0,.12,PET,b=.08,seg=3); p.box(1.6,.85,.12,0,0,0,DRK,b=.03); p.cyl(.35,.7,.3,0,1.05,STL,axis='x',n=22,b=.05)
    for i in range(6): p.box(.05,.02,.5,-.65+i*.12,-.48,.3,DRK,b=.008)
    p.box(.4,.03,.3,.5,-.48,.5,CRM,b=.02); p.cyl(.03,.03,.4,-.5,.68,MNT,axis='y',n=8,emit=1); p.cyl(.03,.03,.55,-.5,.68,RED,axis='y',n=8,emit=1)
@prop(('r',2.1,.9),1.0)
def lit_medical(p):
    for x in(-.85,.85):
        for y in(-.34,.34): p.cyl(.05,.05,x,y,.05,DRK,axis='y',n=10); p.cyl(.025,.45,x,y,.08,STL,n=8)
    p.box(2.0,.82,.07,0,0,.52,STL,b=.03); p.box(1.9,.74,.14,0,0,.58,WHT,CLOTH,b=.06,seg=3); p.box(.45,.55,.12,-.68,0,.7,WHT,CLOTH,b=.055,seg=3); p.box(1.0,.78,.06,.38,0,.71,PETL,CLOTH,b=.03)
    for y in(-.42,.42): p.tube([(-.4,y,.55),(-.4,y,.9),(.4,y,.9),(.4,y,.55)],.018,STL,bend=.08)
@prop(('c',.9),2.7)
def cuve_verre(p):
    p.lathe([(0,0),(.85,0),(.88,.08),(.88,.3),(.75,.42),(0,.42)],c=PETD,n=30); p.lathe([(0,2.7),(.7,2.7),(.85,2.55),(.85,2.3),(.72,2.24),(0,2.24)],c=PETD,n=30); p.tor(.8,.03,0,0,.45,MNT,n=30,m=6,emit=1); p.tor(.8,.03,0,0,2.2,MNT,n=30,m=6,emit=1)
    for i in range(4): a=i*math.pi/2+.78; p.tube([(math.cos(a)*.82,math.sin(a)*.82,.4),(math.cos(a)*.82,math.sin(a)*.82,2.3)],.03,STL)
@prop(('r',1.6,.75),1.2)
def console(p):
    p.box(1.6,.7,.72,0,0,.02,PETD,b=.05); p.box(1.6,.5,.1,0,-.08,.72,PET,b=.03,rot=(14,0,0))
    for x in(-.5,0,.5): p.box(.44,.06,.34,x,.2,.85,DRK,b=.03,rot=(-8,0,0)); p.box(.38,.015,.27,x,.165,.885,'#9fe8d2' if x else SOD,b=.01,rot=(-8,0,0),emit=.9)
    rnd=random.Random(2)
    for i in range(9): p.cyl(.02,.025,-.65+i*.16,-.16,.82,rnd.choice([MNT,SOD,RED,CRM]),n=8,b=.005,emit=.7,rot=(14,0,0))
@prop(('r',.6,.45),1.9)
def armoire_med(p):
    p.box(.95,.42,1.85,0,0,.03,WHT,b=.045,seg=3); 
    for x in(-.23,.23): p.box(.42,.02,1.6,x,-.21,.14,'#b9d4cd',b=.02); p.cyl(.015,.04,x*.3,-.24,.95,DRK,axis='y',n=8)
    p.box(.2,.01,.06,0,-.225,1.6,RED,b=0);p.box(.06,.01,.2,0,-.225,1.53,RED,b=0)
@prop(('c',.18),1.9)
def perfusion(p):
    p.cyl(.18,.03,0,0,.03,STL,n=14); p.cyl(.015,1.8,0,0,.05,STL,n=8); p.tube([(-.14,0,1.8),(-.14,0,1.86),(.14,0,1.86),(.14,0,1.8)],.01,STL,m=5); p.box(.12,.04,.2,-.14,0,1.58,'#b9f0e0',b=.02)
@prop(('r',1.9,.5),2.2)
def rayon(p):
    p.box(1.9,.46,.06,0,0,.0,PETD,b=.015); rnd=random.Random(9)
    for x in(-.94,0,.94): p.box(.05,.46,2.15,x,0,0,PETD,b=.012,seg=1)
    for z in(.08,.6,1.12,1.64):
        p.box(1.88,.46,.035,0,0,z-.03,PET,b=0)
        for sx in(-.9,.04):
            x=sx+.02
            while x<sx+.78:
                w=rnd.uniform(.17,.3);h=rnd.uniform(.3,.42); c=rnd.choice([WOD,'#b98a5a',CRM,OCR,'#8b9d7a',PETL]); p.box(w,.36,h,x+w/2,rnd.uniform(-.02,.02),z+.005,c,CLOTH,b=.01,seg=1); 
                if w>.2: p.box(w*.6,.008,.09,x+w/2,-.185,z+.12,CRM,CLOTH,b=0)
                x+=w+.012
    p.box(1.9,.48,.05,0,0,2.13,PETD,b=.015)
@prop(('r',.95,.55),1.35)
def classeur(p):
    for x in(-.24,.24):
        p.box(.46,.52,1.3,x,0,.02,'#8b9d7a' if x<0 else PETL,b=.03)
        for i in range(4): p.box(.4,.02,.27,x,-.26,.08+i*.31,STL,b=.012); p.tube([(x-.07,-.29,.2+i*.31),(x+.07,-.29,.2+i*.31)],.01,DRK,m=5)
    p.box(.3,.22,.12,.2,.05,1.32,WOD,CLOTH,b=.015)
@prop(('r',.7,.7),1.5)
def pile_dossiers(p):
    rnd=random.Random(3)
    for k,(x,y,n) in enumerate(((-.17,.1,14),(.18,-.05,9),(-.12,-.22,5))):
        for i in range(n): p.box(.3,.24,.055,x+rnd.uniform(-.02,.02),y+rnd.uniform(-.02,.02),i*.058,rnd.choice([CRM,WOD,'#cdbb93',OCR]),CLOTH,b=.008,seg=1,rot=(0,0,rnd.uniform(-14,14)))
@prop(None,0)
def lampe_mur(p):
    p.box(.3,.06,.16,0,-.03,2.25,PETD,b=.02); p.sph(.11,0,-.12,2.33,'#ffd6a0',sc=(1.1,1,.9),n=14,emit=1); 
    for a in(-.09,0,.09): p.tor(.13,.009,a,-.12,2.33,DRK,rot=(0,90,0),n=14,m=5)
@prop(None,0)
def neon(p):
    p.box(1.3,.12,.07,0,-.08,2.4,PETD,b=.02); p.cyl(.035,1.15,0,-.15,2.42,'#dffcf0',axis='x',n=10,emit=1)
@prop(None,0)
def neon_plafond(p):
    p.box(1.4,.24,.06,0,0,2.78,PETD,b=.02)
    for y in(-.06,.06): p.cyl(.03,1.25,0,y,2.76,'#dffcf0',axis='x',n=8,emit=1)
@prop(None,0)
def suspension(p):
    p.lathe([(.05,.24),(.1,.22),(.34,.02),(.35,0),(.32,.0),(.08,.18),(0,.19)],0,0,2.45,PETD,n=24); p.sph(.09,0,0,2.5,'#ffe2b8',n=12,emit=1); p.cyl(.012,.6,0,0,2.66,DRK,n=6)
@prop(None,0)
def alarme(p):
    p.cyl(.12,.06,0,-.03,2.35,DRK,axis='y',n=16); p.sph(.09,0,-.08,2.35,RED,sc=(1,1,1),n=14,emit=.7)
@prop(None,0)
def extincteur(p):
    p.cyl(.09,.45,0,-.13,.45,RED,n=14,b=.04); p.cyl(.03,.08,0,-.13,.9,DRK,n=8); p.tube([(0,-.13,.95),(.1,-.15,.9),(.1,-.17,.6)],.012,DRK,m=5); p.box(.26,.02,.7,0,-.01,.4,CRM,b=.01)
@prop(None,0)
def fusibles(p):
    p.box(.6,.16,.8,0,-.08,1.0,PETL,b=.03); p.box(.52,.02,.7,0,-.165,1.05,PET,b=.015); p.cyl(.02,.03,.18,-.18,1.35,STL,axis='y',n=8); p.box(.2,.005,.18,-.08,-.178,1.42,YEL,b=0); p.tube([(-.2,-.08,1.8),(-.2,-.08,2.7)],.03,STL);p.tube([(.1,-.08,1.8),(.1,-.08,2.7)],.022,STL)
@prop(None,0)
def horloge(p):
    p.cyl(.22,.06,0,-.03,2.2,DRK,axis='y',n=24); p.cyl(.19,.02,0,-.065,2.2,CRM,axis='y',n=24); p.box(.015,.01,.13,0,-.08,2.2,DRK,b=0); p.box(.11,.01,.015,.05,-.08,2.2,DRK,b=0)
@prop(None,0)
def hublot(p):
    p.tor(.32,.05,0,-.03,1.65,PETD,rot=(90,0,0),n=26); p.cyl(.3,.02,0,-.02,1.65,'#17383d',axis='y',n=26,b=0)
    for i in range(8): a=i*math.pi/4;p.sph(.02,math.cos(a)*.32,-.08,1.65+math.sin(a)*.32,STL,n=6)
@prop(('r',2.6,.3),2.6)
def barre_traction(p):
    for x in(-1.2,0,1.2): p.cyl(.05,2.5,x,0,0,PETD,n=12); p.cyl(.18,.05,x,0,0,DRK,n=14)
    p.tube([(-1.25,0,2.45),(1.25,0,2.45)],.025,STL,m=8)
@prop(('r',1.5,.8),1.2)
def barres_dips(p):
    for y in(-.3,.3):
        p.tube([(-.7,y,0),(-.7,y,1.15),(.7,y,1.15),(.7,y,0)],.03,OCR,bend=.12)
@prop(('r',1.9,1.1),1.1)
def banc_muscu(p):
    p.box(1.3,.34,.1,0,0,.42,RED,CLOTH,b=.045,seg=3); 
    for x in(-.5,.5): p.box(.07,.3,.42,x,0,0,DRK,b=.02)
    for y in(-.42,.42): p.cyl(.035,1.1,-.62,y,0,PETD,n=10)
    p.tube([(-.68,-.85,1.08),(-.68,.85,1.08)],.018,STL)
    for y in(-.72,-.65,.65,.72): p.cyl(.2,.05,-.68,y,1.08,DRK,axis='y',n=20,b=.015)
@prop(('c',.12),3.0)
def panier(p):
    p.cyl(.07,3.0,0,0,0,PETD,n=12); p.box(1.1,.05,.75,0,-.25,2.5,CRM,b=.03); p.box(.4,.01,.3,0,-.28,2.6,OCR,b=.004); p.tor(.23,.018,0,-.52,2.6,OCR,n=20,m=6); p.tube([(0,0,2.85),(0,-.24,2.85)],.04,PETD)
@prop(('c',1.1),1.0)
def arbre(p):
    p.lathe([(0,0),(1.0,0),(1.1,.06),(1.1,.4),(1.0,.45),(.9,.45),(.88,.34),(0,.36)],c=CON,layer=CONC,n=30)
    p.tube([(0,0,.3),(.04,.02,.9),(-.06,.05,1.5),(.05,0,2.0)],[.13,.1,.085,.05],'#6b4a33',WOOD,bend=0)
    p.tube([(-.04,.04,1.3),(-.35,.1,1.75)],[.05,.03],'#6b4a33',WOOD);p.tube([(0,.03,1.45),(.38,-.1,1.85)],[.05,.03],'#6b4a33',WOOD)
    for x,y,z,r in((0,0,2.35,.52),(-.42,.12,2.02,.38),(.45,-.1,2.1,.4),(.12,.3,2.05,.36),(-.1,-.3,2.1,.34)): p.sph(r,x,y,z,'#6f8f4e',CLOTH,sc=(1,1,.8),n=12)
@prop(('r',1.1,.8),1.9)
def distributeur(p):
    p.box(1.05,.75,1.85,0,0,.03,RED,b=.07,seg=3); p.box(.62,.02,1.2,-.14,-.375,.5,'#20393c',b=.03); 
    for z in range(4):
        for x in range(4): p.cyl(.05,.14,-.36+x*.15,-.36,.6+z*.27,[OCR,CRM,MNT,YEL][(x+z)%4],n=8,b=.01)
    p.box(.2,.02,.5,.34,-.38,.95,DRK,b=.01); p.box(.14,.01,.1,.34,-.395,1.3,MNT,b=0,emit=.9)
@prop(('r',2.9,1.3),1.0)
def gradin(p):
    for i in range(3): p.box(2.9,.44,.06,0,-.42+i*.42,.3+i*.32,WOD,WOOD,b=.025); 
    for x in(-1.2,0,1.2): p.tube([(x,-.45,0),(x,-.45,.3),(x,.42,.95),(x,.42,0)],.035,PETD)
@prop(('r',.8,.7),1.7)
def enceinte(p):
    p.box(.8,.65,1.65,0,0,.03,DRK,b=.07,seg=3)
    for z,r in((.5,.27),(1.12,.24)): p.tor(r,.03,0,-.33,z,STL,rot=(90,0,0),n=22,m=6); p.lathe([(r*.95,0),(r*.4,-.1),(0,-.06)],0,-.33,z,PETD,n=20,rot=(90,0,0)); 
    p.cyl(.03,.03,.28,-.33,1.5,MNT,axis='y',n=8,emit=1)
@prop(('r',2.0,.35),1.0)
def barriere(p):
    p.tube([(-.95,0,0),(-.95,0,.98),(.95,0,.98),(.95,0,0)],.035,YEL,bend=.1)
    for i in range(7): p.tube([(-.7+i*.233,0,.12),(-.7+i*.233,0,.98)],.014,STL,m=5)
    p.tube([(-.95,0,.12),(.95,0,.12)],.02,STL,m=6)
    for x in(-.7,.7): p.box(.08,.5,.05,x,0,0,DRK,b=.02)
@prop(('r',1.0,.5),1.0)
def gravats(p):
    rnd=random.Random(5)
    for i in range(16): p.box(rnd.uniform(.1,.35),rnd.uniform(.1,.3),rnd.uniform(.08,.25),rnd.uniform(-.5,.5),rnd.uniform(-.3,.3),0,rnd.choice([CON,STL,'#6d7a75']),CONC,b=.02,seg=1,rot=(rnd.uniform(-20,20),rnd.uniform(-20,20),rnd.uniform(0,180)))
@prop(('r',1.4,.8),.85)
def table_retournee(p):
    p.cyl(.72,.06,0,.0,.02,STL,n=28,rot=(78,0,0)); p.cyl(.06,.6,0,.5,.72,PETD,axis='y',n=10)
@prop(('r',.9,.9),1.0)
def fauteuil(p):
    p.cyl(.3,.05,0,0,.02,DRK,n=5); p.cyl(.04,.4,0,0,.05,STL,n=8); p.box(.62,.6,.14,0,0,.42,PETD,CLOTH,b=.065,seg=3); p.box(.6,.14,.75,0,.27,.52,PETD,CLOTH,b=.065,seg=3,rot=(-8,0,0))
    for x in(-.33,.33): p.box(.09,.45,.07,x,0,.68,OCR,CLOTH,b=.03)
@prop(('r',2.6,.9),.8)
def bureau_dir(p):
    p.box(2.4,.95,.08,0,0,.74,'#6b3f28',WOOD,b=.035); p.box(.5,.8,.72,-.85,0,.02,'#5a3320',WOOD,b=.03); p.box(.5,.8,.72,.85,0,.02,'#5a3320',WOOD,b=.03); p.box(.36,.28,.03,-.2,0,.83,CRM,CLOTH,b=.008); p.lathe([(.1,0),(.1,.03),(.02,.05),(.02,.3),(0,.3)],.75,.1,.82,YEL,n=16); p.sph(.15,.75,.02,1.16,'#2f6b5a',sc=(1.3,.8,.6),n=14,half=True); p.sph(.06,.75,.02,1.15,'#ffe2b8',n=8,emit=1)
@prop(('c',.45),2.4)
def pilier(p):
    p.lathe([(.5,0),(.5,.12),(.42,.2),(.38,.3),(.38,2.35),(.44,2.5),(.52,2.6),(.52,3.0),(0,3.0)],c=CON,layer=CONC,n=24); p.tor(.385,.02,0,0,1.15,OCR,n=24,m=6)
@prop(('c',.55),2.4)
def pilier_metal(p):
    p.lathe([(.5,0),(.5,.15),(.35,.22),(.3,.3),(.3,2.5),(.4,2.65),(.4,3.0),(0,3.0)],c=PETL,layer=METAL,n=20)
    for z in(.6,1.4,2.2): p.tor(.305,.035,0,0,z,PETD,n=20,m=6)
@prop(('r',1.2,1.2),1.6)
def ventilo_socle(p):
    p.box(1.2,.5,.3,0,0,0,DRK,b=.05); p.tor(.6,.09,0,0,.95,PETD,rot=(90,0,0),n=28)
    for i in range(3): p.tor(.18+i*.17,.012,0,-.1,.95,STL,rot=(90,0,0),n=22,m=5)
@prop(('r',1.0,.6),1.15)
def pupitre(p):
    p.lathe([(.32,0),(.32,.05),(.12,.12),(.1,.85),(.2,.92),(0,.92)],c=PETD,n=18); p.box(.9,.55,.08,0,0,.95,PET,b=.03,rot=(18,0,0)); p.box(.5,.3,.02,-.1,-.01,1.03,'#9fe8d2',b=.008,rot=(18,0,0),emit=.9); p.cyl(.05,.05,.3,-.02,1.03,RED,n=12,rot=(18,0,0),emit=.5)
@prop(('r',1.3,.12),2.0)
def miroir(p):
    p.cyl(.75,.08,0,0,1.15,PETD,axis='y',n=36,b=.03); p.cyl(.68,.03,0,-.05,1.15,'#cfe6e0',axis='y',n=36,b=0); p.tube([(-.4,0,0),(-.4,0,.55)],.05,DRK);p.tube([(.4,0,0),(.4,0,.55)],.05,DRK); p.box(1.1,.5,.08,0,0,0,DRK,b=.03)
def make(name):
    p=P(); f,foot,h=REG[name]; f(p); return p.data(),foot,h
