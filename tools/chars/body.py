"""parametric body / clothes blocks. All functions add ops to the Model in world space (T-pose)."""
import numpy as np
from sdf import *
from skel import IX
V3=lambda *a:np.array(a,float)
class Rig:
    """joint access"""
    def __init__(s,T): s.T=T
    def __call__(s,n,sd=None): return s.T[IX[n if sd is None else n+('_l' if sd>0 else '_r')]].copy()

def lerp(a,b,t):return a+(b-a)*t
def torso(m,J,B,infl=0,k=.05,z=0):
    """B: cw,cd,ww,wd,hw,hd,belly,bust,sh(yoke radius)"""
    p,s1,s2,s3,n=[J(x)[1] for x in('pelvis','spine_01','spine_02','spine_03','neck_01')];ua=J('upperarm_l')
    i=infl;to=(n-p)/.571
    m.ell((0,s3-.004*to,-.016+z),(B['cw']+i,.190*to+i,B['cd']+i),k=0)
    m.cone((-ua[0]*.72,ua[1]-.014,-.050+z),(ua[0]*.72,ua[1]-.014,-.050+z),B['sh']+i,k=.05)
    for s in(1,-1):
        pe=B.get('pec',.035);m.ell((s*B['cw']*.46,s3+.055*to,pe+z),(B['cw']*.56+i,.070*to+i,B['cd']*.42+i),k=.05)       # pecs
        m.ell((s*B['cw']*.66,s3+.030*to,-.060+z),(B['cw']*.42+i,.10*to+i,B['cd']*.50+i),k=.06)       # lats
    m.ell((0,s1+.050*to,.004+z),(B['ww']+i,.165*to+i,B['wd']+i),k=k)
    m.ell((0,p+.022*to,-.008+z),(B['hw']+i,.118*to+i,B['hd']+i),k=k)
    if B.get('belly'): b=B['belly'];m.ell((0,s1+.03*to,.035+z),(B['ww']*.93+i,.145*to+i,B['wd']*.75+b+i),k=.06)
    if B.get('bust'):
        for s in(1,-1): m.ell((s*.066,s3+.012*to,.066+z),(.058+i,.060+i,B['bust']+i),k=.045)
def seat(m,J,B,i=0,k=.04):
    for s in(1,-1):
        t=J('thigh',s);m.ell((s*.068,t[1]-.012,-.062),(.080+i,.092+i,.068+i),k=k)
def slab(m,J,part=None):
    """keeps the two legs apart below the crotch"""
    if part:m.part(part)
    c=J('thigh_l')[1]-.135;m.box((0,c/2-.05,0),(.0075,c/2+.05,.35),r=.005,op=SUB,k=.022)
def neck(m,J,r=.052,O=None,k=.03):
    n=J('neck_01');h=J('Head')
    m.cone((0,n[1]-.045,-.028),(0,h[1]+.075,.004),r*1.08,r,k=k)
    for s in(1,-1): 
        m.cone((s*.012,n[1]-.028,.030),(s*r*1.05,h[1]+.070,-.012),.009,.012,k=.03)     # sternomastoid
        m.cone((s*.030,h[1]+.0,-.040),(s*r*2.0,n[1]-.036,-.052),r*.62,r*.55,k=.04)           # traps
def arm(m,J,s,A,part_k=.02):
    """bare muscular arm. A: dl,bi,tr,el,fa,wr"""
    u,e,h=J('upperarm',s),J('lowerarm',s),J('hand',s);L=abs(e[0]-u[0]);d=V3(s,0,0)
    m.cone(u-d*.030+V3(0,-.004,0),u+d*L*.20,A['dl']*.95,A['dl']*.86,k=.035)
    m.ell(u+d*L*.13+V3(0,.014,0),(L*.36,A['dl']*.86,A['dl']*.99),k=.02)
    m.cone(u+d*L*.15,e,A['bi']*.80,A['el'],k=.02)
    m.ell(u+d*L*.58+V3(0,.004,.017),(L*.33,A['bi']*.86,A['bi']*.86),k=.016)
    m.ell(u+d*L*.50+V3(0,-.006,-.018),(L*.38,A['tr']*.90,A['tr']*.86),k=.018)
    m.cone(e-d*.01,h-d*.012,A['el'],A['wr'],k=.02)
    L2=abs(h[0]-e[0])
    m.ell(e+d*L2*.26+V3(0,.006,.010),(L2*.33,A['fa'],A['fa']*.94),k=.02)
    m.ell(e+d*L2*.28+V3(0,-.004,-.010),(L2*.33,A['fa']*.86,A['fa']*.86),k=.02)
def arm_xl(m,J,s,A):
    """bras de force : chaque chef musculaire est un volume a part, joints serres pour garder les sillons"""
    u,e,h=J('upperarm',s),J('lowerarm',s),J('hand',s);L=abs(e[0]-u[0]);L2=abs(h[0]-e[0]);d=V3(s,0,0);D,B,T,F=A['dl'],A['bi'],A['tr'],A['fa']
    m.cone(u-d*.040,u+d*L*.22,D*.86,D*.70,k=.040)
    m.ell(u+d*L*.10+V3(0,.022,.002),(L*.36,D*.84,D*.74),k=.014)                 # deltoide moyen
    m.ell(u+d*L*.05+V3(0,-.004,D*.50),(L*.34,D*.66,D*.56),R=rot(0,0,-14*s),k=.011)   # anterieur
    m.ell(u+d*L*.05+V3(0,-.002,-D*.50),(L*.34,D*.66,D*.56),R=rot(0,0,-14*s),k=.011)  # posterieur
    m.cone(u+d*L*.15,e,B*.62,A['el'],k=.016)
    m.ell(u+d*L*.60+V3(0,.012,B*.40),(L*.33,B*.74,B*.68),k=.010)                    # biceps, chef long
    m.ell(u+d*L*.62+V3(0,-B*.34,B*.38),(L*.30,B*.56,B*.58),k=.009)                  # biceps, chef court
    m.ell(u+d*L*.52+V3(0,.010,-T*.48),(L*.38,T*.72,T*.68),k=.010)                   # triceps, vaste externe
    m.ell(u+d*L*.48+V3(0,-T*.46,-T*.34),(L*.39,T*.62,T*.66),k=.010)                 # triceps, longue portion
    m.ell(u+d*L*.80+V3(0,.010,.002),(L*.18,B*.60,B*.50),k=.010)                     # brachial
    m.cone(e-d*.01,h-d*.012,A['el'],A['wr'],k=.018)
    m.ell(e+d*L2*.18+V3(0,F*.22,F*.34),(L2*.36,F*.66,F*.62),k=.011)                 # long supinateur
    m.ell(e+d*L2*.27+V3(0,F*.18,-F*.30),(L2*.35,F*.68,F*.64),k=.010)                # extenseurs
    m.ell(e+d*L2*.27+V3(0,-F*.32,F*.04),(L2*.36,F*.66,F*.76),k=.011)                # flechisseurs
def torso_xl(m,J,B,abs_=True):
    """muscles du tronc poses sur torso() : pectoraux, dorsaux, trapezes, lombaires, abdominaux"""
    s1,s3,n=J('spine_01')[1],J('spine_03')[1],J('neck_01')[1];ua=J('upperarm_l');cw,cd=B['cw'],B['cd'];hy=J('Head')[1]
    for s in(1,-1):
        m.ell((s*cw*.46,s3+.050,cd*.66),(cw*.53,.080,cd*.44),R=rot(0,s*20,s*7),k=.013,h=0)               # grand pectoral
        m.ell((s*cw*.44,s3+.098,cd*.46),(cw*.56,.048,cd*.42),R=rot(0,s*20,s*10),k=.022)                  # faisceau claviculaire
        m.ell((s*cw*.86,s3-.020,-cd*.34),(cw*.36,.165,cd*.56),R=rot(0,0,-s*15),k=.030)                    # grand dorsal
        m.ell((s*cw*.44,s3+.066,-cd*.80),(cw*.40,.084,cd*.30),R=rot(0,0,s*16),k=.015)                     # rhomboides, infra-epineux
        m.ell((s*cw*.24,s1+.060,-cd*.60),(cw*.17,.150,cd*.25),k=.030)                                      # lombaires
        m.cone((s*.030,hy-.012,-.036),(s*ua[0]*.80,ua[1]+.040,-.040),.040,.046,k=.030)                       # trapeze superieur
        for q in range(3):m.ell((s*(cw*.70-q*.016),s3-.058-q*.034,cd*(.40-.03*q)),(.030,.019,.036),R=rot(0,s*30,s*28),k=.020)   # dentele
        if abs_:
            for q,(y,w,h) in enumerate(((.128,.040,.024),(.080,.041,.025),(.030,.039,.025),(-.030,.034,.034))):
                m.ell((s*.036,s1+y,B['wd']-.0075-.002*q),(w,h,.021),k=.012)
            m.ell((s*B['ww']*.80,s1+.040,.030),(.036,.105,.066),R=rot(0,0,s*8),k=.018)                     # obliques
def hand(m,J,s,r=1.,part_k=.012,wr=.026):
    """open relaxed hand, palm down; r = thickness"""
    h=J('hand',s);k1=J('middle_01',s);i1=J('index_01',s);p1=J('pinky_01',s);d=V3(s,0,0)
    L=abs(k1[0]-h[0]);cz=(i1[2]+p1[2])/2;wz=(i1[2]-p1[2])/2
    m.cone(h-d*.03,h+d*L*.25,wr,.024*r,k=.02,flat=(1,1.15),up=(0,0,1))
    m.box(h+d*L*.56+V3(0,-.001,cz-h[2]),(L*.50,.0175*r,wz+.0130*r),r=.0175*r,k=.022)
    m.ell(h+d*L*.42+V3(0,-.010,wz*.55),(L*.38,.0165*r,.019*r),k=.014)          # thenar
    m.ell(h+d*L*.40+V3(0,-.008,cz-h[2]-wz*.65),(L*.36,.0145*r,.016*r),k=.014)
    for f,rr in(('index',.0128),('middle',.0134),('ring',.0128),('pinky',.0114)):
        a,b,c=[J(f+'_0%d'%q,s) for q in(1,2,3)];e=c+(c-b)*(.80 if f!='pinky' else .95)
        rr*=r
        m.cone(a-d*.022,b,rr*1.02,rr,k=.0035);m.cone(b,c,rr,rr*.93,k=.002);m.cone(c,e,rr*.93,rr*.80,k=.002)
        m.ell(b+V3(0,rr*.25,0),(rr*.85,rr*.85,rr*.95),k=.004)
        m.ell(a+V3(0,rr*.42,0),(rr*1.05,rr*.8,rr*.9),k=.009)
    a,b,c=[J('thumb_0%d'%q,s) for q in(1,2,3)];e=c+(c-b)*.62
    m.cone(a-(b-a)*.25,b,.0185*r,.0158*r,k=.014);m.cone(b,c,.0158*r,.0146*r,k=.003);m.cone(c,e,.0148*r,.0118*r,k=.002)
def sleeve(m,J,s,t0,t1,r,k=.03,cuff=None,folds=1,seed=0):
    """t in 0..2 along upper(0-1) and lower(1-2) arm. r=[shoulder,elbow,end]"""
    u,e,h=J('upperarm',s),J('lowerarm',s),J('hand',s);d=V3(s,0,0)
    f=lambda t: lerp(u,e,t) if t<=1 else lerp(e,h,t-1)
    ts=[t for t in np.linspace(t0,t1,5)];rs=np.interp(ts,[0,1,2],r)
    m.cone(u-d*.045+V3(0,-.012,0),u+d*.05,r[0]*1.02,r[0]*.97,k=k)
    m.chain([f(t) for t in ts],rs,k=.02)
    L=abs(e[0]-u[0])
    if folds:
        for c,a in((u+d*.045,.0060),(e,.0078),(lerp(e,h,.80),.0055)):
            if (c[0]-u[0])*s/L>t1+.1 and t1<1.2:continue
            m.noise(a*folds,(.034,.075,.10),c,(.105,.13,.13),rot(0,0,18*s),True,seed+int(abs(c[0])*50))
    if cuff:
        c=f(t1);m.torus(c,cuff[0]-cuff[1]*.6,cuff[1],R=rot(0,0,90),k=.006)
def trousers(m,J,s,r,end=.085,k=.035,folds=1,seed=0):
    """r=[hip,thigh,knee,shin,cuff]"""
    t,c,f=J('thigh',s),J('calf',s),J('foot',s)
    a=V3(t[0],t[1]-.02,-.008);b=lerp(t,c,.45)+V3(s*.004,0,.004);kn=c+V3(0,0,.004);sh=lerp(c,f,.45)+V3(0,0,-.018);e=V3(f[0],end,f[2]+.004)
    m.chain([a,b,kn,sh,e],r,k=k,n=9)
    if folds:
        for cc,am,rz in((V3(t[0]+s*.02,t[1]-.06,.02),.0068,-32*s),(kn+V3(0,-.015,0),.0085,12*s),(V3(e[0],e[1]+.055,e[2]),.0095,-8*s)):
            m.noise(am*folds,(.13,.036,.13),cc,(.16,.12,.17),rot(0,0,rz),True,seed+int(cc[1]*40)+(3 if s>0 else 0))
def boot(m,J,s,w=1.,top=.17,r=.058,foot=1.08):
    b=J('ball',s);f=J('foot',s);x=b[0];F=foot
    hz=f[2]-.040*F;tz=b[2]+.050*F
    m.cone((x,top,f[2]+.002),(x,.062,f[2]+.004),r,r*.90*w,k=.01)
    m.cone((x,.046*F,hz),(x,.040*F,hz+.09),.044*w*F,.043*w*F,k=.03)
    m.cone((x,.044*F,hz+.03),(x+s*.004,.036*F,tz),.045*w*F,.044*w*F,k=.02,flat=(1.08,1),up=(0,1,0))
    m.ell((x+s*.004,.050*F,tz-.010),(.048*w*F,.034*F,.056*F),k=.012)             # toe cap
    m.torus((x,top-.004,f[2]+.002),r-.004,.0095,k=.006)
    for q in range(4):                                                      # laces
        y=.082+.020*q;z=f[2]+r*.93+ (0.030-.013*q if q<3 else .0)
        m.cone((x-.018,y,z),(x+.018,y,z),.0042,k=.003)
    m.plane((0,0.002,0),(0,-1,0),k=.012)
def sole(m,J,s,w=1.,foot=1.08):
    b=J('ball',s);f=J('foot',s);x=b[0];F=foot
    hz=f[2]-.044*F;tz=b[2]+.055*F
    m.cone((x,.012,hz),(x+s*.003,.012,tz),.046*w*F,.050*w*F,k=.006,flat=(1.05,1),up=(0,1,0))
    m.plane((0,.024,0),(0,1,0),k=.006);m.plane((0,0,0),(0,-1,0),k=.005)

def skirt(m,J,top,hem,r0,r1,flat=.74,z=-.006,z1=None,k=.04,notch=0,vent=0,folds=.006,seed=0):
    """solid skirt of a coat (closed below) : the legs are hidden inside"""
    z1=z if z1 is None else z1
    m.cone((0,top,z),(0,hem+.0,z1),r0,r1,flat=(1,flat),up=(0,0,1),k=k);m.plane((0,hem,0),(0,-1,0),k=.012)
    if notch:m.chain([(0,top-.02,z+r0*flat+.012),(0,(top+hem)/2,(z+z1)/2+(r0+r1)/2*flat+.012),(0,hem-.02,z1+r1*flat+.012)],[.008,.022,.040],op=SUB,k=.02,n=6)
    if vent:m.chain([(0,lerp(top,hem,.45),(z+z1)/2-(r0+r1)/2*flat-.010),(0,hem-.02,z1-r1*flat-.012)],[.006,.030],op=SUB,k=.016)
    if folds:
        h=top-hem;m.noise(folds,(.060,h*1.5,.060),(0,hem+h*.25,z),(r1*1.7,h*.75,r1*1.7),None,False,seed)
def collar_ring(m,c,r,t,h,tilt=8,flat=.92,k=.006):
    m.torus(c,r,t,R=rot(tilt,0,0),scale=(1,h/t,flat),k=k)
