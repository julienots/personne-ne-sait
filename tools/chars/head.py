"""Stylised head: sculpt (SDF) + paint. Local head frame: metres, origin between the eyes, +Z face, +X left."""
import numpy as np
from sdf import *

def hexc(h):
    h=h.lstrip('#');return np.array([int(h[i:i+2],16) for i in (0,2,4)])/255.
def ss(a,b,x):
    t=np.clip((x-a)/(b-a+1e-12),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)
    if t.ndim==1:t=t[:,None]
    return a*(1-t)+b*t
def gauss(P,c,r):
    return np.exp(-(((P-np.asarray(c))/np.asarray(r))**2).sum(1))

HD=dict(  # defaults = Ilan-like young man
 skin='#D79B72',lip='#A9604B',blush='#C4694A',hair='#2A1C16',iris='#4A7A55',brow=None,
 cran=(.079,.086,.090),face=(.0605,.078,.064),jaw=.041,jawy=-.060,jawr=.022,chin=.0195,chiny=-.1005,chinz=.066,cheek=.024,cheekx=.043,full=.6,
 ex=.0335,ew=.0185,eu=.0122,el=.0080,tilt=5,lid=.24,browt=.0060,browy=.0205,browtilt=6,browlen=.026,browin=.0125,browbulge=.010,
 nosel=.034,nosew=.0125,nosez=.0225,noser=.0112,bridge=.0072,nosehook=0.0,mouthw=.0235,mouthy=-.0655,lipu=.0040,lipl=.0054,smile=.0024,
 ear=1.0,stubble=0,stubc='#3A3A44',age=0,fem=0,lash=0,socket=.0085,freckle=0,bags=0,scar=0,neckr=.052,scale=1.33)

def sculpt(m,H,O,part='skin',neck=None):
    """m Model, H params, O world position of the point between the eyes"""
    S=H['scale'];m.part(part,.003,.014);m.xf=(np.asarray(O,float),S,np.eye(3))
    m.ell((0,.040,-.014),H['cran'],k=0)
    m.ell((0,-.028,.024),H['face'],k=.03)
    jw=H['jaw'];jy=H['jawy'];jr=H['jawr'];cy=H['chiny'];cz=H['chinz'];cr=H['chin']
    for s in(1,-1):
        m.cone((s*jw,jy+.004,.004),(s*.012,cy+.003,cz-.012),jr,cr*.95,k=.035)
        m.cone((s*jw*1.02,jy+.004,.002),(s*.062,.0,-.006),jr*.85,.016,k=.03)
        m.ell((s*H['cheekx'],-.021,.050),(H['cheek'],H['cheek']*.85,H['cheek']*.8),k=.025)
    for s in(1,-1): m.ell((s*.034,-.050,.036),(.026+.006*H['full'],.032,.026+.012*H['full']),k=.03)     # full cheeks: no hollow
    m.ell((0,cy,cz-.004),(cr*1.15,cr*.82,cr*.9),k=.022)
    # brow ridge
    b=H['browbulge']
    m.cone((-.030,.021,.071),(.030,.021,.071),b,k=.02)
    # sockets
    ex=H['ex']
    for s in(1,-1):
        m.ell((s*(ex-.0005),-.001,.100),(.0225,.0135,.0165+H['socket']),op=SUB,k=.016)
    # eyeballs under lids
    for s in(1,-1):
        m.ell((s*ex,-.0005,.0635),(.0205,.0170,.0205),k=.004)
    # nose
    nl=H['nosel'];nz=H['nosez'];hk=H['nosehook']
    m.cone((0,.012,.0765),(0,-nl*.45,.0835+nz*.42+hk),H['bridge'],H['bridge']*1.12,k=.018)
    m.cone((0,-nl*.42,.0835+nz*.40+hk),(0,-nl,.079+nz),H['bridge']*1.1,H['noser'],k=.012)
    for s in(1,-1):
        m.ell((s*H['nosew'],-nl-.0025,.076+nz*.42),(H['noser']*.66,H['noser']*.70,H['noser']*1.0),k=.009)
        m.ell((s*H['nosew']*.52,-nl-.0115,.078+nz*.55),(.0032,.0035,.0045),op=SUB,k=.005)
    # muzzle and lips
    my=H['mouthy'];mw=H['mouthw']
    m.ell((0,my+.002,.062),(mw*1.25,.022,.024),k=.022)
    c=.0855
    def lipz(x): return c-.35*x*x/.024
    for s in(1,-1):
        m.chain([(0,my+.0040,lipz(0)),(s*mw*.33,my+.0050,lipz(mw*.33)+.0002),(s*mw*.95,my+H['smile'],lipz(mw)-.0010)],[H['lipu']*.9,H['lipu'],H['lipu']*.32],k=.006,n=5)
        m.chain([(0,my-.0058,lipz(0)-.0006),(s*mw*.45,my-.0050,lipz(mw*.45)-.0006),(s*mw*.9,my+H['smile']-.001,lipz(mw)-.0014)],[H['lipl'],H['lipl']*.9,H['lipl']*.25],k=.006,n=5)
        m.chain([(0,my-.0002,lipz(0)+.0052),(s*mw*.5,my+.0002,lipz(mw*.5)+.0048),(s*mw*1.0,my+H['smile'],lipz(mw)+.001)],.0004,op=EMB,k=.0016,h=-.0022,n=6)
        # nasolabial
        if H['age']: 
            m.chain([(s*.017,-nl-.002,.082),(s*.027,-nl-.018,.078),(s*(mw+.0055),my-.004,.070)],.0005,op=EMB,k=.0035,h=-.0028*H['age'],n=6)
            for yy in(.045,.056): m.chain([(-.035,yy,.078),(0,yy+.003,.086),(.035,yy,.078)],.0005,op=EMB,k=.003,h=-.0012*H['age'],n=6)
        # ears
        e=H['ear']
        q=m.xf;B=(np.array([s*.080,-.006,-.012]));R=rot(0,s*(28),0)@rot(-10,0,s*-8)
        W=(q[0]+q[1]*B,q[1]*e,R);m.xf=W
        m.ell((0,0,0),(.0062,.0290,.0185),k=.008)
        m.ell((0,-.020,.004),(.0060,.0115,.0095),k=.006)
        m.ell((s*.0075,.001,-.0015),(.0055,.0190,.0110),op=SUB,k=.004)
        m.ell((s*.0045,-.006,.011),(.0045,.0075,.0045),k=.004)
        m.xf=q
    m.xf=None
    # upper lid roll laid on the surface
    t=np.radians(H['tilt']);U=np.linspace(-.90,.88,9);v=H['eu']*(1-H['lid'])*np.sqrt(np.clip(1-abs(U)**2.3,0,1))+.0012;x=U*H['ew']
    X=x*np.cos(t)-v*np.sin(t)+ex;Y=x*np.sin(t)+v*np.cos(t);z=zfront(m,O,S,X,Y)
    m.xf=(np.asarray(O,float),S,np.eye(3))
    for s in(1,-1): m.chain(np.stack([s*X,Y,z-.0012],1),[.0004,.0014,.0021,.0025,.0026,.0025,.0021,.0014,.0004],k=.005)
    m.xf=None

def zfront(m,O,S,x,y,z0=.2):
    """local z of the current surface seen from the front (list of x,y)"""
    m.build();x=np.atleast_1d(np.asarray(x,float));y=np.atleast_1d(np.asarray(y,float))
    P=np.stack([x,y,np.full(len(x),z0)],1)*S+O
    T=march(m.O,m.B,P,np.repeat([[0,0,-1.]],len(P),0),z0*S*1.2)
    return z0-T/S
def brow_geo(m,H,O,part='brow'):
    S=H['scale'];xy=[]
    by=H['browy'];t=np.tan(np.radians(H['browtilt']));L=H['browlen'];bi=H['browin'];th=H['browt']
    B=np.array([(bi,by-.0010),(bi+L*.5,by+t*L*.62),(bi+L*.82,by+t*L*.72-.001),(bi+L*1.12,by+t*L*.30-.0035)])
    zz=zfront(m,O,S,B[:,0],B[:,1])
    m.part(part,.0015,.003);m.xf=(np.asarray(O,float),S,np.eye(3))
    for s in(1,-1):
        pts=[(s*B[i,0],B[i,1],zz[i]+[.0004,.0006,.0004,-.0003][i]) for i in range(4)]
        m.chain(pts,[th*.78,th*.95,th*.7,th*.25],n=9,flat=(1,.62),up=(0,0,1),k=.0025)
    m.xf=None

def paint_skin(H,p,n,aa=.0004):
    """p local head coordinates (metres unscaled), n normals -> sRGB"""
    sk=hexc(H['skin']);N=len(p);c=np.repeat(sk[None],N,0)
    x,y,z=p.T;ax=abs(x);fr=ss(.0,.045,z)
    bl=hexc(H['blush'])
    # painted temperature zones
    c=mix(c,sk*np.array([1.05,1.045,1.0]),fr*ss(.02,.05,y)*.8)
    q=np.stack([ax,y,z],1)
    c=mix(c,bl,.36*gauss(q,(.044,-.026,.066),(.020,.017,.03)))
    c=mix(c,bl,.42*gauss(q,(0,-H['nosel'],.1),(.015,.012,.03)))
    c=mix(c,bl*.95,.38*ss(.076,.084,ax)*ss(.03,-.0,abs(y+.006)-.02))
    c=mix(c,sk*np.array([.80,.72,.72]),.55*gauss(q,(H['ex']-.002,.006,.085),(.021,.0135,.05)))
    if H['bags']: c=mix(c,sk*np.array([.72,.62,.66]),H['bags']*.6*gauss(q,(H['ex'],-.013,.085),(.014,.0045,.05)))
    # under chin / nose shadow
    c=mix(c,sk*np.array([.72,.60,.58]),.25*gauss(q,(0,-H['nosel']-.012,.09),(.014,.0045,.03)))
    c=mix(c,sk*np.array([.78,.68,.66]),.45*gauss(q,(0,H['mouthy']-.0165,.085),(.016,.005,.03)))
    if H['stubble']:
        st=hexc(H['stubc'])
        w=ss(-.030,-.052,y+.10*np.maximum(0,ax-.04)*0)*ss(-.02,.012,z)
        w=np.maximum(w*ss(.0085,.0125,np.sqrt(((ax)/2.7)**2+(y-H['mouthy']-.001)**2)*1.0),0)
        w=np.maximum(w,ss(.066,.074,ax)*ss(.004,-.03,y)*ss(-.008,.004,z)*.8)
        c=mix(c,sk*.45+st*.35,H['stubble']*.62*w)
    if H['freckle']:
        rng=np.random.default_rng(5);F=np.zeros(N)
        for i in range(46):
            fx=rng.normal(0,.027);fy=-.022+rng.normal(0,.0065)-abs(fx)*.05;r=rng.uniform(.0008,.0014)
            F=np.maximum(F,ss(r+aa,r-aa,np.hypot(x-fx,y-fy))*fr)
        c=mix(c,sk*np.array([.74,.52,.40]),F*.75*H['freckle'])
    # lips
    my=H['mouthy'];mw=H['mouthw'];lp=hexc(H['lip'])
    u=ax/mw;ym=my+H['smile']*u**2
    up=ym+(H['lipu']*1.62)*np.sqrt(np.clip(1-u**2.2,0,1))*(1-.22*np.exp(-(u/.13)**2));lo=ym-(H['lipl']*1.75)*np.sqrt(np.clip(1-u**2.4,0,1))
    L=ss(-aa*2,aa*2,np.minimum(up-y,y-lo))*(u<1)*(z>.04)
    c=mix(c,mix(lp*.88,lp*1.08,ss(ym-.001,ym-.006,y)),L*(.86 if H['fem'] else .62))
    ln=ss(.0014,.0004,abs(y-ym-.0002))*ss(1.10,.92,u)*(z>.04)
    c=mix(c,lp*np.array([.42,.33,.33]),ln*.9)
    if H['age']:
        g=np.exp(-((ax-(H['ex']+.026))/.006)**2)*np.exp(-((np.abs(y+.001-(ax-H['ex']-.021)*np.array([.0]))-.0045)/.0009)**2)
        c=mix(c,sk*np.array([.68,.56,.54]),.5*H['age']*g*(z>.02))
    # nostrils
    c=mix(c,sk*np.array([.35,.22,.22]),.8*gauss(q,(H['nosew']*.52,-H['nosel']-.0093,.0775+H['nosez']*.55),(.0034,.0024,.0075)))
    # eyes
    t=np.radians(H['tilt'])
    for s in(1,-1):
        X=s*x-H['ex'];Y=y
        a=X*np.cos(t)+Y*np.sin(t);b=-X*np.sin(t)+Y*np.cos(t)
        near=(z>.046)&(abs(a)<H['ew']*1.6)&(abs(b)<.03)
        if not near.any():continue
        a=a[near];b=b[near];nn=near.nonzero()[0]
        w=H['ew'];uu=np.clip(abs(a)/w,0,1.3)
        base=np.sqrt(np.clip(1-uu**2.3,0,1))
        sk_=a/w
        vu=(H['eu']*(1-H['lid']))*base*(1+.10*sk_); vl=-H['el']*base*(1+.14*sk_)
        ins=np.minimum(vu-b,b-vl);ins=np.where(uu<1,ins,-1)
        E=ss(-aa,aa,ins)
        cc=c[nn]
        # crease above lid
        cr=vu+.0046*np.sqrt(np.clip(1-(uu/1.12)**2.4,0,1))
        cc=mix(cc,sk*np.array([.62,.47,.44]),.55*np.exp(-((b-cr)/.0010)**2)*ss(1.0,.75,uu))
        # lashes / lid line
        th=(.0020+.0016*H['lash'])*(1+.35*sk_)
        wing=ss(1.10,1.0,uu)*np.where(sk_<-.9,0,1)
        ub=np.where(uu<1,vu,(uu-1)*.004*H['lash'])
        ll=ss(-aa,aa,np.minimum(b-ub+.0009,ub+th*np.clip(1.12-uu**3*.65,0,2)-b))*wing
        # eyeball
        dark=hexc('#1c1214')
        white=np.array([.955,.935,.91]);W=np.repeat(white[None],len(a),0)
        W=mix(W,np.array([.70,.62,.63]),.75*ss(vu-.0055,vu-.0002,b))
        W=mix(W,np.array([.80,.70,.68]),.6*ss(.72,1.0,uu))
        W=mix(W,np.array([.86,.55,.48]),.8*np.exp(-(((a+w*.93)/.0022)**2+(b/.0028)**2)))
        ic=hexc(H['iris']);ri=.0099*(w/.0185);ia=a+.0008;ib=b-.0006
        r=np.hypot(ia,ib)
        I=mix(np.repeat(ic[None],len(a),0)*.72,np.clip(ic*1.55+.10,0,1),ss(.35,-.75,ib/ri)*ss(.25,.7,r/ri))
        I=mix(I,ic*.32,ss(.74,.98,r/ri))
        ang=np.arctan2(ib,ia);I=I*(1+.10*np.sin(ang*13+3*np.sin(ang*5))*ss(.35,.6,r/ri)*ss(1,.8,r/ri))[:,None]
        I=mix(I,np.array([.035,.03,.04]),ss(.50+aa/ri*1.2,.50-aa/ri*1.2,r/ri))
        W=mix(W,I,ss(ri+aa*1.3,ri-aa*1.3,r))
        W=mix(W,W*.52,.85*ss(vu-.0050,vu+.0003,b))
        hx=x[nn]-s*H['ex'] # highlights on the same side for both eyes
        h1=np.hypot((hx-.0036)/1.0,(b-.0040)/1.12);h2=np.hypot(hx+.0036,b+.0036)
        W=mix(W,np.ones(3),ss(.0025+aa,.0025-aa,h1));W=mix(W,np.ones(3),.65*ss(.0012+aa,.0012-aa,h2))
        cc=mix(cc,W,E)
        cc=mix(cc,sk*np.array([.50,.33,.31]),.65*ss(.0012,.0003,abs(b-vl+.0003))*(uu<.985)*ss(-.9,.2,sk_))
        cc=mix(cc,dark,ll*.93)
        c[nn]=cc
    return c
