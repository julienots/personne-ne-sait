"""Boite a outils audio de PERSONNE NE SAIT : synthese, espaces, mastering.
Tout est genere par calcul (aucun echantillon externe)."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS','2'); os.environ.setdefault('OMP_NUM_THREADS','2'); os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
import numpy as np, soundfile as sf
from numba import njit
from scipy import signal
from scipy.fft import rfft, irfft, next_fast_len
SR=44100
OUT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../game/assets/audio'))
RNG=np.random.default_rng(417)
def seed(s):
    global RNG; RNG=np.random.default_rng(s)
def rng(): return RNG
TAU=2*np.pi
NOTES={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def hz(n):
    if isinstance(n,(int,float)): return 440*2**((n-69)/12)
    return 440*2**((NOTES[n[:-1]]+12*(int(n[-1])+1)-69)/12)
def db(x): return 10**(x/20)
def n_(s): return int(round(s*SR))
def t_(s): return np.arange(n_(s))/SR
def noise(s): return RNG.standard_normal(n_(s))
def pink(n):
    m=next_fast_len(n); X=rfft(RNG.standard_normal(m)); f=np.arange(len(X)); f[0]=1
    y=irfft(X/np.sqrt(f),m)[:n]; return y/np.std(y)
def brown(n,lo=20):
    m=next_fast_len(n); X=rfft(RNG.standard_normal(m)); f=np.fft.rfftfreq(m,1/SR)
    y=irfft(X/np.maximum(f,lo)*(f>8),m)[:n]; return y/np.std(y)
def loopnoise(n,lo,hi,slope=0.,order=3):
    """bruit parfaitement periodique (longueur n) entre lo et hi, pente dB/oct"""
    X=RNG.standard_normal(n//2+1)+1j*RNG.standard_normal(n//2+1); f=np.fft.rfftfreq(n,1/SR); f[0]=1e-3
    g=1/np.sqrt(1+(lo/f)**(2*order))/np.sqrt(1+(f/hi)**(2*order))*(f/1000.)**(slope/6.02)
    y=np.fft.irfft(X*g,n); return y/np.std(y)
def loopctl(n,rate,lo=0.,hi=1.,smooth=3):
    """courbe de controle aleatoire lente et periodique dans [lo,hi]"""
    k=max(3,int(round(n/SR*rate))); p=RNG.uniform(0,1,k)
    x=np.arange(n)/n*k; i=np.floor(x).astype(int); u=x-i
    a=[p[(i+j)%k] for j in(-1,0,1,2)]
    y=a[1]+.5*u*(a[2]-a[0]+u*(2*a[0]-5*a[1]+4*a[2]-a[3]+u*(3*(a[1]-a[2])+a[3]-a[0])))
    return lo+(hi-lo)*np.clip(y,0,1)
def sos(x,kind,f,order=2):
    f=np.clip(np.array(f,dtype=float),8,SR*.49)
    return signal.sosfilt(signal.butter(order,f,kind,fs=SR,output='sos'),x,axis=0)
def lp(x,f,o=2): return sos(x,'lowpass',f,o)
def hp(x,f,o=2): return sos(x,'highpass',f,o)
def bp(x,a,b,o=2): return sos(x,'bandpass',[a,b],o)
def peak(x,f,g,q=1.):
    A=10**(g/40);w=TAU*f/SR;al=np.sin(w)/2/q
    b=[1+al*A,-2*np.cos(w),1-al*A];a=[1+al/A,-2*np.cos(w),1-al/A]
    return signal.lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def shelf(x,f,g,high=True):
    A=10**(g/40);w=TAU*f/SR;c=np.cos(w);al=np.sin(w)/2*np.sqrt(2);s=2*np.sqrt(A)*al;k=1 if high else -1
    b=[A*((A+1)+k*(A-1)*c+s),-2*k*A*((A-1)+k*(A+1)*c),A*((A+1)+k*(A-1)*c-s)]
    a=[(A+1)-k*(A-1)*c+s,2*k*((A-1)-k*(A+1)*c),(A+1)-k*(A-1)*c-s]
    return signal.lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0)
def env(n,pts):
    """pts: [(t s, val),...] lineaire"""
    return np.interp(np.arange(n)/SR,[p[0] for p in pts],[p[1] for p in pts])
def fade(x,a=.003,b=.01):
    x=x.copy(); na,nb=min(n_(a),len(x)//2),min(n_(b),len(x)//2)
    sh=(slice(None),None) if x.ndim==2 else slice(None)
    if na: x[:na]*=(np.sin(np.linspace(0,np.pi/2,na))**2)[sh]
    if nb: x[-nb:]*=(np.cos(np.linspace(0,np.pi/2,nb))**2)[sh]
    return x
@njit(cache=True)
def ladder(x,fc,res,drive=1.0):
    """passe-bas 4 poles ZDF simplifie, coupure variable"""
    s0=s1=s2=s3=0.;y=np.empty(len(x));o=0.
    for i in range(len(x)):
        g=np.tan(np.pi*min(fc[i],19000.)/44100.);G=g/(1+g);k=res
        S=(G*G*G*s0+G*G*s1+G*s2+s3)/(1+g)
        u=(x[i]*drive-k*S)/(1+k*G**4);u=np.tanh(u)
        v=(u-s0)*G;a=v+s0;s0=a+v
        v=(a-s1)*G;b=v+s1;s1=b+v
        v=(b-s2)*G;c=v+s2;s2=c+v
        v=(c-s3)*G;d=v+s3;s3=d+v
        y[i]=d
    return y
@njit(cache=True)
def ks(exc,period,n,decay,bright):
    """corde pincee : guide d'onde + passe-bas + retard fractionnaire"""
    P=int(period-0.5-(1-bright)*.5);fr=period-0.5*0-P-(1-bright)*0.5
    ap=(1-fr)/(1+fr)
    buf=np.zeros(P+1);y=np.empty(n);z=0.;ax=0.;ay=0.;j=0
    for i in range(n):
        d=buf[j]
        z_=(bright*0.5+0.5)*d+(0.5-bright*0.5)*z;z=d
        a=ap*(z_-ay)+ax;ax=z_;ay=a
        e=exc[i] if i<len(exc) else 0.
        v=a*decay+e
        buf[j]=v;j+=1
        if j>=P:j=0
        y[i]=v
    return y
@njit(cache=True)
def modal(exc,f,t60,g,n):
    """banc de resonateurs excite par exc"""
    y=np.zeros(n)
    for m in range(len(f)):
        if f[m]>20000: continue
        r=10**(-3/(t60[m]*44100.));w=2*np.pi*f[m]/44100.
        a1=2*r*np.cos(w);a2=-r*r;b=g[m]*np.sin(w)
        u=0.;v=0.
        for i in range(n):
            e=exc[i] if i<len(exc) else 0.
            o=b*e+a1*u+a2*v;v=u;u=o;y[i]+=o
    return y
@njit(cache=True)
def _partials(f,a,d,ph,n,att):
    y=np.zeros(n)
    for m in range(len(f)):
        if f[m]>19000: continue
        w=2*np.pi*f[m]/44100.;c=2*np.cos(w);s1=np.sin(ph[m]-w);s2=np.sin(ph[m]-2*w)
        r=np.exp(-1/(d[m]*44100.));e=a[m]
        for i in range(n):
            s=c*s1-s2;s2=s1;s1=s
            y[i]+=e*s;e*=r
    for i in range(min(att,n)): y[i]*=0.5-0.5*np.cos(np.pi*i/att)
    return y
def partials(f,a,d,dur,att=.001,ph=None):
    f=np.asarray(f,float);ph=RNG.uniform(0,TAU,len(f)) if ph is None else np.zeros(len(f))+ph
    return _partials(f,np.asarray(a,float),np.asarray(d,float),ph,n_(dur),max(2,n_(att)))
# ------------------------------------------------------------------ espaces
_ir={}
def make_ir(t60,pre=.012,bright=6000,damp=.55,size=1.,er=.5,s=7,low=1.15,width=1.):
    key=(t60,pre,bright,damp,size,er,s,low,width)
    if key in _ir: return _ir[key]
    r=np.random.default_rng(s);n=n_(t60*1.15+pre+.1);ir=np.zeros((n,2));t=np.arange(n)/SR
    bands=[(60,250,low),(250,1000,1.),(1000,3000,1-.35*damp),(3000,7000,1-.65*damp),(7000,15000,1-.85*damp)]
    for a,b,k in bands:
        if a>bright*1.3: continue
        for c in(0,1):
            w=r.standard_normal(n);w=signal.sosfilt(signal.butter(2,[a,b],'bandpass',fs=SR,output='sos'),w)
            ir[:,c]+=w*np.exp(-6.91*t/(t60*k))*(1-np.exp(-t/(.008+.02*size)))
    ir=signal.sosfilt(signal.butter(1,bright,fs=SR,output='sos'),ir,axis=0)
    # reflexions en anneau : retours reguliers d'une rotonde
    e=np.zeros((n,2))
    for k in range(1,16):
        tt=.011*size*k*(1+r.uniform(-.13,.13));i=n_(tt)
        if i<n: 
            p=r.uniform(-.9,.9);e[i,0]+=np.sqrt(.5-.5*p)*.8**k*r.choice([-1,1]);e[i,1]+=np.sqrt(.5+.5*p)*.8**k*r.choice([-1,1])
    e=signal.sosfilt(signal.butter(1,min(bright,5200),fs=SR,output='sos'),e,axis=0)
    ir/=np.sqrt((ir**2).sum()/2);e/=np.sqrt((e**2).sum()/2)
    ir=ir*(1-er)+e*er
    if width<1:
        m=ir.mean(1,keepdims=True);ir=m+(ir-m)*width
    ir=np.vstack([np.zeros((n_(pre),2)),ir]);ir/=np.sqrt((ir**2).sum()/2)
    _ir[key]=ir;return ir
def conv(x,ir):
    """x (n,) ou (n,2) -> (n+len(ir)-1,2)"""
    if x.ndim==1: x=np.repeat(x[:,None],2,1)
    m=len(x)+len(ir)-1;L=next_fast_len(m)
    return irfft(rfft(x,L,axis=0)*rfft(ir,L,axis=0),L,axis=0)[:m]
ROOM =dict(t60=.45,pre=.003,bright=7000,damp=.7,size=.5,er=.6,s=3)
CELL =dict(t60=.8,pre=.005,bright=5500,damp=.6,size=.7,er=.55,s=5)
HALL =dict(t60=2.6,pre=.02,bright=6000,damp=.6,size=2.,er=.35,s=11)
ROTONDE=dict(t60=4.2,pre=.03,bright=5000,damp=.65,size=3.,er=.3,s=13)
ABYSS=dict(t60=7.5,pre=.045,bright=3600,damp=.7,size=4.,er=.15,s=17)
PLATE=dict(t60=1.7,pre=.008,bright=9000,damp=.4,size=.6,er=.15,s=19)
def pan(x,p,itd=True):
    """x mono, p -1..1 : loi puissance constante + petit retard interaural"""
    a=(p+1)*np.pi/4;d=int(abs(p)*.00055*SR) if itd else 0
    y=np.zeros((len(x)+d,2))
    y[(d if p>0 else 0):(d if p>0 else 0)+len(x),0]=x*np.cos(a)*1.414
    y[(d if p<0 else 0):(d if p<0 else 0)+len(x),1]=x*np.sin(a)*1.414
    return y
class Bus:
    """tampon stereo ; si loop, tout ce qui depasse la fin revient au debut"""
    def __init__(s,n,loop=True,tail=12.):
        s.n=n;s.loop=loop;s.b=np.zeros((n+n_(tail),2))
    def add(s,x,t,g=1.,p=0.):
        if x.ndim==1: x=pan(x,p) if p is not None else np.repeat(x[:,None],2,1)
        i=int(round(t*SR))
        if i<0:
            if s.loop:i+=s.n
            else: x=x[-i:];i=0
        if s.loop:
            while i>=s.n:i-=s.n
        e=min(len(x),len(s.b)-i)
        if e>0:s.b[i:i+e]+=x[:e]*g
        if s.loop and e<len(x): s.b[:len(x)-e]+=0  # queue negligeable
    def fold(s,b=None):
        b=s.b if b is None else b
        if not s.loop:return b
        y=b[:s.n].copy();r=b[s.n:]
        while len(r):
            k=min(len(r),s.n);y[:k]+=r[:k];r=r[k:]
        return y
    def dry(s):return s.fold()
    def wet(s,ir,hpf=0):
        x=s.b if not s.loop else s.fold()
        y=conv(x,make_ir(**ir))
        if hpf:y=hp(y,hpf)
        return s.fold(y) if s.loop else y[:len(s.b)]
def periodic(fn,x):
    """applique un traitement a etat a une boucle sans creer de couture"""
    return fn(np.concatenate([x,x]))[len(x):]
# ------------------------------------------------------------------ mastering
def lufs(x):
    x=x if x.ndim==2 else x[:,None]
    y=signal.lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],x,axis=0)
    y=signal.lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],y,axis=0)
    w=n_(.4);h=n_(.1)
    if len(y)<w: return -0.691+10*np.log10((y**2).mean(0).sum()*(2 if x.shape[1]==1 else 1)+1e-12)
    c=np.vstack([np.zeros((1,y.shape[1])),np.cumsum(y**2,0)]);i=np.arange(0,len(y)-w+1,h)
    p=((c[i+w]-c[i])/w).sum(1)*(1 if x.shape[1]==2 else 1)
    l=-0.691+10*np.log10(p+1e-12);p=p[l>-70]
    if not len(p):return -99.
    g=-0.691+10*np.log10(p.mean())-10;l=-0.691+10*np.log10(p+1e-12);p=p[l>g]
    return -0.691+10*np.log10(p.mean())
@njit(cache=True)
def _comp(d,thr,ratio,att,rel,knee):
    g=np.empty(len(d));e=0.
    for i in range(len(d)):
        o=d[i]-thr
        if o<=-knee/2:r=0.
        elif o<knee/2:r=(1/ratio-1)*(o+knee/2)**2/(2*knee)
        else:r=(1/ratio-1)*o
        e+=(r-e)*(att if r<e else rel);g[i]=e
    return g
def comp(x,thr=-20,ratio=2.,att=.02,rel=.2,knee=8,sc_hp=90,makeup=0.):
    m=x if x.ndim==1 else np.sqrt((x**2).mean(1))
    m=hp(m,sc_hp,1);p=np.sqrt(signal.lfilter([1-np.exp(-1/(.01*SR))],[1,-np.exp(-1/(.01*SR))],m**2)+1e-10)
    g=_comp(20*np.log10(p),thr,ratio,1-np.exp(-1/(att*SR)),1-np.exp(-1/(rel*SR)),knee)
    g=10**((g+makeup)/20);return x*(g if x.ndim==1 else g[:,None])
def limit(x,ceil=-1.5,look=.004,rel=.12):
    c=db(ceil);m=np.abs(x) if x.ndim==1 else np.abs(x).max(1)
    g=np.minimum(1,c/np.maximum(m,1e-9))
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    L=n_(look)*2+1;g=minimum_filter1d(g,L,mode='wrap');g=np.minimum(g,uniform_filter1d(minimum_filter1d(g,n_(rel)//2,mode='wrap'),n_(rel)//2,mode='wrap')*.5+g*.5)
    g=uniform_filter1d(g,L,mode='wrap')
    return x*(g if x.ndim==1 else g[:,None])
def warm(x,d=1.):
    return np.tanh(x*d+.06*d)/d-np.tanh(.06*d)/d
REF=dict(f=[31,50,80,125,250,500,1000,2000,4000,8000,14000],g=[-13,-7,-4.5,-4,-5,-6.5,-8.5,-11.5,-16,-23,-31])
def match_eq(x,amount=.6,clamp=6.,ref=None,tilt=0.):
    """rapproche l'equilibre spectral d'une courbe cible (phase nulle, circulaire donc sans couture)"""
    ref=ref or REF;n=len(x);X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(n,1/SR);P=(np.abs(X)**2).sum(1);c=np.array(ref['f'],float);e=[]
    for q in c:
        a=(f>=q/1.414)&(f<q*1.414);e.append(10*np.log10(P[a].sum()+1e-9))
    e=np.array(e);t=np.array(ref['g'],float)+tilt*np.log2(c/500);d=t-e;w=np.array([.3,1,1,1,1,1,1,1,.7,.4,.2]);d-=(d*w).sum()/w.sum();d=np.clip(d*amount,-clamp,clamp)
    g=np.interp(np.log2(np.maximum(f,10)),np.log2(c),d);g=np.convolve(np.pad(g,50,'edge'),np.ones(101)/101,'valid') if n>500 else g
    return np.fft.irfft(X*db(g)[:,None],n,axis=0)
def master(x,target=-20,loop=True,ceil=-1.5,glue=2.,air=0.,lo=30,sat=.6,eq=.6,tilt=0.):
    if eq:x=match_eq(x,eq,tilt=tilt)
    def f(y):
        y=hp(y,lo);
        if air:y=shelf(y,7000,air)
        y=y*db(-18-lufs(y));y=comp(y,-20,glue,.03,.25);y=warm(y,sat)
        # grave mono sous 110 Hz
        s=(y[:,0]-y[:,1])/2;m=y.mean(1);s=hp(s,110,2);return np.stack([m+s,m-s],1)
    y=periodic(f,x) if loop else f(x)
    y=y-y.mean(0)
    for _ in range(3):
        y=y*db(target-lufs(y));y=limit(y,ceil)
    return y
def write(name,x,q=.4,sr=SR):
    p=os.path.join(OUT,name+'.ogg');os.makedirs(os.path.dirname(p),exist_ok=True)
    x=np.asarray(x,'f4')
    with sf.SoundFile(p,'w',sr,1 if x.ndim==1 else x.shape[1],format='OGG',subtype='VORBIS',compression_level=1-q) as f:
        for i in range(0,len(x),65536):f.write(x[i:i+65536])
    return p
# ------------------------------------------------------------------ instruments
def H(x):  # humanise
    return x*(1+RNG.normal(0,.04))
def piano(note,dur=4.,vel=.6,soft=.6,detune=1.):
    """piano feutre : partiels inharmoniques, double decroissance, 2 cordes, marteau"""
    f0=hz(note);B=.00035*(f0/220)**1.1+.00006;k=np.arange(1,min(46,int(15000/f0)+1));f=f0*k*np.sqrt(1+B*k*k)
    hammer=(900+4200*vel**1.6)*(1-.55*soft)*(f0/220)**.25
    a=np.abs(np.sin(np.pi*k*.118))*np.exp(-f/hammer)/k**.55
    a=a*(1+.25*RNG.uniform(-1,1,len(k)));t1=(6.5*(220/f0)**.55)/(1+.16*k**.9);t1=np.clip(t1,.05,14)/2.2
    F=[];A=[];D=[]
    for c,(ct,ga) in enumerate([(-.55*detune,.5),(.6*detune,.42),(.05,.2)]):
        F.append(f*2**(ct/1200));A.append(a*ga);D.append(t1*(1.,.86,3.1)[c])
    y=partials(np.concatenate(F),np.concatenate(A),np.concatenate(D),dur+.6,.0025+.004*soft,ph=RNG.uniform(-.4,.4,3*len(f)))
    n=len(y);th=lp(noise(.06),420+500*vel,2)*np.exp(-t_(.06)/.012);y/=np.abs(y).max()+1e-9
    y[:len(th)]+=th/np.abs(th).max()*.10*(1+soft)
    e=np.ones(n);i=n_(dur);e[i:]=np.exp(-np.arange(n-i)/SR/.11);y*=e
    return fade(y*vel**1.3,.0005,.05)
def vibes(note,dur=3.,vel=.5,mute=0.,trem=0.):
    f=hz(note);d=(2.4*(440/f)**.6)*(1-.86*mute)
    y=partials([f,f*1.0008,f*4.01,f*9.9,f*2.02],[1,.4,.22*vel+.05,.07*vel,.02],[d,d*1.1,d*.28,d*.1,d*.4],dur,.0015,ph=0)
    h=lp(noise(.03),1800)*np.exp(-t_(.03)/.004);y[:len(h)]+=h*.12*vel
    if trem:y*=1-.35*trem*(.5-.5*np.cos(TAU*4.6*np.arange(len(y))/SR+RNG.uniform(0,TAU)))
    return fade(y*vel,.0005,.08)
def bass(note,dur=1.,vel=.7,slap=.3):
    """contrebasse pizzicato : guide d'onde + caisse"""
    f=hz(note);P=SR/f;n=n_(dur+.35);L=int(P*1.0)
    e=RNG.standard_normal(L);e=lp(e,500+1900*vel);e=e-e.mean();e*=np.hanning(L)**.3
    pk=int(P*.21);e=np.concatenate([e,np.zeros(pk)])-np.concatenate([np.zeros(pk),e])*.9
    y=ks(e,P,n,10**(-3/(f*(2.6*(80/f)**.35))),.25)
    y=y/np.abs(y).max();b=y+.8*bp(y,70,130,1)+.5*bp(y,180,260,1);b=lp(b,2400,1)
    c=bp(noise(.03),900,2600,1)*np.exp(-t_(.03)/.005);b[:len(c)]+=c*slap*.35
    en=np.ones(n);i=n_(dur);en[i:]=np.exp(-np.arange(n-i)/SR/.045);b=b*en;return fade(b/np.abs(b).max()*vel,.001,.03)
def bowed(note,dur=6.,vel=.5,ratios=(1,2.756,5.404,8.93),rough=.4,att=1.4,rel=2.):
    """metal frotte : paires de partiels desaccordes, souffle d'archet"""
    f=hz(note) if not isinstance(note,float) else note;n=n_(dur+rel);t=np.arange(n)/SR;y=np.zeros(n)
    for i,r in enumerate(ratios):
        g=(.42**i)*vel**(i*.5)
        for s in(-1,1):
            fr=f*r*2**(s*RNG.uniform(.6,2.6)/1200)
            am=1+.35*np.interp(t,np.linspace(0,n/SR,int(dur*1.6)+3),RNG.normal(0,1,int(dur*1.6)+3))
            pm=.12*np.sin(TAU*RNG.uniform(.12,.4)*t+RNG.uniform(0,6))
            y+=g*am*np.sin(TAU*fr*t+pm+RNG.uniform(0,6))
        if rough:
            z=bp(RNG.standard_normal(n),f*r*.985,f*r*1.015,1);y+=g*rough*.9*z/np.std(z)*.5
    e=env(n,[(0,0),(att*.5,.32),(att,.85),(dur*.7,1),(dur,.75),(dur+rel*.4,.2),(dur+rel,0)])
    return y*e*vel*.3
def strings(note,dur=4.,vel=.5,att=.6,rel=1.,voices=5,bright=.5,vib=1.,trem=0.):
    """section de cordes graves : scies desaccordees, formants de caisse, archet"""
    f=hz(note);n=n_(dur+rel);t=np.arange(n)/SR;L=np.zeros(n);R=np.zeros(n)
    for v in range(voices):
        det=RNG.normal(0,5)/1200;rt=RNG.uniform(4.6,6.);dep=vib*RNG.uniform(5,11)/1200
        ve=np.clip((t-.35)/.8,0,1);dr=np.interp(t,np.linspace(0,n/SR,int(dur*3)+4),RNG.normal(0,2.2/1200,int(dur*3)+4))
        fr=f*2**(det+dep*ve*np.sin(TAU*rt*t+RNG.uniform(0,6))+dr);ph=np.cumsum(fr)/SR+RNG.uniform()
        s=np.zeros(n);p=ph%1.;dt=fr/SR;s=2*p-1
        # polyBLEP
        a=p<dt;q=p[a]/dt[a];s[a]-=2*q-q*q-1;a=p>1-dt;q=(p[a]-1)/dt[a];s[a]-=q*q+2*q+1
        if trem:s*=1-trem*(.5+.5*np.sin(TAU*RNG.uniform(11,14)*t+RNG.uniform(0,6)))
        pn=RNG.uniform(-.8,.8);L+=s*np.sqrt(.5-.5*pn);R+=s*np.sqrt(.5+.5*pn)
    e=env(n,[(0,0),(att*.4,.35),(att,.92),(dur*.6,1),(dur,.86),(dur+rel*.35,.25),(dur+rel,0)])
    y=np.stack([L,R],1)/voices
    y+=(bp(RNG.standard_normal((n,2)),1200,5200,1))*.012*(1+vel)
    fc=(500+3200*bright*vel)*(.55+.45*e)+f*1.5
    y=np.stack([ladder(y[:,c],fc,.35) for c in(0,1)],1)
    y=peak(peak(peak(y,280,2.5,1.4),480,2.,2),2300,1.8,1.5);y=hp(y,max(28,f*.7),1)
    return y*e[:,None]*vel*.75
def choir(note,dur=4.,vel=.5,vowel='o',att=.9,rel=1.4,voices=6):
    f=hz(note);n=n_(dur+rel);t=np.arange(n)/SR;F={'o':[(400,60),(780,80),(2500,130),(3300,160)],'a':[(680,80),(1120,90),(2600,140),(3400,170)],'m':[(260,60),(1000,150),(2200,200),(3000,250)]}[vowel]
    G=[1,.45,.10,.06];o=np.zeros((n,2))
    for v in range(voices):
        fr=f*2**(RNG.normal(0,7)/1200+7/1200*np.sin(TAU*RNG.uniform(4.5,5.6)*t+RNG.uniform(0,6))*np.clip(t-.4,0,1)+np.interp(t,np.linspace(0,n/SR,int(dur*4)+4),RNG.normal(0,4/1200,int(dur*4)+4)))
        p=(np.cumsum(fr)/SR+RNG.uniform())%1.;s=np.where(p<.6,np.sin(np.pi*p/.6)**2,0)-.3
        s=np.diff(s,prepend=s[0])*SR/f/6+RNG.standard_normal(n)*.03
        z=sum(g*bp(s,a-b/1.4,a+b/1.4,1) for (a,b),g in zip(F,G));o+=pan(z,RNG.uniform(-.8,.8),False)
    e=env(n,[(0,0),(att*.5,.4),(att,.95),(dur*.7,1),(dur,.85),(dur+rel*.4,.22),(dur+rel,0)])
    return o*e[:,None]*vel/voices*2.2
def brass(note,dur=1.5,vel=.8,att=.05,rel=.4,voices=4,growl=.3):
    f=hz(note);n=n_(dur+rel);t=np.arange(n)/SR;o=np.zeros((n,2));e=env(n,[(0,0),(att,1),(att+.15,.82),(dur,.75),(dur+rel*.4,.2),(dur+rel,0)])
    for v in range(voices):
        fr=f*2**((RNG.normal(0,6)-25*np.exp(-t/.03))/1200)*(1+.002*np.sin(TAU*5*t+v));p=(np.cumsum(fr)/SR+RNG.uniform())%1.
        s=2*p-1;s=ladder(s,200+f*2+(3000*vel**1.5)*e**1.6+growl*350*np.sin(TAU*27*t),.3,1.6);o+=pan(s,(v/(voices-1)-.5)*1.2 if voices>1 else 0,False)
    return hp(o,30)*e[:,None]*vel/voices*1.6
def fork(note,dur=5.,vel=.4,beat=.35):
    """diapason : sinus pur, mode clang 6.27x bref, battement lent"""
    f=hz(note) if not isinstance(note,float) else note
    y=partials([f,f+beat,f*6.267,f*17.5],[1,.45,.16*vel,.03*vel],[dur*.42,dur*.36,.22,.05],dur,.002,ph=0)
    return fade(y*vel*.6,.001,.2)
def drum(f=60,dur=1.2,vel=.9,click=.4,bend=1.7,skin=.5):
    """grand tambour : modes de membrane + chute de hauteur + peau"""
    n=n_(dur);t=np.arange(n)/SR;fr=f*(1+(bend-1)*np.exp(-t/.028));ph=TAU*np.cumsum(fr)/SR
    y=np.sin(ph)*np.exp(-t/(dur*.24))+.42*np.sin(ph*1.593+1)*np.exp(-t/(dur*.12))+.26*np.sin(ph*2.136)*np.exp(-t/(dur*.08))+.16*np.sin(ph*2.65+2)*np.exp(-t/(dur*.06))
    s=lp(RNG.standard_normal(n),700+2600*vel)*np.exp(-t/.035)*skin+hp(RNG.standard_normal(n),1800)*np.exp(-t/.0035)*click*.35
    y=np.tanh((y+s*.55)*1.25*vel);return fade(y*vel*.8,.0006,.05)
METAL=np.array([1,1.42,1.87,2.31,2.76,3.19,3.93,4.51,5.4,6.2,7.31,8.93,10.2,11.9,13.6,15.7])
def metal(f=220,dur=1.5,vel=.8,damp=.5,hard=.6,spread=.05,modes=16,exc=None):
    """barre / porte metallique frappee"""
    r=METAL[:modes]*(1+RNG.normal(0,spread,modes));fr=f*r;t60=(dur*(1-.7*damp))*(1/(1+.35*np.arange(modes)))*RNG.uniform(.6,1.4,modes)*1.6+.03
    g=RNG.uniform(.4,1,modes)*np.exp(-np.arange(modes)*(.32-.22*hard))
    if exc is None:
        m=n_(.004+.01*(1-hard));exc=np.hanning(m)*(1+.5*RNG.standard_normal(m))
    y=modal(exc,fr,t60,g,n_(dur));y/=np.abs(y).max()+1e-9;return fade(y*vel,.0004,min(.1,dur*.2))
def brush(kind='swirl',dur=.5,vel=.5):
    n=n_(dur);t=np.arange(n)/SR
    if kind=='swirl':e=np.sin(np.pi*np.clip(t/dur,0,1))**1.3;z=bp(RNG.standard_normal(n),1400,7500,1)*(.8+.2*np.sin(TAU*31*t))
    else:e=np.exp(-t/(.03+.05*vel))+.25*np.exp(-t/.16);z=bp(RNG.standard_normal(n),700,8500,1)+.6*np.sin(TAU*185*t)*np.exp(-t/.03)
    return fade(z*e*vel*.28,.002,.03)
def hat(dur=.09,vel=.4,f=7000):
    n=n_(dur);t=np.arange(n)/SR;z=hp(RNG.standard_normal(n),f,3)+.4*bp(RNG.standard_normal(n),3500,6500,2);return fade(z*np.exp(-t/(dur*.28))*vel*.3,.001,.01)
def heart(vel=.8,f=46,gap=.24):
    n=n_(1.);y=np.zeros(n)
    for t0,g,ff in((0,1,f),(gap,.72,f*1.16)):
        m=n_(.42);t=np.arange(m)/SR;ph=TAU*np.cumsum(ff*(1+.9*np.exp(-t/.02)))/SR
        z=np.sin(ph)*np.exp(-t/.085)+.35*np.sin(2*ph)*np.exp(-t/.05)+lp(RNG.standard_normal(m),240)*np.exp(-t/.03)*1.2
        i=n_(t0);y[i:i+m]+=fade(z,.004,.05)*g
    return np.tanh(y*1.3)*vel*.7
def breath(dur=2.,inn=True,vel=.4,f=1.):
    n=n_(dur);t=np.arange(n)/SR;u=t/dur;e=(np.sin(np.pi*u**(.8 if inn else .45))**1.4)
    z=RNG.standard_normal(n);sw=(1+.35*u) if inn else (1.25-.45*u)
    y=np.zeros(n)
    for fc,g,w in((520,1,.5),(1350,.8,.4),(2700,.55,.35),(5200,.3,.5)):
        b=bp(z,fc*f*(1-w/2),fc*f*(1+w/2),1);y+=g*b/np.std(b)
    y=ladder(y*.25,900+4200*e*sw,.1);return fade(y*e*vel,.01,.02)
def whoosh(dur=.4,f0=400,f1=2400,vel=.6,q=.8,curve=1.,shape=.5):
    n=n_(dur);u=np.arange(n)/n;fc=f0*(f1/f0)**(np.sin(np.pi*u*.98)**curve);e=np.where(u<shape,np.sin(np.pi/2*u/shape)**2,np.cos(np.pi/2*(u-shape)/(1-shape))**1.6)
    z=RNG.standard_normal(n);y=ladder(z,fc,1.6*q)-.6*ladder(z,fc*.45,.3);return fade(y*e*vel,.002,.01)
