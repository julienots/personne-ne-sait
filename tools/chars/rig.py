"""rig.py : second generation authoring kit for hand-made clips.
Pose = dict of parameters. Arms and legs can be driven by joint angles (FK, chest / pelvis space) or by world targets (IK), with a blend.
arml/armr = (swing forward, abduction, elbow flexion, upper-arm roll inwards, pronation, wrist flexion) ; hsl/hsr : 1 = angles, 0 = world target hl/hr
legl/legr = (hip flexion, abduction, knee flexion, foot pitch relative to the shin [0 = right angle, + = pointed], hip yaw outwards) ; asl/asr : 1 = angles, 0 = world target al/ar
gyaw/grol... : prot is applied yaw * pitch * roll (yaw last), so a leaning body can spin."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator,CubicSpline
import skel
from skel import NAMES,PAR,RQ,RT,IX
from anims import Clip,from_local,fk
from handmade import V,FING,REST,FIST,RELAX,_sl,Sk,CAN,ilan,sin,cos
K=ilan();rad=np.radians
BALL=K.T[IX['ball_l']]-K.T[IX['foot_l']];AH=K.T[IX['foot_l']][1];BY=K.T[IX['ball_l']][1];HEEL=V(0,-AH+.012,-.062)
import math
from functools import lru_cache
def _cs(a):a=math.radians(a);return math.cos(a),math.sin(a)
def Rx(a):c,s=_cs(a);return np.array([[1,0,0],[0,c,-s],[0,s,c]],float)
def Ry(a):c,s=_cs(a);return np.array([[c,0,s],[0,1,0],[-s,0,c]],float)
def Rz(a):c,s=_cs(a);return np.array([[c,-s,0],[s,c,0],[0,0,1]],float)
def eul(e):return Rz(e[2])@Rx(e[0])@Ry(e[1])
def rod(v):
    """rotation vector -> matrix"""
    a=math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])
    if a<1e-9:return np.eye(3)
    x,y,z=v[0]/a,v[1]/a,v[2]/a;c,s=math.cos(a),math.sin(a);C=1-c
    return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def cross(a,b):return np.array([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])
@lru_cache(maxsize=200000)
def finger(i,relax,fist):return _sl(_sl(REST[i],RELAX[i],relax/40),FIST[i],fist/60)
def nz(v):v=np.asarray(v,float);return v/(math.sqrt(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])+1e-12)
def ypr(e):return Ry(e[1])@Rx(e[0])@Rz(e[2])
DEF=dict(pel=V(0,0,0),prot=V(0,0,0),spine=V(0,0,0),head=V(0,0,0),
 hl=V(.26,.90,.05),hr=V(-.26,.90,.05),el=V(.3,-.2,-1),er=V(-.3,-.2,-1),fl=V(0,-1,.12),fr=V(0,-1,.12),nl=V(-1,0,0),nr=V(1,0,0),cl=V(0,0),cr=V(0,0),
 al=V(.10,.104,-.03),ar=V(-.10,.104,-.03),kl=V(.10,0,1),kr=V(-.10,0,1),tl=V(0,8,0),tr=V(0,-8,0),toel=0.,toer=0.,fistl=.25,fistr=.25,relax=1.,
 arml=V(4,9,18,8,0,4),armr=V(4,9,18,8,0,4),hsl=1.,hsr=1.,legl=V(0,3,2,0,6),legr=V(0,3,2,0,6),asl=0.,asr=0.,spl=0.,spr=0.)
KEYS=list(DEF);SL={};_i=0
for _k,_d in DEF.items():SL[_k]=slice(_i,_i+np.size(_d));_i+=np.size(_d)
NP=_i
def flat(q):return np.concatenate([np.atleast_1d(np.asarray(q[k],float)) for k in KEYS])
def unflat(v):return {k:(v[SL[k]].copy() if np.ndim(d) else float(v[SL[k]][0])) for k,d in DEF.items()}
def frame(d,n):n=nz(n-d*(n@d));return np.stack([d,n,cross(d,n)],1)
def armdir(p,sg):
    """chest space: upper arm dir, forearm dir, finger dir, palm normal"""
    a,b,e,r,pr,w=p;Q=Rz(sg*b)@Rx(-a);u=Q@V(0,-1,0);h=Q@V(1,0,0);T=rod(u*rad(-sg*r));h=T@h
    f=rod(-h*rad(e))@u;n=-sg*h;n=rod(f*rad(-sg*pr))@n;ax=cross(f,n);g=rod(ax*rad(w))
    return u,f,g@f,g@n
TW={}                    # forearm twist of the previous frame (no 360 jumps)
def solve(k,q,floor=None,wall=None):
    T,LT=k.T,k.LT;W=np.zeros((len(NAMES),3,3));X=np.zeros((len(NAMES),3));W[0]=RQ[0]
    pel=T[IX['pelvis']]+q['pel'];X[IX['pelvis']]=pel;D={}
    Rp=ypr(q['prot']);acc=Rp;D['pelvis']=Rp
    for n,w in(('spine_01',.30),('spine_02',.34),('spine_03',.36)):acc=acc@eul(q['spine']*w);D[n]=acc
    D['neck_01']=acc@eul(q['head']*.4);D['Head']=D['neck_01']@eul(q['head']*.6)
    for s,sg in(('l',1),('r',-1)):
        c=q['c'+s];D['clavicle_'+s]=acc@eul((0,-sg*c[1],sg*c[0]))
    for n in('pelvis','spine_01','spine_02','spine_03','neck_01','Head','clavicle_l','clavicle_r'):
        i=IX[n];p=PAR[i];W[i]=D[n]@RQ[i]
        if n!='pelvis':X[i]=X[p]+W[p]@LT[i]
    def limb(a,b,c,tgt,pole,n0):
        ia,ib,ic=IX[a],IX[b],IX[c];p=PAR[ia];A=X[p]+W[p]@LT[ia];X[ia]=A
        L1=np.linalg.norm(T[ib]-T[ia]);L2=np.linalg.norm(T[ic]-T[ib]);d=tgt-A;L=np.linalg.norm(d);u=d/L
        M=(L1+L2)*.998;L_=M-.02*np.exp((M-.02-L)/.02)*(1 if L>M-.02 else 0) if L>M-.02 else L   # soft limit: no knee / elbow pop
        L_=max(L_,abs(L1-L2)+.04)
        po=nz(pole-u*(pole@u));ca=(L1*L1+L_*L_-L2*L2)/(2*L1*L_);kn=A+u*L1*ca+po*L1*np.sqrt(max(0,1-ca*ca));e=A+u*L_
        d1=nz(kn-A);d2=nz(e-kn);n=cross(d1,d2)
        if np.linalg.norm(n)<1e-3:n=cross(d1,-po)
        r1=nz(T[ib]-T[ia]);r2=nz(T[ic]-T[ib]);n=nz(n)
        W[ia]=frame(d1,n)@frame(r1,n0).T@RQ[ia];X[ib]=X[ia]+W[ia]@LT[ib];Db=frame(d2,n)@frame(r2,n0).T;W[ib]=Db@RQ[ib];X[ic]=X[ib]+W[ib]@LT[ic];return d2,Db
    for s,sg in(('l',1),('r',-1)):
        iu,il_,ih=(IX[n+s] for n in('upperarm_','lowerarm_','hand_'));A=X[PAR[iu]]+W[PAR[iu]]@LT[iu];L1=np.linalg.norm(T[il_]-T[iu]);L2=np.linalg.norm(T[ih]-T[il_])
        u,f,g,n=(acc@x for x in armdir(q['arm'+s],sg));w=np.clip(q['hs'+s],0,1);tg=A+u*L1+f*L2;po=u-f*(u@f)*.0-nz(u*L1+f*L2)*(u@nz(u*L1+f*L2));po=nz(po) if np.linalg.norm(po)>1e-4 else nz(acc@V(0,0,-1))
        tgt=tg*w+q['h'+s]*(1-w);pole=po*w+nz(q['e'+s])*(1-w);gf=nz(g*w+nz(q['f'+s])*(1-w));gn=n*w+nz(q['n'+s])*(1-w)
        d2,Dl=limb('upperarm_'+s,'lowerarm_'+s,'hand_'+s,tgt,pole,V(0,-sg,0))
        H=frame(gf,gn)@frame(V(sg,0,0),V(0,-1,0)).T
        rel=H@Dl.T;tw=V(rel[2,1]-rel[1,2],rel[0,2]-rel[2,0],rel[1,0]-rel[0,1]);ang=2*np.arctan2(tw@d2,1+rel[0,0]+rel[1,1]+rel[2,2]);ang=(ang+np.pi)%(2*np.pi)-np.pi
        if s in TW:ang+=2*np.pi*round((TW[s]-ang)/(2*np.pi))
        TW[s]=ang
        W[il_]=rod(d2*ang*.55)@W[il_];W[ih]=H@RQ[ih];X[ih]=X[il_]+W[il_]@LT[ih]
        it,ic,iF=(IX[n+s] for n in('thigh_','calf_','foot_'));A=X[PAR[it]]+W[PAR[it]]@LT[it];L1=np.linalg.norm(T[ic]-T[it]);L2=np.linalg.norm(T[iF]-T[ic])
        h,ab,kn,ft,hy=q['leg'+s];Q=Rp@Ry(sg*hy)@Rz(sg*ab)@Rx(-h);u=Q@V(0,-1,0);B=Q@Rx(kn);f=B@V(0,-1,0);w=np.clip(q['as'+s],0,1);tgt=(A+u*L1+f*L2)*w+q['a'+s]*(1-w);pole=(Q@V(0,.15,1))*w+nz(q['k'+s])*(1-w)
        F=ypr(q['t'+s])
        if w>1e-3:F=_sl(F,B@Rx(ft),w) if w<.999 else B@Rx(ft)
        if floor is not None:                      # soles never go through the ground
            tgt=tgt.copy();a_=tgt-A;la=np.linalg.norm(a_);mx=(L1+L2)*.998
            if la>mx:tgt=A+a_*(mx/la)
            tb=Rx(q['toe'+s]);bl=F@BALL;low=min((F@HEEL)[1],(bl+F@tb@V(0,-BY,0))[1],(bl+F@tb@V(0,-BY,.075))[1])+tgt[1]-floor
            if low<0:
                tt=Rx(min(0,q['toe'+s]));tgt[1]-=low
        if wall is not None:
            tb=Rx(q['toe'+s]);bl=F@BALL;hi=max((bl+F@tb@V(0,-BY,0))[2],(bl+F@tb@V(0,-BY,.075))[2],(bl+F@tb@V(0,.03,.075))[2])+tgt[2]-wall
            if hi>0:tgt=tgt-V(0,0,hi)
        limb('thigh_'+s,'calf_'+s,'foot_'+s,tgt,pole,V(1,0,0))
        W[iF]=F@RQ[iF];W[IX['ball_'+s]]=F@Rx(q['toe'+s])@RQ[IX['ball_'+s]]
        spr=Ry(0)
        for n in FING:
            if n.endswith('_'+s):
                i=IX[n];W[i]=W[PAR[i]]@finger(i,round(q['relax']*(1-q['sp'+s] if n[0]=='i' else 1)*40),round(float(np.clip(q['fist'+s]*(1-q['sp'+s] if n[0]=='i' else 1),-.15,1.05))*60))
    return W,pel
# ---------------------------------------------------------------- time
GROUP=dict(arm=['arml','armr','cl','cr','fistl','fistr'],body=['spine'],head=['head'],hand=['hl','hr','fl','fr','nl','nr'],hips=['pel','prot'])
def cols(names):return np.concatenate([np.arange(SL[n].start,SL[n].stop) for n in names])
def spring(Y,dt,f,z,loop=False,sub=8):
    """second order follow-through: a little late, a little overshoot"""
    w=2*np.pi*f;n=len(Y);x=Y[0].copy();v=(Y[1]-Y[0])/dt if loop else np.zeros_like(x);O=np.empty_like(Y);h=dt/sub
    for rep in range(4 if loop else 1):
        for i in range(n):
            if i or not rep:O[i]=x
            if i==n-1:break
            for j in range(sub):
                g=Y[i]+(Y[i+1]-Y[i])*((j+1)/sub);a=w*w*(g-x)-2*z*w*v;v=v+a*h;x=x+v*h
        if loop:O[0]=x
    if loop:O[-1]=O[0]
    return O
def make(dur,keys,loop=False,mod=None,k=K,fps=30,follow=None,smooth=False,root=None,base=None,shift=None,ground=False,wall=None,**meta):
    """keys: [(t, overrides)], each key inherits the previous one ; follow={'arm':(freq,damping),...} ; shift={'arm':.03} delays a group ; root(t)->(x,y,z,yaw) = path of the root, published, poses stay relative to it"""
    q=dict(base or DEF);ts=[];vs=[]
    for t,o in keys:
        q={**q,**{a:np.asarray(b,float) if np.ndim(b) else float(b) for a,b in o.items()}};ts.append(t);vs.append(flat(q))
    n=int(round(dur*fps))+1;t=np.arange(n)/fps;vs=np.array(vs)
    if len(ts)==1:Y=np.repeat(vs,n,0)
    else:
        ev=(lambda f,u:f(np.mod(u,dur) if loop else np.clip(u,ts[0],ts[-1])))
        if loop and smooth:f=CubicSpline(ts,vs,bc_type='periodic')
        elif loop:
            T3=np.concatenate([np.array(ts[:-1])+dur*j for j in(-1,0,1)]);V3=np.concatenate([vs[:-1]]*3);f=PchipInterpolator(T3,V3)
        else:f=CubicSpline(ts,vs,bc_type='clamped') if smooth else PchipInterpolator(ts,vs)
        Y=ev(f,t)
        for g,s in(shift or {}).items():c=cols(GROUP.get(g,[g]));Y[:,c]=ev(f,t-s)[:,c]
    if len(ts)>1:                                  # directions travel on the sphere, not through zero
        u=PchipInterpolator(ts,np.arange(len(ts)))(np.clip(t,ts[0],ts[-1]));i0=np.minimum(u.astype(int),len(ts)-2);x=u-i0
        for g in('fl','fr','nl','nr','el','er','kl','kr'):
            A=vs[:,SL[g]];A=A/np.linalg.norm(A,axis=1)[:,None];a,b=A[i0],A[i0+1];d=np.clip((a*b).sum(1),-1,1);o=np.arccos(d);so=np.sin(o);ok=(so>.05)
            w0=np.where(ok,np.sin((1-x)*o)/np.where(ok,so,1),1-x);w1=np.where(ok,np.sin(x*o)/np.where(ok,so,1),x);Y[:,SL[g]]=a*w0[:,None]+b*w1[:,None]
    return bake(Y,fps,loop,mod,k,follow,root,ground,wall,**meta)
def bake(Y,fps,loop,mod=None,k=K,follow=None,root=None,ground=False,wall=None,**meta):
    n=len(Y);t=np.arange(n)/fps;dur=t[-1]
    for g,(f,z) in(follow or {}).items():
        c=cols(GROUP.get(g,[g]));Y[:,c]=spring(Y[:,c],1/fps,f,z,loop)
    W=[];P=[];TW.clear()
    for i in range(n):
        p=unflat(Y[i].copy())
        if mod:mod(p,t[i],t[i]/dur*2*np.pi)
        w,x=solve(k,p,-(root(t[i])[1] if root else 0.) if ground else None,wall);W.append(w);P.append(x/k.ls)
    W=np.array(W);P=np.array(P)
    if loop:W[-1]=W[0];P[-1]=P[0]
    c=Clip(W,P,loop,**meta);c.fps=fps
    if root:
        C=np.array([root(x) for x in t]);C[:,1:3]=C[:,1:3]-C[0,1:3];c.root=C
        c.meta['root_motion']=[round(float(x),3) for x in C[-1,:3]];c.meta['root_curve']=dict(fps=fps,x=C[:,0].round(3).tolist(),y=C[:,1].round(3).tolist(),z=C[:,2].round(3).tolist(),yaw=C[:,3].round(1).tolist())
    return c
def ss(a,b,x):
    x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def lock(p,s,pos,yaw,root,w=1.,pitch=0,yoff=0):
    """foot s held at a world point while the root moves"""
    r=np.asarray(root,float);pv=V(0,BY-AH,BALL[2]) if pitch>=0 else HEEL;pos=np.asarray(pos,float)+Ry(yaw)@(pv-Rx(pitch)@pv);v=Ry(-r[3])@(pos-r[:3]);p['a'+s]=p['a'+s]*(1-w)+v*w;p['as'+s]=p['as'+s]*(1-w);p['t'+s]=p['t'+s]*(1-w)+V(pitch,yaw-r[3],0)*w;kn=Ry(yaw-r[3])@V(0,0,1);p['k'+s]=p['k'+s]*(1-w)+kn*w
# ---------------------------------------------------------------- gaits
def ankle(x,zball,pitch,yaw=0,y0=0):
    """ankle position for a foot whose sole point under the ball is at zball (pitch>0 : heel up, pivot on the ball ; <0 : toe up, pivot on the heel)"""
    a=V(x,AH,zball-BALL[2])
    if pitch>=0:pv=V(x,BY,zball);F=Rx(pitch)
    else:pv=a+HEEL;F=Rx(pitch)
    return pv+F@(a-pv)+V(0,y0,0)
def gait(v,T,duty,swing,lean=8,y0=-.03,bob=.03,sway=.012,pyaw=8,proll=4,ppitch=4,syaw=16,sroll=3,nod=2,arm=(-8,34,6,80,18),armlag=.04,zoff=.0,land=-6,off=48,wide=.085,toe=0,head=.8,clav=(2,8),fps=60,inwalk=False,fist=.55,dirv=(0,1),flatp=(.22,.55),prep=0,hx=None,extra=None,mir=1,ab=9):
    """swing: [(u in 0..1 of the swing, hip flexion, knee flexion, foot world pitch)] ; contact of the left foot at phase 0"""
    n=int(round(T*fps));ph=np.arange(n+1)/n;T_=K.T;L=v*T*duty
    def pelv(f):
        c=cos(4*np.pi*(f-duty/2));y=y0+(bob if inwalk else -bob)*c;s=cos(2*np.pi*(f-duty/2));return V(sway*s,y,.008*sin(4*np.pi*(f-duty/2)))
    def foot(side):
        """arrays of ankle pos / pitch for the left foot (side=1) ; the other one is the same half a cycle later"""
        kn=[];kp=[];kt=[];hip=T_[IX['thigh_l']]-T_[IX['pelvis']];x=wide
        def stance(s):   # s in 0..1
            z=zoff+L*(.5-s)
            p=land*(1-ss(0,flatp[0],s)) if s<flatp[0] else off*max(0,(s-flatp[1])/(1-flatp[1]))**1.6
            return ankle(x,0,p)+V(0,0,0)+V(dirv[0]*z,0,dirv[1]*z),p
        for s in np.linspace(0,1,9):
            a,p=stance(s);kt.append(s*duty);kn.append(a);kp.append(p)
        L1=np.linalg.norm(T_[IX['calf_l']]-T_[IX['thigh_l']]);L2=np.linalg.norm(T_[IX['foot_l']]-T_[IX['calf_l']])
        for u,h,kk,p in ([] if dirv[0] else swing):
            f=duty+(1-duty)*u;pv=T_[IX['pelvis']]+pelv(f)+hip;h_,k_=rad([h,kk]);a=pv+L1*V(0,-cos(h_),sin(h_))+L2*V(0,-cos(h_-k_),sin(h_-k_));a[0]=x*.92
            if dirv[0]:a=V(x+dirv[0]*(a[2]-pv[2]),a[1],zoff*dirv[1]+(a[2]-pv[2])*dirv[1]*1.)
            kt.append(f);kn.append(a);kp.append(p)
        kt.append(1.);kn.append(kn[0]);kp.append(kp[0]);A=CubicSpline(kt,np.array(kn),bc_type='periodic');B=PchipInterpolator(np.r_[np.array(kt[:-1])-1,kt[:-1],np.array(kt[:-1])+1],np.r_[kp[:-1],kp[:-1],kp[:-1]])
        def ev(f):
            f=f%1.
            if f<=duty:return stance(f/duty)
            if dirv[0]:
                u=(f-duty)/(1-duty);e=u-sin(2*np.pi*u)/(2*np.pi)*.85;b=ankle(x,0,off*(1-ss(0,.6,u)));return b+V(dirv[0]*(zoff+L*(e-.5)),swing*sin(np.pi*u)**1.3,0),off*(1-ss(0,.6,u))+(land*ss(.6,1,u))
            a=A(f);p=float(B(f));lo=ankle(0,0,p)[1];a[1]=max(a[1],lo+.008*sin(np.pi*(f-duty)/(1-duty)));return a,p
        return ev
    F=foot(1);Y=[]
    for f in ph:
        q=dict(DEF);w=2*np.pi*f;st=w-np.pi*duty
        q['pel']=pelv(f);q['prot']=V(ppitch+nod*.4*cos(2*st),-pyaw*cos(w-.15),proll*cos(st))
        wl=w-2*np.pi*armlag;q['spine']=V(lean-ppitch+nod*cos(2*st+.6),(pyaw+syaw)*cos(w-.35),-(proll+sroll)*cos(st-.2))
        tot=q['prot']+q['spine'];q['head']=V(-(lean)*head-nod*.7*cos(2*st+.6),-tot[1]*.92,-tot[2]*.9)
        a0,A,a2,e0,e1=arm
        for s,sg in(('l',1),('r',-1)):
            c=-sg*cos(wl+.22*sin(wl));cl=-sg*cos(wl-.5);fw=(c+1)/2
            q['arm'+s]=V(a0+A*c,ab+a2*(1-fw),e0+e1*cl,10+22*fw,4,2+8*cl);q['c'+s]=V(clav[0]+3*cos(2*st),clav[1]*c);q['fist'+s]=fist;q['hs'+s]=1.
            fa=f if sg>0 else f+.5;a,p=F(fa);a=a.copy();sgx=sg;
            if dirv[0]:                     # strafes: real x travel is the same for both feet
                a0_=a.copy();a=V(sg*wide+(a[0]-wide),a[1],a[2])
            else:a[0]*=sg
            q['a'+s]=a;q['t'+s]=V(p,sg*6,0);q['toe'+s]=-max(0,p)*.75 if (fa%1.)<duty else -max(0,p)*.75*max(0,1-((fa%1.)-duty)/(1-duty)/.2)
            q['k'+s]=V(sg*.10,0,1)
        if extra:extra(q,f,w,st)
        Y.append(flat(q))
    Y=np.array(Y);Y[-1]=Y[0];return Y
def gclip(v,T,duty,swing,fps=60,mod=None,follow=None,**k):
    m={a:k.pop(a) for a in list(k) if a.startswith('m_')};Y=gait(v,T,duty,swing,fps=fps,**k);c=bake(Y.copy(),fps,True,mod,K,follow,None,True,foot_speed_mps=round(abs(v),2),contact_l=0.,**{a[2:]:b for a,b in m.items()});c.Y=Y;return c

class Env:
    """0..1 windows for contacts"""
    @staticmethod
    def win(a,b,c,d,x):return ss(a,b,x)*(1-ss(c,d,x))
