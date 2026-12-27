"""hand-keyed clips: poses described by IK targets, interpolated in parameter space"""
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator,CubicSpline
import skel
from skel import NAMES,PAR,RQ,RT,IX
from anims import Clip,FPS,from_local,lib,l1,l2,fk
V=lambda *a:np.array(a,float)
def nz(v):return v/(np.linalg.norm(v)+1e-12)
def eul(e):return R.from_euler('yxz',[e[1],e[0],e[2]],degrees=True).as_matrix()     # e=(pitch forward+, yaw left+, roll to the right-)
FING=[n for n in NAMES if n.split('_')[0] in('index','middle','ring','pinky','thumb')]
def _loc(W):
    return np.array([W[i] if p<0 else W[p].T@W[i] for i,p in enumerate(PAR)])
REST=_loc(RQ)
_f=lib(l1,'Punch_Jab').local();FIST=_f[0];_i=lib(l1,'Idle_Loop').local();RELAX=_i[0]
_sl=lambda a,b,t:(R.from_matrix(a)*R.from_rotvec((R.from_matrix(a).inv()*R.from_matrix(b)).as_rotvec()*t)).as_matrix()
class Sk:
    def __init__(s,T=RT,ls=1.):s.T=T;s.LT=skel.local_translations(T);s.ls=ls
CAN=Sk()
def louis():return ilan('louis')
def ilan(who='ilan'):
    from cast import CAST
    T=skel.skeleton(**CAST[who].skelp);return Sk(T,T[IX['pelvis']][1]/RT[IX['pelvis']][1])
DEF=dict(pel=V(0,0,0),prot=V(0,0,0),spine=V(0,0,0),head=V(0,0,0),
 hl=V(.26,.90,.05),hr=V(-.26,.90,.05),el=V(.3,-.2,-1),er=V(-.3,-.2,-1),fl=V(0,-1,.12),fr=V(0,-1,.12),nl=V(-1,0,0),nr=V(1,0,0),cl=V(0,0),cr=V(0,0),
 al=V(.10,.104,-.03),ar=V(-.10,.104,-.03),kl=V(.10,0,1),kr=V(-.10,0,1),tl=V(0,8,0),tr=V(0,-8,0),toel=0.,toer=0.,fistl=0.,fistr=0.,relax=1.)
def solve(k,q):
    """one pose -> world rotations, pelvis position"""
    T,LT=k.T,k.LT;W=np.zeros((len(NAMES),3,3));X=np.zeros((len(NAMES),3));W[0]=RQ[0]
    pel=T[IX['pelvis']]+q['pel'];X[IX['pelvis']]=pel;D={}
    Rp=eul(q['prot']);acc=Rp;D['pelvis']=Rp
    for n in('spine_01','spine_02','spine_03'):acc=acc@eul(q['spine']/3);D[n]=acc
    D['neck_01']=acc@eul(q['head']*.4);D['Head']=D['neck_01']@eul(q['head']*.6)
    for s,sg in(('l',1),('r',-1)):
        c=q['c'+s];D['clavicle_'+s]=acc@eul((0,-sg*c[1],sg*c[0]))
    def place(n):
        i=IX[n];p=PAR[i];W[i]=D[n]@RQ[i]
        if n!='pelvis':X[i]=X[p]+W[p]@LT[i]
    for n in('pelvis','spine_01','spine_02','spine_03','neck_01','Head','clavicle_l','clavicle_r'):place(n)
    def frame(d,n):n=nz(n-d*(n@d));return np.stack([d,n,np.cross(d,n)],1)
    def limb(a,b,c,tgt,pole,r0,n0):
        ia,ib,ic=IX[a],IX[b],IX[c];p=PAR[ia];A=X[p]+W[p]@LT[ia];X[ia]=A
        L1=np.linalg.norm(T[ib]-T[ia]);L2=np.linalg.norm(T[ic]-T[ib]);d=tgt-A;L=np.linalg.norm(d);L_=np.clip(L,abs(L1-L2)+.02,(L1+L2)*.9985);u=d/L
        po=nz(pole-u*(pole@u));ca=(L1*L1+L_*L_-L2*L2)/(2*L1*L_);kn=A+u*L1*ca+po*L1*np.sqrt(max(0,1-ca*ca));e=A+u*L_
        d1=nz(kn-A);d2=nz(e-kn);n=np.cross(d1,d2)
        if np.linalg.norm(n)<1e-3:n=np.cross(d1,-po)
        r1=nz(T[ib]-T[ia]);r2=nz(T[ic]-T[ib])
        D[a]=frame(d1,n)@frame(r1,n0).T;D[b]=frame(d2,n)@frame(r2,n0).T;W[ia]=D[a]@RQ[ia];X[ib]=X[ia]+W[ia]@LT[ib];W[ib]=D[b]@RQ[ib];X[ic]=X[ib]+W[ib]@LT[ic];return d2
    for s,sg in(('l',1),('r',-1)):
        d2=limb('upperarm_'+s,'lowerarm_'+s,'hand_'+s,q['h'+s],q['e'+s],None,V(0,-sg,0))
        f=nz(q['f'+s]);H=frame(f,q['n'+s])@frame(V(sg,0,0),V(0,-1,0)).T;D['hand_'+s]=H
        # share the wrist twist with the forearm
        rel=H@D['lowerarm_'+s].T;rv=R.from_matrix(rel).as_quat();ang=2*np.arctan2(rv[:3]@d2,rv[3]);ang=(ang+np.pi)%(2*np.pi)-np.pi
        ib=IX['lowerarm_'+s];W[ib]=R.from_rotvec(d2*ang*.55).as_matrix()@W[ib];W[IX['hand_'+s]]=H@RQ[IX['hand_'+s]];X[IX['hand_'+s]]=X[ib]+W[ib]@LT[IX['hand_'+s]]
        limb('thigh_'+s,'calf_'+s,'foot_'+s,q['a'+s],q['k'+s],None,V(1,0,0))
        F=eul(q['t'+s]);W[IX['foot_'+s]]=F@RQ[IX['foot_'+s]];W[IX['ball_'+s]]=F@eul((q['toe'+s],0,0))@RQ[IX['ball_'+s]]
        for n in FING:
            if n.endswith('_'+s):
                i=IX[n];b=_sl(REST[i],RELAX[i],q['relax']);W[i]=W[PAR[i]]@_sl(b,FIST[i],float(q['fist'+s]))
    return W,pel
def flat(q):return np.concatenate([np.atleast_1d(np.asarray(q[k],float)) for k in DEF])
def unflat(v):
    o={};i=0
    for k,d in DEF.items():
        n=np.size(d);o[k]=v[i:i+n] if np.ndim(d) else v[i];i+=n
    return o
def make(dur,keys,k=CAN,loop=False,mod=None,smooth=False,**meta):
    """keys: [(t, overrides)] each key inherits the previous one"""
    q=dict(DEF);ts=[];vs=[]
    for t,o in keys:
        q={**q,**{a:np.asarray(b,float) if np.ndim(b) else float(b) for a,b in o.items()}};ts.append(t);vs.append(flat(q))
    n=int(round(dur*FPS))+1;t=np.linspace(0,dur,n);vs=np.array(vs)
    if len(ts)==1:Y=np.repeat(vs,n,0)
    elif smooth:Y=CubicSpline(ts,vs,bc_type='periodic' if loop else 'natural')(t)
    else:Y=PchipInterpolator(ts,vs)(np.clip(t,ts[0],ts[-1]))
    W=[];P=[]
    for i in range(n):
        p=unflat(Y[i].copy())
        if mod:mod(p,t[i],t[i]/dur*2*np.pi)
        w,x=solve(k,p);W.append(w);P.append(x/k.ls)
    W=np.array(W);P=np.array(P)
    if loop:W[-1]=W[0];P[-1]=P[0]
    return Clip(W,P,loop,**meta)
sin,cos=np.sin,np.cos
def sym(o):
    """mirror the left entries to the right"""
    for a in('h','e','f','n','a','k'):
        if a+'l' in o and a+'r' not in o:o[a+'r']=np.asarray(o[a+'l'],float)*V(-1,1,1)
    for a in('c','fist','toe'):
        if a+'l' in o and a+'r' not in o:o[a+'r']=o[a+'l']
    if 'tl' in o and 'tr' not in o:o['tr']=np.asarray(o['tl'],float)*V(1,-1,-1)
    return o
def legs(k,pel,hip,knee,ab=4,s=1,yaw=0):
    """ankle position from hip / knee flexion angles (degrees)"""
    T=k.T;a=T[IX['thigh_l']].copy();a[0]*=s;h,kn,b=np.radians([hip,knee,ab]);A=a+np.asarray(pel)
    L1=np.linalg.norm(T[IX['calf_l']]-T[IX['thigh_l']]);L2=np.linalg.norm(T[IX['foot_l']]-T[IX['calf_l']])
    return A+L1*V(s*sin(b),-cos(h)*cos(b),sin(h))+L2*V(s*sin(b),-cos(h-kn)*cos(b),sin(h-kn))
def add(C):
    il=ilan();T=il.T
    # ------------------------------------------------------------ bar work (bar at y=2.45, z=0 ; hero proportions)
    BAR=2.45;gw=.255;wz=-.018;wy=BAR-.088      # wrist under / behind the bar
    sh0=T[IX['upperarm_l']]-T[IX['pelvis']];Larm=(T[IX['hand_l']]-T[IX['upperarm_l']])[0]
    def bar(p,wrist=V(0,0,0)):return sym(dict(hl=V(gw,wy,wz)+wrist))
    hang=wy-Larm*.985-.035-T[IX['upperarm_l']][1]     # pelvis offset for straight arms (clavicles up)
    grip=dict(nl=V(0,.12,1),nr=V(0,.12,1),fl=V(0,1,.10),fr=V(0,1,.10),fistl=.80,fistr=.80,relax=0.)
    def leg(pel,h,kn,ab=3,tp=38,h2=None,kn2=None):
        return dict(al=legs(il,pel,h,kn,ab,1),ar=legs(il,pel,h if h2 is None else h2,kn if kn2 is None else kn2,ab,-1),tl=V(tp+kn-h,4,0),tr=V(tp+(kn if kn2 is None else kn2)-(h if h2 is None else h2),-4,0),kl=V(.12,0,1),kr=V(-.12,0,1))
    def P(y,z,prot,spine,head,cl,el,h=4,kn=16,**k):
        pel=V(0,hang+y,z);return {**grip,**bar(0),**leg(pel,h,kn,**k),'pel':pel,'prot':V(prot,0,0),'spine':V(spine,0,0),'head':V(head,0,0),'cl':V(*cl),'cr':V(*cl),'el':V(*el),'er':V(-el[0],el[1],el[2])}
    H0=P(0,-.010,2,-4,-6,(26,0),(.45,-1,.55),4,14)
    def sway(p,t,w):
        d=V(.006*sin(w),.004*cos(2*w),.016*sin(w));p['pel']=p['pel']+d;p['prot']=p['prot']+V(1.6*sin(w+.5),0,.8*sin(w));p['spine']=p['spine']+V(1.5*sin(2*w),0,0)
        for s in 'lr':p['a'+s]=p['a'+s]+d+V(0,0,.030*sin(w-.7))
    C['pullup_hang']=make(2.6,[(0,H0)],il,True,sway,bar=[BAR,0.0],for_char='ilan')
    H1=P(.030,-.020,3,-6,-8,(8,-6),(.50,-1,.45),5,18)                    # scapular pull first
    H2=P(.310,-.075,7,-13,-12,(2,-10),(.60,-1,.18),8,26)
    H3=P(.580,-.115,9,-17,-6,(-2,-13),(.62,-1,-.02),10,34)             # chin over the bar
    C['pullup']=make(1.2,[(0,H0),(.12,H1),(.36,H2),(.55,H3),(.66,H3),(.92,H2),(1.10,H1),(1.2,H0)],il,False,None,rep_top=.6,bar=[BAR,0.0],for_char='ilan')
    # muscle-up: pull high in front of the bar, roll the wrists over, press to straight arms
    def Q(y,z,prot,spine,head,cl,el,wy_,wz_,f,n,h,kn,ab=3):
        o=P(y,z,prot,spine,head,cl,el,h,kn,ab=ab);o['hl']=V(gw,BAR+wy_,wz_);o['fl']=V(*f);o['nl']=V(*n)
        for a in('hr','fr','nr'):o.pop(a,None)
        return {**o,**sym({a:o[a] for a in('hl','fl','nl')})}
    M=[(0,H0),(.16,P(-.005,-.085,-10,-6,-4,(22,0),(.45,-1,.5),-14,30)),(.40,Q(.34,-.20,18,-14,-12,(0,-12),(.5,-1,.1),-.080,-.035,(0,1,.12),(0,.1,1),26,22)),
       (.60,Q(.66,-.215,24,2,-4,(-4,-8),(.45,-.4,-1),-.030,-.080,(0,.55,1),(0,-1,.55),34,30)),(.78,Q(.86,-.13,26,14,4,(2,0),(.35,.1,-1),.055,-.050,(0,-.35,1),(0,-1,-.3),26,24)),
       (1.08,Q(1.235,-.055,6,4,-4,(-10,0),(.4,.0,-1),.082,-.015,(0,-.45,1),(0,-1,-.4),6,8)),(1.25,Q(1.245,-.050,4,0,-6,(-12,0),(.4,.0,-1),.082,-.015,(0,-.45,1),(0,-1,-.4),4,6)),(1.4,Q(1.245,-.050,4,0,-4,(-12,0),(.4,.0,-1),.082,-.015,(0,-.45,1),(0,-1,-.4),4,6))]
    C['muscleup']=make(1.4,M,il,False,None,bar=[BAR,0.0],for_char='ilan')
    # ------------------------------------------------------------ arm wrestling (seat .47, table .76, opponents 1.36 m apart pelvis to pelvis)
    TAB=.765
    sit=dict(pel=V(0,-.385,.05),al=V(.17,.104,.40),ar=V(-.17,.104,.30),tl=V(0,10,0),tr=V(0,-10,0),kl=V(.25,.3,1),kr=V(-.25,.3,1))
    D_=1.36;lo=louis()
    def aw(th,lean,yaw,roll,hd,fw=10,strain=0.,who=0):
        """who 0 = hero (elbow on the table), 1 = Gros-Louis (reaches the hero's hand; th already in his own frame)"""
        def hero(th):
            el=V(-.150,TAB+.045,.470);a,b=np.radians([th,fw]);d=nz(V(sin(a),cos(a)*cos(b),cos(a)*sin(b)+.05));w=el+d*np.linalg.norm(T[IX['hand_r']]-T[IX['lowerarm_r']]);n=nz(V(cos(a),-sin(a),.10));f=nz(d*.80+V(0,0,.50)+n*.10);return w,f,n
        w,f,n=hero(th if not who else -th)
        if who:
            c=w+f*.105+n*.022;c=V(-c[0],c[1],D_-c[2]);_,f,n=hero(th);w=c-f*.150-n*.030
        o={**sit,'prot':V(12,yaw*.4,roll*.4),'spine':V(lean,yaw,roll),'head':V(*hd),'hr':w,'er':V(-.12,-1,.10),'fr':f,'nr':n,'fistr':.62,'relax':0.,
                'hl':V(.20,TAB+.050,.42),'el':V(.8,-.5,-.3),'fl':V(-.75,-.1,.66),'nl':V(0,-1,0),'fistl':.25,'cr':V(4+strain,8),'cl':V(2,6)}
        if who:o.update(pel=V(0,-.395,.02),prot=V(20,yaw*.4,roll*.4),al=V(.24,.147,.42),ar=V(-.24,.147,.34),hl=V(.26,TAB+.075,.46),kl=V(.5,.3,1),kr=V(-.5,.3,1),er=V(-.6,-1,-.1))
        return o
    def tremor(a,b=1.,who=0):
        def m(p,t,w):
            z=a*(sin(6*w)*.6+sin(11*w+1)*.4)*(-1 if who else 1);p['hr']=p['hr']+V(z,0,.3*z);p['spine']=p['spine']+V(b*1.2*sin(w),0,b*.8*sin(2*w));p['head']=p['head']+V(b*1.2*sin(4*w),0,b*1.0*sin(3*w))
        return m
    info=dict(table=TAB,seat=.47,facing_distance=D_)
    for sf,k,who,ex in(('',il,0,0),('_louis',lo,1,8)):
        i2=dict(info,for_char='louis' if who else 'ilan')
        C['arm_neutral'+sf]=make(1.,[(0,aw(0 if not who else 0,18+ex,0,0,(-14,0,4),strain=4,who=who))],k,True,tremor(.004,1,who),**i2)
        C['arm_win'+sf]=make(1.,[(0,aw(58,24+ex,22,-10,(-14,-12,8),strain=6,who=who))],k,True,tremor(.005,1.3,who),**i2)
        C['arm_lose'+sf]=make(1.,[(0,aw(-58,14+ex,-20,12,(-10,14,-12),strain=8,who=who))],k,True,tremor(.005,1.6,who),**i2)
    # ------------------------------------------------------------ choke hold
    st=lambda z0,z1,x=.13:dict(al=V(x,.104,z0),ar=V(-x,.104,z1),tl=V(0,10,0),tr=V(0,-14,0))
    D=.55                                                         # victim ahead of the attacker
    A0={**st(.10,-.16),'pel':V(0,-.03,.03),'spine':V(4,0,0),'hl':V(.30,1.20,.28),'hr':V(-.30,1.25,.26),'fl':V(-.2,.5,1),'fr':V(.2,.5,1),'nl':V(-1,-.2,.2),'nr':V(1,-.2,.2)}
    A1={**st(.22,-.14),'pel':V(0,-.045,.17),'prot':V(4,0,0),'spine':V(4,16,0),'head':V(-4,-12,8),'hr':V(.13,1.43,.70),'er':V(-.55,-.75,.5),'fr':V(1,.0,-.35),'nr':V(-.35,0,-1),'fistr':.7,'hl':V(.19,1.50,.60),'el':V(.8,-.7,.1),'fl':V(-.6,.8,.2),'nl':V(0,-.3,1),'fistl':.4,'cr':V(8,14),'cl':V(8,8)}
    A2={**A1,'pel':V(0,-.075,.12),'prot':V(-6,0,0),'spine':V(-6,18,0),'head':V(6,-14,10),'hr':V(.14,1.41,.64),'hl':V(.20,1.49,.55),'fistr':1.,'fistl':.6}
    A3={**A2,'pel':V(0,-.085,.11),'hr':V(.13,1.38,.63),'hl':V(.19,1.45,.54)}
    A4={**A1,**st(.10,-.30),'al':V(.38,.104,.02),'ar':V(.02,.104,-.28),'pel':V(.17,-.14,-.04),'prot':V(10,0,0),'spine':V(14,6,0),'head':V(4,0,0),'hr':V(.02,1.10,.55),'hl':V(.34,1.10,.44),'fistr':.3,'fistl':.2,'fr':V(.6,-.1,1),'nr':V(.4,-1,0)}
    A5={**st(.06,-.30),'al':V(.60,.104,-.06),'ar':V(.33,.104,-.24),'kl':V(.6,0,1),'kr':V(.3,0,1),'pel':V(.46,-.05,-.15),'spine':V(10,-18,0),'head':V(16,-12,0),'hr':V(.18,.96,.12),'hl':V(.74,.98,.02),'fr':V(.1,-.8,.5),'fl':V(-.1,-.8,.5),'nr':V(1,0,0),'nl':V(-1,0,0),'fistr':.35,'fistl':.35,'cr':V(0,0),'cl':V(0,0),'er':V(-.4,-.2,-1),'el':V(.4,-.2,-1),'prot':V(0,0,0)}
    C['choke_attacker']=make(1.6,[(0,A0),(.20,A1),(.42,A2),(.62,A3),(.80,A2),(.98,A3),(1.22,A4),(1.6,A5)],CAN,False,None,partner_offset=[0,0,D],lock_time=.2,release_time=1.05)
    B0={**st(.02,-.05,.10)}
    B1={**B0,**st(.06,-.02),'pel':V(0,-.03,-.03),'prot':V(-8,0,0),'spine':V(-12,0,0),'head':V(-16,6,0),'hl':V(.20,1.36,.16),'hr':V(-.16,1.38,.17),'fl':V(-.9,.35,-.2),'fr':V(.9,.35,-.2),'nl':V(0,.2,-1),'nr':V(0,.2,-1),'fistl':.6,'fistr':.6,'el':V(.8,-.8,.2),'er':V(-.8,-.8,.2),'cl':V(10,8),'cr':V(10,8)}
    B2={**B1,'pel':V(0,-.055,-.075),'prot':V(-14,0,0),'spine':V(-10,4,4),'head':V(-10,-8,6),'al':V(.16,.13,.16),'tl':V(-16,10,0)}
    B3={**B1,'pel':V(0,-.065,-.075),'prot':V(-12,0,0),'spine':V(-8,-4,-5),'head':V(-6,8,-6),'al':V(.13,.104,.08),'tl':V(0,10,0),'ar':V(-.15,.15,.10),'tr':V(-18,-12,0),'hl':V(.17,1.40,.13)}
    B4={**B1,**st(.10,.02),'pel':V(0,-.12,-.05),'prot':V(-4,0,0),'spine':V(4,0,3),'head':V(26,4,10),'hl':V(.28,1.00,.06),'hr':V(-.28,1.02,.06),'fl':V(0,-1,.2),'fr':V(0,-1,.2),'nl':V(-1,0,0),'nr':V(1,0,0),'fistl':.1,'fistr':.1,'el':V(.4,-.2,-1),'er':V(-.4,-.2,-1),'cl':V(-4,4),'cr':V(-4,4)}
    v=make(1.6,[(0,B0),(.20,B1),(.42,B2),(.62,B3),(.80,B2),(.98,B4),(1.12,{**B4,'pel':V(0,-.30,-.04),'spine':V(16,0,6),'prot':V(2,0,4),'hl':V(.27,.80,.10),'hr':V(-.27,.82,.10)}),(1.6,{})])
    de=lib(l1,'Death01');L=v.local();E=de.local()[-1];n=len(L);i0=int(1.08*FPS)     # collapse into the last frame of `death`
    pe=de.pel[-1]
    for i in range(i0,n):
        w=(i-i0)/(n-1-i0);w=w*w*(3-2*w)
        for j in range(len(NAMES)):L[i,j]=_sl(L[i0,j],E[j],w)
        u=(i-i0)/(n-1-i0);v.pel[i]=v.pel[i0]*(1-w)+pe*w;v.pel[i,1]=v.pel[i0,1]+(pe[1]-v.pel[i0,1])*u**1.7
    v.W=from_local(L);v.meta=dict(partner_offset=[0,0,-D],ends_like='death');C['choke_victim']=v
    # ------------------------------------------------------------ smash
    S0={**st(.16,-.18),'pel':V(0,-.05,0),'spine':V(6,-14,0),'head':V(-4,12,0),'hl':V(.17,1.34,.30),'hr':V(-.18,1.30,.20),'fl':V(-.1,.9,.35),'fr':V(.1,.9,.35),'nl':V(-1,0,0),'nr':V(1,0,0),'fistl':1.,'fistr':1.,'el':V(.6,-1,0),'er':V(-.6,-1,0)}
    S1={**S0,**st(.20,-.24),'pel':V(-.03,-.12,-.10),'prot':V(4,-26,0),'spine':V(6,-34,0),'head':V(-6,52,0),'hr':V(-.36,1.22,-.20),'er':V(-.5,.2,-1),'fr':V(.0,.1,1),'nr':V(.3,-1,0),'hl':V(.16,1.36,.40),'cr':V(0,-16)}
    S2={**S1,**st(.42,-.30),'pel':V(.02,-.13,.22),'prot':V(10,26,0),'spine':V(10,36,0),'head':V(-14,-52,0),'hr':V(-.03,1.36,.95),'er':V(-1,-.5,0),'fr':V(0,0,1),'nr':V(0,-1,0),'hl':V(.24,1.12,.10),'el':V(.5,-.3,-1),'fl':V(0,.35,1),'nl':V(-1,0,0),'cr':V(6,26),'tr':V(28,-20,0),'ar':V(-.13,.150,-.32),'toer':-28.}
    S3={**S2,'pel':V(.02,-.145,.235),'hr':V(-.03,1.35,.965)}
    C['smash']=make(.8,[(0,S0),(.20,S1),(.26,S1),(.36,S2),(.50,S3),(.8,{**DEF,**S0})],CAN,False,None,hit_time=.36)
    # ------------------------------------------------------------ emotions / guards
    def cw(p,t,w):
        z=.006*sin(8*w)+.004*sin(13*w);p['pel']=p['pel']+V(z*.5,.010*sin(2*w),0);p['spine']=p['spine']+V(3*sin(2*w),1.2*sin(8*w),0);p['head']=p['head']+V(3*sin(2*w+1),9*sin(w),0)
        for s in 'lr':p['h'+s]=p['h'+s]+V(z,.008*sin(2*w+.4),0)
    C['cower']=make(2.,[(0,sym({'al':V(.15,.104,.08),'ar':V(-.13,.104,-.10),'pel':V(0,-.30,-.06),'prot':V(20,0,0),'spine':V(38,8,0),'head':V(-6,-6,0),'hl':V(.175,1.215,.345),'el':V(.9,-.6,.5),'fl':V(-.55,.42,.72),'nl':V(-.55,-.62,.25),'cl':V(16,14),'tl':V(0,-4,0),'fistl':.12}))],CAN,True,cw)
    def br(a=1.):
        def m(p,t,w):
            p['spine']=p['spine']+V(-1.6*a*sin(w),0,0);p['pel']=p['pel']+V(.003*sin(w),.003*a*cos(w),0)
            for s in 'lr':p['h'+s]=p['h'+s]+V(0,.006*a*sin(w-.4),0)
        return m
    C['hands_up']=make(2.,[(0,sym({'al':V(.14,.104,-.01),'ar':V(-.14,.104,-.06),'pel':V(0,-.015,0),'spine':V(-5,0,0),'head':V(4,0,0),'hl':V(.33,1.68,.13),'el':V(1,-.5,-.1),'fl':V(.10,1,.02),'nl':V(-.08,.0,1),'cl':V(14,0),'relax':.15}))],CAN,True,br(1.4))
    def fl(p,t,w):
        d=V(.012*sin(w),.045*sin(w),.008*cos(w));p['pel']=p['pel']+d;p['prot']=p['prot']+V(2.5*sin(w+1),3*sin(w),2*cos(w));p['head']=p['head']+V(3*sin(w-.8),2*sin(w),0)
        for i,s in enumerate('lr'):p['h'+s]=p['h'+s]+d+V((1-2*i)*.022*sin(w-.9),.030*sin(w-.9),.012*cos(w));p['a'+s]=p['a'+s]+d+V(0,.012*sin(w-1.2),.035*sin(w-1.2+i*.7))
    pf=V(0,.32,0)
    C['float_idle']=make(4.,[(0,sym({'pel':pf,'prot':V(-6,0,0),'spine':V(8,0,2),'head':V(16,0,5),'al':legs(CAN,pf,12,24,4,1),'ar':legs(CAN,pf,4,34,3,-1),'tl':V(52,4,0),'tr':V(62,-4,0),'hl':V(.40,1.44,.14),'el':V(.5,-.6,-1),'fl':V(.45,-.75,.35),'nl':V(-.5,-.6,-.2),'cl':V(4,0),'relax':.8}))],CAN,True,fl,floor_offset=.0)
    C['lean_wall']=make(3.,[(0,{'pel':V(0,-.035,-.045),'prot':V(-9,0,0),'spine':V(4,0,2),'head':V(8,14,3),'al':V(.10,.104,.17),'tl':V(0,14,0),'ar':V(-.10,.40,-.105),'tr':V(48,-6,0),'kr':V(-.25,0,1),
        'hl':V(-.075,1.17,.20),'el':V(1,-.7,.1),'fl':V(-1,.12,.05),'nl':V(0,-.15,-1),'hr':V(.085,1.205,.235),'er':V(-1,-.7,.1),'fr':V(1,.10,-.10),'nr':V(0,-.1,-1),'fistl':.35,'fistr':.35,'cl':V(0,6),'cr':V(0,6)})],CAN,True,lambda p,t,w:(br(.8)(p,t,w),p.update(head=p['head']+V(1.5*sin(w),5*sin(w),0))),wall_z=-.21)
    def rad(p,t,w):br(.8)(p,t,w);p['head']=p['head']+V(2.5*sin(2*w)*(.5+.5*sin(w)),4*sin(w),0)
    C['guard_radio']=make(3.,[(0,{'al':V(.13,.104,.0),'ar':V(-.13,.104,-.04),'pel':V(0,-.01,0),'spine':V(2,4,0),'head':V(12,18,9),'hr':V(.075,1.375,.205),'er':V(-.7,-1,.25),'fr':V(.80,.50,.05),'nr':V(.12,.1,-1),'fistr':.55,'cr':V(6,12),'hl':V(.27,.93,.09),'fl':V(-.15,-.8,.5),'fistl':.3})],CAN,True,rad,hand='right hand on the left shoulder radio')
    pb0=sym({'al':V(.13,.104,.02),'ar':V(-.13,.104,-.06),'pel':V(0,-.01,0),'hl':V(.27,.93,.08),'fistl':.2,'relax':1.})
    pb1=sym({'al':V(.15,.104,.04),'ar':V(-.15,.104,-.08),'pel':V(0,-.15,.0),'prot':V(14,0,0),'spine':V(30,0,0),'head':V(14,0,0),'hl':V(.13,1.12,.28),'el':V(1,-.4,-.1),'fl':V(-.8,.5,.3),'nl':V(-.3,0,-1),'fistl':1.,'cl':V(10,16)})
    pb2=sym({'al':V(.19,.104,.06),'ar':V(-.19,.104,-.12),'pel':V(0,-.075,.03),'prot':V(-8,0,0),'spine':V(-24,0,0),'head':V(-16,0,0),'hl':V(.70,1.20,-.02),'el':V(.2,-.5,-1),'fl':V(.9,-.10,.30),'nl':V(.1,-.25,1),'fistl':0.,'relax':0.,'cl':V(4,-18)})
    def sh(p,t,w):
        e=max(0,min(1,(t-.42)/.1))*max(0,min(1,(1.0-t)/.15));z=.007*e
        for i,s in enumerate('lr'):p['h'+s]=p['h'+s]+V(z*sin(t*95+i),z*cos(t*83),0)
    C['power_burst']=make(1.2,[(0,pb0),(.30,pb1),(.36,pb1),(.50,pb2),(.92,{**pb2,'pel':V(0,-.06,.03)}),(1.2,{**DEF,**pb0})],CAN,False,sh,hit_time=.48)
    lk={'al':V(.13,.104,.03),'ar':V(-.13,.104,-.06),'pel':V(0,-.03,.0),'spine':V(8,0,0),'hl':V(.30,.98,.16),'hr':V(-.30,.98,.16),'fl':V(-.1,-.5,.8),'fr':V(.1,-.5,.8),'nl':V(-.7,-.6,0),'nr':V(.7,-.6,0),'fistl':.15,'fistr':.15}
    C['look_around']=make(2.5,[(0,lk),(.35,{'spine':V(8,30,0),'head':V(-2,44,4),'pel':V(.02,-.035,0)}),(.80,{'spine':V(10,34,0),'head':V(2,50,4)}),(1.20,{'spine':V(8,-24,0),'head':V(-2,-40,-4),'pel':V(-.03,-.035,.0)}),(1.55,{'spine':V(10,-36,0),'head':V(4,-50,-4)}),(1.95,{'spine':V(16,-10,0),'head':V(14,-8,0),'pel':V(0,-.05,.01)}),(2.5,{**DEF,**lk})],CAN,False)
