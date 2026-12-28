"""Bruitages et ambiances du monde ouvert.  python3 sfx2.py [regex]   (FORCE=1 pour refaire)"""
import sys,re,glob,zlib
from dsp import *
import sfx
from sfx import mixl,room,cut,N,E,thud,click,grit,flesh,rubble,tone,L,cyc,crowd,bed,wr,amb,drip,loadw,st,W,var
from music import glass,clar,pizz,rev,motif
from scipy.ndimage import uniform_filter1d
sfx.IMPACT=re.compile('step_(gra|woo)|land|super_jump|slam|shock|tk_|crash|jeep_start|gate_big|taser_shot|searchlight|relay_down|thunder|basket|boost_start|climb|deer')
out=sfx.out
REG={}
def reg(n,**k):
    def d(f):REG[n]=(f,k);return f
    return d
FORET=dict(t60=1.5,pre=.02,bright=3200,damp=.75,size=3.,er=.25,s=23)
VALLEE=dict(t60=5.5,pre=.12,bright=2600,damp=.8,size=6.,er=.35,s=29)
SOUT=dict(t60=5.,pre=.02,bright=3800,damp=.5,size=2.5,er=.4,s=31)
AM=26
# ------------------------------------------------------------------ matieres
def wbub(d,k,f0,f1,tau=.02,t0=0,spread=1.):
    y=np.zeros(n_(d+.2))
    for _ in range(int(k)):
        q=t0+RNG.beta(1.1,2.2)*d*spread;f=f0*(f1/f0)**RNG.random();T=RNG.uniform(.5,1.6)*tau*(600/f)**.5;t=t_(min(.18,T*6));z=np.sin(TAU*np.cumsum(f*(1+RNG.uniform(.5,3)*t/.1))/SR)*np.exp(-t/T)*np.clip(t/.0015,0,1)*(f0/f)**.3*RNG.uniform(.2,1);i=n_(q);m=min(len(z),len(y)-i)
        if m>0:y[i:i+m]+=z[:m]
    return y
def splash(d,lo,hi,tau,atk=.004):
    t=t_(d);z=N(d);return (ladder(z,lo+(hi-lo)*np.exp(-t/tau),.15)+.22*bp(z,2200,9500,1)*(1+lp(np.abs(N(d)),70)))*np.clip(t/atk,0,1)*np.exp(-t/(tau*1.3))
def cloth(d,v=1.,lo=350,hi=4200):
    t=t_(d);e=np.sin(np.pi*np.clip(t/d,0,1)**.7)**1.3;fl=lp(np.abs(N(d)),28,1);fl/=fl.max();return bp(N(d),lo,hi,1)*e*(.25+fl)*v
def wood(f=180,d=.25,v=1.):
    r=np.array([1,2.42,4.1,6.3,8.8])*f*(1+RNG.normal(0,.03,5));y=modal(np.hanning(90)*(1+.4*RNG.standard_normal(90)),r,d*np.array([1,.55,.35,.22,.15]),np.array([1,.7,.45,.3,.2]),n_(d*1.4));return y/np.abs(y).max()*v
def stones(d,k,f0=900,tau=.08):
    y=np.zeros(n_(d))
    for q in RNG.exponential(tau,int(k)):
        if q>d*.92:continue
        f=f0*2**RNG.uniform(-.8,1.6);z=modal(np.hanning(14),np.array([f,f*2.3,f*3.7]),np.array([.022,.014,.01]),np.array([1,.6,.4]),n_(.04));z=z/np.abs(z).max()*RNG.uniform(.15,1)*(f0/f)**.3+bp(N(.04),f*.7,min(f*4,14000),1)*E(.04,.005)*.25;i=n_(q);m=min(len(z),len(y)-i);y[i:i+m]+=z[:m]
    return y
def voc(f,form,rough=0.,nz=.1,rf=70,open_=.45):
    """source glottique (f: courbe Hz) + formants : cris d'animaux"""
    n=len(f);p=(np.cumsum(f*(1+.012*lp(RNG.standard_normal(n),40)*8))/SR)%1.;s=np.where(p<open_,np.sin(np.pi*p/open_)**2,0);s=np.diff(s,prepend=0)*SR/np.maximum(f,50)/4
    s=s*(1-rough*(.5+.5*np.sin(TAU*rf*np.arange(n)/SR+3*lp(RNG.standard_normal(n),12))))+RNG.standard_normal(n)*nz
    return sum(g*bp(s,c*(1-w/2),c*(1+w/2),1) for c,w,g in form)
def cur(d,pts):return env(n_(d),pts)
def gust(m,rate=.18,lo=.25):
    a=loopctl(m,rate,lo,1.);return a*(.85+.15*loopctl(m,rate*5))
def wind(m,rate=.18,lo=.3,f=(180,1300),hiss=.15,low=.6):
    """vent stereo decorrele : la brillance suit la rafale"""
    g=gust(m,rate,lo);y=np.zeros((m,2))
    for c in(0,1):
        k=np.roll(g,int(.35*SR)*c);y[:,c]=low*loopnoise(m,35,f[0]*1.4,-3)*k+loopnoise(m,f[0],f[1]*.6,-3)*k**1.5*.6+loopnoise(m,f[1]*.5,f[1]*2,-4)*k**2.6*.4+hiss*loopnoise(m,2500,9000,-3)*k**3
    return y,g
def bird(kind):
    """petits motifs d'oiseaux, tous originaux"""
    def s(f0,f1,d,v=1.,tr=0,trf=30):
        t=t_(d);u=t/d;f=f0*(f1/f0)**u;x=np.sin(TAU*np.cumsum(f*(1+tr*np.sin(TAU*trf*t)))/SR);return x*np.sin(np.pi*u**.8)**1.2*v
    G=lambda q:np.zeros(n_(q))
    if kind==0:   # mesange : deux notes alternees
        r=RNG.uniform(.95,1.05);return np.concatenate([np.concatenate([s(4700*r,4600*r,.11),G(.05),s(3500*r,3450*r,.14,.8),G(.09)]) for _ in range(RNG.integers(3,6))])
    if kind==1:   # pouillot : cascade descendante
        return np.concatenate([np.concatenate([s(f*1.15,f,.06+.012*i,.5+.06*i),G(.035)]) for i,f in enumerate(np.linspace(6200,2700,13)*RNG.uniform(.97,1.03))])
    if kind==2:   # grive : phrases flutees repetees deux fois
        p=[np.concatenate([s(RNG.uniform(1900,3300),RNG.uniform(1900,3300),RNG.uniform(.08,.2),1,RNG.choice([0,.02]),28),G(.03)]) for _ in range(3)];p=np.concatenate(p);return np.concatenate([p,G(.12),p,G(.1),s(4200,3600,.3,.4,.06,34)])
    if kind==3:   # coucou, tierce de fa# mineur
        return np.concatenate([s(hz('C#5')*1.01,hz('C#5')*.99,.17),G(.17),s(hz('A4'),hz('A4')*.985,.26,.85)]*1)
    if kind==4:   # pic
        y=np.zeros(n_(.9))
        for i in range(15):q=.05+i*.047*(1-.012*i);z=wood(620,.05)*(.5+.5*np.sin(np.pi*(i+1)/16));k=n_(q);y[k:k+len(z)]+=z[:len(y)-k]
        return y
    if kind==5:   # moineaux
        return np.concatenate([np.concatenate([s(RNG.uniform(3200,4200),RNG.uniform(2600,3600),.05+.03*RNG.random(),RNG.uniform(.4,1),.04,60),G(RNG.uniform(.05,.25))]) for _ in range(RNG.integers(3,8))])
def cricket(d,f,rate=15.,grp=3):
    """grillon : trains de pulsations"""
    y=np.zeros(n_(d));q=0
    while q<d-.3:
        for k in range(grp):
            t=t_(.028);z=np.sin(TAU*f*t)*np.sin(np.pi*t/.028)**1.5;i=n_(q+k*.036);m=min(len(z),len(y)-i);y[i:i+m]+=z[:m]
        q+=1/rate*grp*2.4*RNG.uniform(.97,1.03)
    return y
def f_crow(v=0):
    p=[]
    for i in range([3,2,1][v%3]):
        d=RNG.uniform(.24,.34)*(1.4 if v==2 else 1);f=cur(d,[(0,430),(.04,560),(d*.6,520),(d,400)])*RNG.uniform(.95,1.05);x=voc(f,[(1150,.35,1.),(1750,.3,.8),(2900,.35,.4),(5200,.4,.12)],.75,.35,85);x=np.tanh(x/np.abs(x).max()*2.2)*cur(d,[(0,0),(.02,1),(d*.7,.85),(d,0)]);p+=[x,np.zeros(n_(RNG.uniform(.16,.3)))]
    return np.concatenate(p)
def f_owl(v=0):
    def h(d,g,f=hz('F#4')):t=t_(d);e=np.sin(np.pi*np.clip(t/d,0,1)**.75)**1.3;fr=f*(1-.05*np.exp(-t/.05)-.03*t/d);return (np.sin(TAU*np.cumsum(fr*(1+.006*np.sin(TAU*6*t)))/SR)+.10*np.sin(2*TAU*np.cumsum(fr)/SR)+.06*bp(N(d),300,900,1))*e*g
    G=lambda q:np.zeros(n_(q));return np.concatenate([h(.55,.9),G(.9),h(.14,.4),G(.09),h(.16,.6),G(.08),h(.95,1.)]) if v%2==0 else np.concatenate([h(.3,.7),G(.25),h(.75,1.)])
def f_wolf(v=0):
    d=[4.2,3.4][v%2];a=[330,300][v%2];f=cur(d,[(0,a),(.45,a*1.75),(d*.35,a*1.86),(d*.62,a*1.78),(d*.8,a*1.42),(d,a*1.02)]);t=t_(d);f=lp(f-f[0],6,1)+f[0];f=f*(1+.010*np.sin(TAU*5.1*t)*np.clip(t-1,0,1))
    ph=TAU*np.cumsum(f)/SR;x=sum(g*np.sin(k*ph+k) for k,g in((1,1),(2,.42),(3,.2),(4,.08),(5,.03)));x+=.05*bp(N(d),500,2400,1);return x*cur(d,[(0,0),(.25,.6),(.8,1),(d*.7,.9),(d*.9,.4),(d,0)])
# ------------------------------------------------------------------ pas et corps
@reg('step_grass')
def _(n):var(n,4,lambda i:mixl((bp(N(.16),900,6500,1)*np.sin(np.pi*np.linspace(0,1,n_(.16))**.45)**2*(.4+lp(np.abs(N(.16)),60)),0,-3),(grit(.16,260,2200,9000,.05),.005,-5),(lp(thud(74,.13,.8,1.4,.028),600),.004,-3),(bp(N(.1),1500,6000,1)*np.sin(np.pi*np.linspace(0,1,n_(.1)))**2,.09+RNG.uniform(0,.03),-13)),pk=-7)
@reg('step_gravel')
def _(n):var(n,4,lambda i:mixl((stones(.26,46,1500,.045),0,0),(stones(.2,16,2300,.04),.085,-6),(bp(N(.1),1200,8000,1)*E(.1,.02),0,-8),(thud(88,.1,.7,1.4,.02),0,-4)),pk=-6)
@reg('step_wood')
def _(n):
    def f(i):
        b=RNG.uniform(.9,1.1);x=mixl((wood(138*b,.3),0,0),(thud(86*b,.14,.9,1.4,.03),0,-2),(click(.014,1200,5000,.0025),0,-9),(wood(205*b,.16),.07,-10));return room(x if i!=3 else mixl((x,0,0),(voc(cur(.22,[(0,160),(.22,240)]),[(620,.3,1),(1400,.3,.5)],0,.02)*np.sin(np.pi*np.linspace(0,1,n_(.22))),.08,-26)),ROOM,-14)
    var(n,4,f,pk=-5)
@reg('step_snow')
def _(n):
    def f(i):
        d=.3;y=np.zeros(n_(d))
        for q in np.sort(RNG.uniform(0,.20,60)):k=n_(q);z=bp(N(.018),500*RNG.uniform(.7,1.4),3600*RNG.uniform(.7,1.4),1)*E(.018,.005)*RNG.uniform(.2,1);y[k:k+len(z)]+=z
        t=t_(d);sq=bp(N(d),900,2100,2)*(.5+.5*np.sin(TAU*(75+90*t)*t))*np.sin(np.pi*np.clip(t/.24,0,1))**1.5;return mixl((y*np.sin(np.pi*np.clip(t/.25,0,1)**.7)**.8,0,0),(sq,0,-1),(lp(thud(70,.16,.8,1.3,.035),400),0,-2))
    var(n,4,f,pk=-7)
@reg('step_water')
def _(n):var(n,4,lambda i:mixl((splash(.34,500,5200,.05),0,0),(wbub(.35,26,450,2400,.016),.01,1),(thud(80,.12,.7,1.5,.025),0,-3),(wbub(.4,10,1500,5000,.006),.08,-6)),pk=-6)
@reg('cloth_move')
def _(n):var(n,4,lambda i:cloth(.2+.05*i),pk=-13)
def hff(inn,d=.22,v=1.,f=1.05):return breath(d,inn,v,f)
@reg('jump')
def _(n):var(n,3,lambda i:mixl((bp(N(.06),300,2600,1)*E(.06,.012),0,-4),(thud(95,.1,.7,1.6,.02),0,-2),(whoosh(.3,220,1100+150*i,1,.5,1,.35),.02,-8),(cloth(.24),.03,-8),(hff(False,.2,1.,1.1),0,-9)),pk=-7)
@reg('double_jump')
def _(n):
    def f(i):
        t=t_(.4);s=np.sin(TAU*np.cumsum(70+150*np.exp(-t/.05))/SR)*E(.4,.09);return room(mixl((s,0,0),(bp(N(.12),500,5000,1)*E(.12,.018),0,-3),(whoosh(.45,260,2600,1,.8,.8,.2),.0,-2),(fork('F#5' if i==1 else 'C#5',.8,.5,1.),0,-13),(cloth(.3),.05,-10)),HALL,-17)
    var(n,2,f,pk=-4)
@reg('land_soft')
def _(n):var(n,3,lambda i:mixl((thud(78,.2,.9,1.5,.04),0,0),(lp(N(.08),1500)*E(.08,.014),0,-3),(bp(N(.12),600,3500,1)*E(.12,.03),.012,-12),(cloth(.18),.03,-10)),pk=-7)
@reg('land_hard')
def _(n):var(n,3,lambda i:room(np.tanh(mixl((thud(50,.4,1.,2.,.09),0,2),(flesh(),0,0),(lp(N(.2),700)*E(.2,.035),0,0),(rubble(.7,16,520,.12),.02,-6),(hff(False,.26,1.,.9),.05,-9))*1.3),HALL,-18),pk=-2)
@reg('climb_grab')
def _(n):var(n,4,lambda i:mixl((bp(N(.05),500,3800,1)*E(.05,.009),0,0),(thud(130,.08,.8,1.4,.016),0,0),(grit(.22,90,1500,7000,.07),.02,-9),(cloth(.14),.03,-11)),pk=-7)
@reg('slide')
def _(n):var(n,2,lambda i:mixl((bp(N(.85),350,4200,1)*cur(.85,[(0,0),(.04,1),(.45,.6),(.85,0)])*(.6+.6*lp(np.abs(N(.85)),45)),0,0),(grit(.8,150,1200,7000,.3),0,-7),(lp(N(.8),260)*cur(.8,[(0,0),(.05,1),(.8,0)]),0,-3),(cloth(.4),.02,-9)),pk=-5)
@reg('swim_stroke')
def _(n):var(n,3,lambda i:mixl((splash(.55,350,2800,.14,.05),0,-2),(wbub(.8,34,260,1400,.03),.08,0),(whoosh(.6,160,700,1,.4,1,.4),0,-6),(wbub(.5,12,1400,4500,.006),.25,-8)),pk=-6)
@reg('splash_big')
def _(n):var(n,2,lambda i:room(np.tanh(mixl((thud(55,.5,1,2.2,.11),0,1),(splash(1.3,260,8500,.22),0,3),(splash(1.2,300,3000,.3,.25),.18,-5),(wbub(1.4,90,180,1500,.035),.06,0),(wbub(1.5,50,1500,6000,.006),.35,-7))*1.1),FORET,-16),pk=-2)
@reg('breath_run')
def _(n):var(n,4,lambda i:mixl((breath(.26,True,.8,1.12+.03*i),0,-3),(breath(.30,False,1.,.98+.03*i),.27,0)),pk=-12)
@reg('hood')
def _(n):out(n,mixl((cloth(.34,1,250,5000),0,0),(cloth(.16,1,500,7000),.2,-3),(lp(thud(85,.1,.6,1.2,.03),350),.3,-4),(breath(.4,False,.5,.8),.3,-14)),-8)
# ------------------------------------------------------------------ dons
@reg('charge_loop',loop=True)
def _(n):
    m=L(3);y=sum(g*np.sin(cyc(m,f)+.7*np.sin(cyc(m,k+1.))) for k,(f,g) in enumerate(((46.33,1),(47,.7),(92.33,.6),(138.67,.35),(185.,.3),(370,.12),(371.33,.12),(554.33,.06))))
    y*=1+.3*np.sin(cyc(m,12));y+=.40*loopnoise(m,120,900,-3)*(.6+.4*np.sin(cyc(m,12)+1))+.10*loopnoise(m,2000,7000,-3)*(.5+.5*np.sin(cyc(m,24)))**2;out(n,np.tanh(y*.7),-3,-19,True)
def boom(f1=30,sweep=90,tau=.3,air=4200,at=.16,d=2.):
    t=t_(d);s=np.sin(TAU*np.cumsum(f1+sweep*np.exp(-t/.07))/SR)*np.exp(-t/tau)*np.clip(t/.002,0,1);a=ladder(N(d),130+air*np.exp(-t/at),.4)*np.exp(-t/(at*2))*np.clip(t/.008,0,1);return mixl((s,0,2),(a,0,3),(bp(N(.08),600,9000,1)*E(.08,.007),0,2))
@reg('super_jump')
def _(n):var(n,2,lambda i:room(np.tanh(mixl((boom(29,95,.38,5200,.2,2.2),0,1),(whoosh(1.5,170,2600,1,.9,.55,.16),.04,1),(rubble(1.5,60,330,.3),.03,-4),(fork('F#4',1.8,1,1.5),0,-15),(grit(1.4,90,900,6000,.4),.05,-12))*1.45),VALLEE,-17),pk=-1.6)
@reg('boost_start')
def _(n):out(n,room(np.tanh(mixl((rev(whoosh(.2,200,1800,1,.8,1,.3)),0,-7),(boom(38,120,.2,6500,.12,1.2),.2,0),(whoosh(1.,300,3600,1,.9,.6,.12),.2,1),(fork('C#5',1.2,1.,2.),.2,-15))*1.4),VALLEE,-18),-1.8)
@reg('boost_loop',loop=True)
def _(n):
    m=L(4);p=.5+.5*np.sin(cyc(m,5));g=.7+.3*loopctl(m,1.5);o=np.zeros((m,2))
    for c in(0,1):o[:,c]=loopnoise(m,60,500,-3)*(.6+.4*p**3)+loopnoise(m,500,2600,-3)*.45*np.roll(g,c*9000)+loopnoise(m,2600,9000,-4)*.16*(.6+.4*p)
    B=Bus(m,True,2)
    for k in range(20):B.add(thud(62,.16,.9,1.7,.03),k*.2,1.1 if k%2 else .9,.12*(-1)**k)
    o+=B.fold()+sum(q*np.sin(cyc(m,f)+.5*np.sin(cyc(m,.5)))for f,q in((92.5,.3),(185,.18),(277.5,.1)))[:,None];out(n,o,-3,-19,True)
@reg('glide_loop',loop=True)
def _(n):
    m=L(6);y,g=wind(m,.5,.55,(220,1500),.12,.3);fl=np.clip(np.sin(cyc(m,7))+.6*np.sin(cyc(m,11.5)+1),0,2)**2;y+=(loopnoise(m,250,1800,-3)*fl*.14*(.5+.5*loopctl(m,.8)))[:,None]
    for k,(f,a) in enumerate((('F#4',.10),('C#5',.07),('G#5',.035))):y+=a*np.stack([np.sin(cyc(m,hz(f))+.8*np.sin(cyc(m,1/6)+k)),np.sin(cyc(m,hz(f)+.5)+k)],1)*(.6+.4*np.sin(cyc(m,1/3)+k*2))[:,None]
    out(n,y,-4,-22,True)
@reg('dive_loop',loop=True)
def _(n):
    m=L(4);g=.75+.25*loopctl(m,2.);o=np.zeros((m,2))
    for c in(0,1):o[:,c]=loopnoise(m,80,700,-2)*.8+loopnoise(m,700,4200,-2)*.7*np.roll(g,c*7000)+loopnoise(m,4000,11000,-3)*.28+sum(a*loopnoise(m,f*.975,f*1.025,0,4) for f,a in((740,.30),(1110,.22),(1480,.13)))*np.roll(g,c*5000)**2
    o*=(1+.16*np.sin(cyc(m,17)))[:,None];out(n,o,-3,-18,True)
@reg('wind_loop',loop=True)
def _(n):m=L(8);y,g=wind(m,.4,.6,(170,1500),.16,.7);out(n,y,-3,-21,True)
@reg('slam')
def _(n):var(n,2,lambda i:room(np.tanh(mixl((boom(27,110,.42,3800,.17,2.2),0,2),(flesh(),0,2),(rubble(2.2,110,260,.35),.01,1),(metal(98,1.6,.8,.3,.4),0,-8),(rubble(1.8,30,900,.6),.15,-6))*1.5),VALLEE,-15),pk=-1.6)
@reg('shockwave')
def _(n):
    def f(i):
        t=t_(1.6);r=ladder(N(1.6),260+5200*np.sin(np.pi*np.clip(t/.55,0,1)**.5)**2*np.exp(-t/.4),.9)*np.clip(t/.01,0,1)*np.exp(-t/.35);return room(np.tanh(mixl((boom(34,130,.3,3000,.1,1.4),0,1),(r,.03,3),(fork('F#4',1.8,1.,4.),0,-9),(fork('F#3',1.8,1.,3.),0,-8),(bowed(float(hz('F#4')),.5,.9,(1,1.414,2.756),.5,.05,.7),0,-10))*1.35),VALLEE,-14)
    var(n,2,f,pk=-1.6)
@reg('tk_impact')
def _(n):var(n,4,lambda i:room(np.tanh(mixl((thud(64,.4,1,2.1,.08),0,1),(flesh(),0,0),(metal([210,340,165,270][i-1],.9,.9,.5,.7),.002,-5),(wood([190,150,240,170][i-1],.3),0,-3),(rubble(.8,24,600,.14),.02,-6))*1.35),HALL,-16),pk=-2)
# ------------------------------------------------------------------ machines
def engine(m,rpm,load=.5,cyl=4,seed_=1):
    """explosions dans une ligne d'echappement ; boucle parfaite"""
    r=np.random.default_rng(seed_);T=m/SR;k=max(1,round(rpm/120*T))*cyl;ex=np.zeros(m);per=m/k;cg=1+r.normal(0,.10,cyl)
    for i in range(k):
        p=int((i+r.normal(0,.012))*per)%m;l=int(SR*(.0035+.002*(1-load)));z=np.hanning(l)*cg[i%cyl]*(1+r.normal(0,.07));idx=(p+np.arange(l))%m;ex[idx]+=z;idx=(p+np.arange(l*3))%m;ex[idx]+=.22*load*np.hanning(l*3)*r.standard_normal(l*3)
    f=np.array([62,118,187,310,455,690,1050,1720.]);g=np.array([1,.95,.8,.55,.45,.35,.25,.14])*(1+load*np.linspace(0,.9,8));t60=np.array([.10,.09,.07,.05,.04,.03,.022,.015])
    y=periodic(lambda x:modal(x,f,t60,g,len(x)),ex);y/=np.std(y);y=np.tanh(y*(.7+.8*load));fc=k/T
    y+=.10*loopnoise(m,900,5000,-3)*(1+.6*np.sin(cyc(m,fc)))+.05*loopnoise(m,3000,9000)*(np.sin(cyc(m,fc/2))>.8)+load*.10*np.sin(cyc(m,fc*4.7))+load*.06*np.sin(cyc(m,fc*7.1));return y
@reg('jeep_idle',loop=True)
def _(n):m=L(4);y=engine(m,780,.15)*(1+.05*loopctl(m,2.,-1,1));out(n,y,-3,-21,True)
@reg('jeep_drive',loop=True)
def _(n):m=L(4);y=engine(m,2250,.75,4,2)+.45*loopnoise(m,60,900,-3)*(.8+.2*loopctl(m,3.))+.10*loopnoise(m,1200,6000,-3);out(n,y,-3,-19,True)
@reg('jeep_start')
def _(n):
    q=np.concatenate([(np.sin(TAU*np.cumsum(np.full(n_(.13),95.))/SR)*.4+bp(N(.13),250,2600,1)*.5+.25*np.sin(TAU*np.cumsum(np.full(n_(.13),610.))/SR))*np.sin(np.pi*np.linspace(0,1,n_(.13)))**.5*g for g in(1,.85,.95,.8,1.)]);d=1.9;t=t_(d);f=(24+62*np.exp(-t/.35)*np.clip(t/.08,0,1));ph=np.cumsum(f)/SR;pul=np.maximum(0,1-(ph%1)*f*.22/ (f/20))*1.
    ex=np.clip(np.sin(TAU*(ph%1)),0,1)**6;y=modal(ex*(1+.3*N(d)),np.array([62,118,187,310,455,690,1050.]),np.array([.1,.09,.07,.05,.04,.03,.02]),np.array([1,1,.9,.7,.6,.45,.3]),n_(d));y=np.tanh(y/np.std(y)*.9)*np.clip(t/.05,0,1)*np.clip((d-t)/.6,0,1);out(n,room(mixl((metal(900,.08,.5,.7,.8),0,-8),(q,.08,-4),(y,.70,0)),FORET,-20),-3)
@reg('jeep_horn')
def _(n):
    t=t_(.75);y=np.tanh(1.8*sum(np.sin(TAU*np.cumsum(f*(1-.03*np.exp(-t/.03)))/SR*k+k)/k for f in(369.99,440.) for k in(1,2,3,4,5,6)))*cur(.75,[(0,0),(.015,1),(.68,.95),(.75,0)]);out(n,room(bp(y,280,4200,1),VALLEE,-15),-4)
@reg('crash')
def _(n):var(n,2,lambda i:room(np.tanh(mixl((boom(40,70,.2,3500,.08,1.2),0,0),(metal([155,190][i-1],1.8,1,.35,.6),0,0),(metal(420,1.2,1,.4,.8),.03,-3),*[(metal(RNG.uniform(300,2200),RNG.uniform(.2,.8),.8,.5,.8),q,-6-6*q) for q in RNG.exponential(.25,16) if q<1.5],*[(metal(RNG.uniform(2500,6000),.25,.6,.5,.9,.1,7),q,-13-5*q) for q in .05+RNG.exponential(.2,22) if q<1.4])*1.25),HALL,-14),pk=-1.8)
@reg('helico_loop',loop=True)
def _(n):
    m=L(4);bl=np.mod(np.arange(m)/m*44,1.);sl=np.exp(-bl/.10)*np.clip(bl/.012,0,1);sl2=np.exp(-((bl+.93)%1.)/.2);y=np.sin(cyc(m,55)+2)*sl*.9+loopnoise(m,45,260,-2)*sl*1.1+loopnoise(m,260,2200,-3)*(.25+sl*.8)*.6+loopnoise(m,2000,7000,-3)*(.1+.2*sl2)*.5
    y+=.10*np.sin(cyc(m,985))+.06*np.sin(cyc(m,1478.5))+.04*np.sin(cyc(m,2210)+np.sin(cyc(m,11)))+.12*np.sin(cyc(m,92.5));out(n,np.tanh(y*.8),-3,-18,True)
@reg('siren_far',loop=True)
def _(n):
    m=L(8);u=np.arange(m)/m;f=330+250*np.sin(np.pi*u)**.8;ph=np.cumsum(f)/SR;ph*=round(ph[-1])/ph[-1];s=sum(np.sin(TAU*k*ph)/k**1.3 for k in(1,2,3,4,5))*(.35+.65*np.sin(np.pi*u)**.7);B=Bus(m,True,8);B.add(periodic(lambda x:lp(x,1700,1),s),0,1,None);y=B.dry()*.25+B.wet(VALLEE)*.9;out(n,y.mean(1),-4,-21,True)
def bell(f,d,v=1.,bright=1.,strike=1.):
    r=np.array([.5,1,1.19,1.5,2,2.51,2.66,3.01,4.1,5.43,6.8]);g=np.array([.55,.8,.75,.35,1,.35,.3,.35,.25*bright,.15*bright,.09*bright]);t=np.array([1.3,.75,.55,.38,.32,.18,.16,.13,.09,.06,.04])*d
    y=partials(np.concatenate([f*r,f*r*1.0012]),np.concatenate([g,g*.6]),np.concatenate([t,t])/2.2,d,.0015,ph=0);y=y/np.abs(y).max();c=click(.03,1500,9000,.004);y[:len(c)]+=c*.35*strike;return fade(y*v,.0005,.3)
@reg('bell')
def _(n):
    y=[(bell(hz('C#5'),1.9,RNG.uniform(.85,1.),1.8,1.2),i*.36,0) for i in range(6)];out(n,room(mixl(*y,(metal(310,.3,.6,.7,.5),0,-14)),VALLEE,-13),-3)
@reg('church_bell')
def _(n):out(n,room(mixl((bell(hz('F#4'),5.5,1.,.8),0,0),(bell(hz('F#3'),5.,.5,.4,.3),0,-8)),VALLEE,-9),-3)
@reg('gate_big')
def _(n):
    d=3.4;t=t_(d);r=modal(bp(N(d),200,2600,1)*(.5+.5*np.sin(TAU*(9+2*t)*t))*.02,np.array([92,187,265,411,655,980.]),np.array([.5,.45,.35,.25,.18,.12]),np.array([1,.8,.8,.6,.5,.35]),n_(d));r=r/np.abs(r).max()*cur(d,[(0,0),(.3,1),(2.8,.8),(3.4,0)]);mo=(np.sin(TAU*49*t)+.5*np.sin(TAU*98*t)+.3*np.sin(TAU*294*t))*cur(d,[(0,0),(.25,1),(3.1,1),(3.4,0)]);out(n,room(mixl((metal(160,1.,.9,.5,.5),0,-2),(thud(60,.4,1,1.6,.08),0,0),(r,.15,-3),(mo,.1,-13),(thud(42,.8,1,1.8,.17),3.45,2),(metal(98,2.4,1,.2,.4),3.45,-2)),VALLEE,-13),-2)
@reg('taser_shot')
def _(n):
    t=t_(.42);b=np.zeros(len(t));q=.03
    while q<.4:i=n_(q);z=click(.012,1800,12000,.0016)*RNG.uniform(.4,1);m=min(len(z),len(b)-i);b[i:i+m]+=z[:m];q+=RNG.uniform(.008,.016)
    out(n,room(mixl((bp(N(.05),700,8000,1)*E(.05,.007),0,2),(thud(130,.1,1,1.8,.02),0,0),(whoosh(.18,900,4500,1,.6,1,.2),.01,-7),(b*E(.42,.2),0,-1)),HALL,-17),-2.5)
@reg('searchlight')
def _(n):t=t_(1.1);out(n,room(mixl((metal(260,.35,.9,.7,.5),0,-1),(thud(85,.14,1,1.5,.03),0,0),((np.sin(TAU*100*t)+.5*np.sin(TAU*200*t)+.25*np.sin(TAU*600*t)+.1*bp(N(1.1),2000,6000,1))*cur(1.1,[(0,0),(.02,1),(.3,.4),(1.1,0)]),.02,-10)),HALL,-14),-4)
@reg('relay_hum',loop=True)
def _(n):
    m=L(4);p=.5+.5*np.sin(cyc(m,1));y=sum(g*np.sin(cyc(m,f)+.5*np.sin(cyc(m,.25*(k+1)))) for k,(f,g) in enumerate(((50,.6),(100,.8),(150,.3),(200,.35),(300,.15),(739.75,.10),(740.5,.10),(1109,.05))))*(.75+.25*p)+.14*loopnoise(m,1500,6500,-3)*(.4+.6*p**2)+.20*np.sin(cyc(m,370)+2*np.sin(cyc(m,1)))*p**2;out(n,y,-4,-21,True)
@reg('relay_down')
def _(n):
    d=2.6;t=t_(d);f=740*np.exp(-t*.95)+30;ph=TAU*np.cumsum(f)/SR;s=(np.sin(ph)+.5*np.sin(ph*.5)+.35*np.sin(1.5*ph)+.3*np.sin(.25*ph))*cur(d,[(0,1),(1.8,.8),(2.6,0)])*(1-.4*(RNG.random(60)<.35).repeat(n_(d)//60+1)[:len(t)]*np.exp(-t));out(n,room(np.tanh(mixl((metal(720,.4,.9,.6,.9),0,-2),(bp(N(.25)*(RNG.random(n_(.25))<.05)*5,1500,9000,1),0,-1),(s,.03,-3),(boom(30,60,.3,2200,.12,1.6),2.3,0),(metal(123,2.2,1,.2,.4),2.32,-4),(fork('F#4',2.4,1.,.6),2.35,-8))*1.15),VALLEE,-11),-1.8)
# ------------------------------------------------------------------ nature
@reg('thunder')
def _(n):
    def f(i):
        d=6.5;y=np.zeros(n_(d));t=t_(d)
        for q,g in[(0,1.)]+[(x,RNG.uniform(.25,.9)) for x in np.sort(RNG.uniform(.15,3.6,12))]:
            L_=RNG.uniform(.5,1.6);z=ladder(N(L_),50+[2600,900,300][i-1]*np.exp(-q/1.1)*E(L_,.09)+110*np.exp(-q/3),.2)*np.clip(t_(L_)/RNG.uniform(.004,.08),0,1)*E(L_,L_*.28)*g*np.exp(-q/2.6);k=n_(q);m=min(len(z),len(y)-k);y[k:k+m]+=z[:m]
        if i==1:y=mixl((y,0,0),(bp(N(.3),900,9000,1)*E(.3,.03)*(1+2*(RNG.random(n_(.3))<.01)),0,-12))
        return room(np.tanh(y/np.abs(y).max()*2.4),VALLEE,-8)
    var(n,3,f,pk=-2)
@reg('crow')
def _(n):var(n,3,lambda i:room(f_crow(i-1),FORET,-14),pk=-5)
@reg('owl')
def _(n):var(n,2,lambda i:room(f_owl(i-1),VALLEE,-15),pk=-6)
@reg('wolf')
def _(n):var(n,2,lambda i:room(f_wolf(i-1),VALLEE,-10),pk=-5)
@reg('deer')
def _(n):
    def f(i):
        d=[1.7,1.1][i-1];x=voc(cur(d,[(0,95),(.25,165),(d*.5,185),(d,110)]),[(420,.5,1),(800,.4,.8),(1500,.4,.4),(2600,.4,.15)],.6,.18,38);return room(np.tanh(x/np.abs(x).max()*2)*cur(d,[(0,0),(.15,.8),(d*.5,1),(d,0)]),FORET,-11)
    var(n,2,f,pk=-5)
@reg('fire_loop',loop=True)
def _(n):
    m=L(8);y=.5*loopnoise(m,40,260,-3)*(.6+.4*loopctl(m,3.))+.16*loopnoise(m,300,1800,-4)*(.4+.6*loopctl(m,4.))+.05*loopnoise(m,2000,8000,-2);B=Bus(m,True,1)
    for q in RNG.uniform(0,8,110):B.add(click(.02,900*RNG.uniform(.6,2),9000,.0022),q,RNG.exponential(.55),0)
    for q in RNG.uniform(0,8,7):B.add(mixl((wood(RNG.uniform(500,900),.05),0,0),(grit(.2,120,1500,9000,.05),.005,-3)),q,.9,0)
    out(n,y+B.dry().mean(1)*.8,-3,-22,True)
@reg('waterfall_loop',loop=True)
def _(n):m=L(8);o=np.stack([loopnoise(m,60,500,-2)*(.85+.15*loopctl(m,2.))+loopnoise(m,500,3000,-2)*.7*(.85+.15*loopctl(m,4.))+loopnoise(m,3000,11000,-3)*.35 for _ in(0,1)],1);B=Bus(m,True,1);B.add(wbub(7.6,260,200,1500,.03,0,1.),0,.25,0);out(n,o+B.dry(),-3,-20,True)
@reg('basket')
def _(n):
    def f(i):
        b=lambda v:mixl((thud(112,.14,v,1.5,.03),0,0),(tone(208,.1,.5*v,.3,.001,.08)*E(.1,.022),0,-3),(bp(N(.03),700,3000,1)*E(.03,.005)*v,0,-4))
        return room(b(1.) if i<3 else mixl((metal(560,.7,.8,.5,.5,.05,10),0,-2),(metal(145,.4,.6,.6,.2),0,-4),(b(.6),.55,0),(b(.4),.92,0)),CELL,-15)
    var(n,3,f,pk=-5)
@reg('crowd_yard',loop=True,voice=True)
def _(n):
    m=L(12);c=crowd(m,'m',20,1,3000);d=crowd(m,'s',4,1,2200);y=c.dry()*.35+c.wet(FORET)*.3+d.dry()*.10+d.wet(VALLEE)*.12;out(n,y.mean(1),-3,-21,True)
@reg('radio_chatter',voice=True)
def _(n):
    F=sorted(glob.glob(W+'/m[0-9]*.wav'))
    def f(i):
        x=loadw(F[(i*13+4)%len(F)]);d=[1.6,2.2,1.3][i-1];a=n_([.3,1.,2.1][i-1]);x=x[a:a+n_(d)];x=fade(x,.03,.05);x=comp(x/np.abs(x).max()*.5,-30,6,.004,.08);x=bp(np.tanh(x*7),480,2900,3);x=x/np.abs(x).max()
        g=(lp((RNG.random(len(x))<1-np.exp(-6/SR)).astype(float),9,1));x*=1-np.clip(g/(g.max()+1e-9),0,.75);h=bp(N(d+.34),700,3200,2)*.05;k=lambda:mixl((click(.01,900,4500,.002),0,0),(bp(N(.07),700,3300,2)*.3,.01,-3));return mixl((k(),0,-3),(h,.02,0),(x,.13,0),(tone(1180,.07,.25),d+.17,-3),(k(),d+.28,-3))
    var(n,3,f,pk=-6)
# ------------------------------------------------------------------ jeu
@reg('coin')
def _(n):var(n,3,lambda i:room(mixl((metal(2450+130*i,.5,.8,.35,.9,.05,8),0,0),(metal(3260+90*i,.4,.7,.35,.9,.05,8),.055+.01*i,-3),(click(.006,3000,12000),0,-8)),ROOM,-17),pk=-8)
@reg('map_open')
def _(n):
    y=mixl(*[(click(.014,1300,9000,.0025)*RNG.uniform(.1,1)**1.5,q,0) for q in np.concatenate([RNG.beta(2,2,90)*.34,.36+RNG.beta(2,3,40)*.2])],(bp(N(.5),900,6000,1)*np.sin(np.pi*np.linspace(0,1,n_(.5)))**2,0,-12),(whoosh(.4,200,1200,1,.4),.02,-12),(vibes('F#4',.8,.6,.5),.42,-10));out(n,room(y,ROOM,-17),-8)
@reg('discover')
def _(n):
    e=[(piano(k,1.8,.55,.45),.24*t,1,-.2+.1*i) for i,(k,t) in enumerate((('F#4',0),('C#5',1.5),('D5',2),('A5',3.2)))]+[(glass(k,2.6,.5),.24*t,-6,p) for k,t,p in(('F#5',2,-.5),('A5',3.2,.5),('C#6',3.2,0))]+[(strings(k,2.6,.5,.6,1.8,6,.45),.35,-3,None) for k in('D3','A3','F#4')]+[(choir('F#4',2.,.4,'o',.7,1.6),.5,-6,None),(drum(48,1.6,.7,.2,1.7,.5),.48,-3,0),(whoosh(.6,300,2600,.7,.4,1,.8),0,-13,0)];st(n,e,VALLEE,-9,-17.5,4.2)
@reg('course_start')
def _(n):out(n,room(mixl(*[(mixl((vibes('F#4',.4,.9,.5),0,0),(drum(92,.3,.8,.6,1.4,.8),0,-1)),.45*i,0) for i in range(3)],(vibes('F#5',1.2,1.,.2),1.35,1),(vibes('C#5',1.2,1.,.2),1.35,0),(drum(60,.8,1,.7,1.8,1),1.35,1),(whoosh(.5,300,3500,1,.7,.7,.15),1.35,-5)),HALL,-13),-2.5)
@reg('course_gate')
def _(n):var(n,2,lambda i:room(mixl((glass(['C#5','F#5'][i-1],.9,.7),0,0),(glass(['F#5','C#6'][i-1],1.,.6),.06,-2),(whoosh(.26,400,2600,1,.5,1,.3),0,-8)),HALL,-14),pk=-5)
@reg('course_win')
def _(n):
    e=[(piano(k,1.1 if i<5 else 2.6,.72,.25),.15*b,0,-.1+.04*i) for i,(k,b) in enumerate((('F#4',0),('C#5',1.5),('D#5',2),('A#4',3),('G#4',4),('F#5',5.)))]+[(brass(k,.18,.8,.02,.1,4,0),0,-5,None) for k in('F#3','C#4')]+[(brass(k,1.4,.85,.03,.7,5,0),.75,-4,None) for k in('F#3','C#4','F#4','A#4')]+[(strings(k,1.8,.7,.1,1.,6,.7),.75,-3,None) for k in('F#3','A#3','C#4','F#4')]+[(drum(55,1.,1,.6,1.9,1),.75,1,0),(drum(80,.4,.8,.6,1.5,1),0,-2,0),(glass('F#6',1.6,.5),.78,-9,.4)];st(n,e,HALL,-9,-16.5,3.4)
@reg('heat_up')
def _(n):
    e=[(brass(k,.9,.95,.02,.5,4,.4),.0,g,None) for k,g in(('F#1',2),('F#2',0),('G2',-3))]+[(drum(52,1.1,1,.7,2.,.9),0,2,0),(drum(74,.5,.9,.6,1.6,1),.21,-1,.2)]+[(strings(k,.9,.9,.03,.6,6,.95,1.4,.7),0,-3,None) for k in('C5','F#5')]+[(metal(620,1.,1.,.3,.9),0,-7,.4)];st(n,e,HALL,-11,-15.5,2.4)
@reg('heat_lost')
def _(n):
    e=[(vibes(k,1.6,.6,.3),.2*i,-1-i,p) for i,(k,p) in enumerate((('D5',.3),('A4',.1),('G#4',-.1),('F#4',-.3)))]+[(strings(k,2.,.5,.4,1.6,5,.25),.3,-3,None) for k in('F#2','C#3','A3')]+[(breath(1.5,False,.9,.8),.15,-5,0),(heart(.7),.9,1,0),(heart(.5),1.9,0,0)];st(n,e,ROTONDE,-9,-18,3.6)
# ------------------------------------------------------------------ ambiances
def ev(B,x,q,g,p=0):B.add(x,q,g,p)
@reg('a_foret_jour',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.16,.35,(160,1100),.10,.4);y*=.6;y+=np.stack([loopnoise(m,2200,8000,-2)*np.roll(g,k)**3*.07 for k in(0,15000)],1);B=Bus(m,True,8);F=Bus(m,True,8)
    for q,k,v,p in((.8,0,.20,-.6),(3.6,1,.15,.7),(6.2,2,.22,.2),(8.9,0,.14,-.2),(11.2,3,.16,.85),(12.2,3,.16,.85),(13.2,3,.15,.85),(14.6,1,.12,-.8),(16.3,2,.18,-.5),(18.6,4,.12,.55),(20.2,0,.2,-.65),(22.1,1,.13,.4),(24.1,2,.14,.1)):(B if v>.15 else F).add(bird(k),q,v*1.1,p)
    F.add(f_crow(1),9.8,.10,-.9)
    for q in RNG.uniform(0,AM,5):B.add(grit(.25,50,1200,6000,.06),q,.25,RNG.uniform(-.8,.8))
    amb(n,y+B.dry()*.7+B.wet(FORET)*.5+F.dry()*.2+F.wet(VALLEE)*.8,-27)
@reg('a_foret_nuit',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.14,.3,(130,800),.04,.6);y*=.6;B=Bus(m,True,9)
    for f,r,p,v,t0,d in((4150,15,-.7,.05,0,12.),(4420,13,.75,.045,5,14.),(3900,16,.2,.022,13,12.),(4300,14,-.3,.03,17,8.)):x=cricket(d,f,r);x*=np.sin(np.pi*np.linspace(0,1,len(x)))**.4;B.add(x,t0,v,p)
    F=Bus(m,True,9);F.add(f_owl(0),4.5,.30,-.75);F.add(f_owl(1),16.8,.22,.8);F.add(f_wolf(0),20.5,.05,.4)
    for q in(2.1,9.3,14.2,23.):B.add(mixl((click(.02,700,5000,.003),0,0),(grit(.35,60,900,5000,.08),.03,-5)),q,.22,RNG.uniform(-.9,.9))
    amb(n,y+B.dry()+B.wet(FORET)*.35+F.dry()*.15+F.wet(VALLEE)*.8,-30)
@reg('a_vent_sommet',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.22,.25,(150,1300),.22,.7)
    for f,a in((520,.14),(740,.12),(985,.07)):
        for c in(0,1):
            k=np.roll(g,int(c*.4*SR));y[:,c]+=a*loopnoise(m,f*.94,f*1.07,0,4)*k**4*2
    y+=np.stack([loopnoise(m,4000,12000,-1)*np.roll(loopctl(m,1.3),k)**3*.06 for k in(0,20000)],1);B=Bus(m,True,8)
    for q in(5.2,5.9,14.4,21.7):B.add(metal(330,1.4,.6,.4,.4),q,.10,.6)
    amb(n,y+B.dry()*.3+B.wet(VALLEE)*.4,-24)
@reg('a_lac',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.12,.4,(140,700),.03,.45);y*=.5;B=Bus(m,True,8)
    for i,q in enumerate(np.arange(0,AM,1.3)):
        p=.7*np.sin(i*1.9);z=mixl((bp(N(1.),250,1900,1)*np.sin(np.pi*np.linspace(0,1,n_(1.))**.6)**2,0,-8),(wbub(.9,16,260,1100,.03),.15,-3));B.add(z,q+RNG.uniform(-.2,.2),RNG.uniform(.25,.5),p)
    F=Bus(m,True,8);F.add(f_crow(1),7.,.10,.8);F.add(np.concatenate([np.sin(TAU*np.cumsum(cur(1.4,[(0,520),(.3,740),(1.1,735),(1.4,560)]))/SR)*np.sin(np.pi*np.linspace(0,1,n_(1.4)))**.8]),17.5,.09,-.7);F.add(splash(.3,500,3000,.05),12.4,.15,-.4)
    amb(n,y+B.dry()+B.wet(FORET)*.3+F.wet(VALLEE)*.8,-28)
@reg('a_hameau',loop=True,voice=True)
def _(n):
    m=L(AM);y,g=wind(m,.14,.4,(140,900),.05,.5);y*=.5;B=Bus(m,True,8);F=Bus(m,True,8)
    for q,p in((1.2,.5),(4.1,.6),(6.6,-.4),(10.3,.55),(13.7,-.5),(19.2,.4),(22.6,-.6)):B.add(bird(5),q,.14,p)
    for q in(3.,12.,20.7):x=voc(cur(.7,[(0,300),(.4,420),(.7,330)]),[(900,.2,1),(1900,.2,.5)],0,.01)*np.sin(np.pi*np.linspace(0,1,n_(.7)))**.6;B.add(x/np.abs(x).max(),q,.035,-.7)
    mm=crowd(m,'m',3,1,1500);F.add(bell(hz('F#4'),5.,1.,.6),8.,.16,.3)
    for q in(2.3,2.8,16.4,16.9,17.6):F.add(wood(420,.12),q,.25,-.6)     # quelqu'un fend du bois
    x=sum(np.roll(np.sin(cyc(m,hz(k))),i*999)*(.5+.5*np.sin(cyc(m,.5)+i))**6 for i,k in enumerate(('F#4','A4','C#5')));y+=.010*lp(x,900)[:,None]
    amb(n,y+B.dry()*.8+B.wet(FORET)*.4+F.dry()*.1+F.wet(VALLEE)*.7+mm.wet(FORET)*.16,-28)
@reg('a_carriere',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.17,.3,(110,700),.06,.8);y*=.7
    for c in(0,1):y[:,c]+=.25*loopnoise(m,185,205,0,4)*np.roll(g,c*15000)**3
    B=Bus(m,True,8)
    for q in(3.4,9.6,15.1,22.3):B.add(stones(1.4,26,800,.35),q,.35,RNG.uniform(-.9,.9))
    for q in(1.8,6.3,6.9,12.6,18.4,19.1,24.2):B.add(metal(RNG.uniform(380,900),1.1,.6,.4,.5),q,.13,RNG.uniform(-.7,.7))
    for q in(8.,20.):x=voc(cur(1.6,[(0,110),(.8,150),(1.6,120)]),[(480,.25,1),(1100,.25,.6)],0,.02)*np.sin(np.pi*np.linspace(0,1,n_(1.6)));B.add(x/np.abs(x).max(),q,.08,.5)
    amb(n,y+B.dry()*.4+B.wet(VALLEE)*.7,-27)
@reg('a_barrage',loop=True)
def _(n):
    m=L(AM);y=bed(m,[(30,160,-2,.9,.4),(160,900,-3,.45,.7),(900,5000,-3,.16,.9)])*(.9+.1*loopctl(m,.8))[:,None];y+=(.35*np.sin(cyc(m,46.25))+.25*np.sin(cyc(m,46.5))+.22*np.sin(cyc(m,92.5))+.08*np.sin(cyc(m,185))+.03*np.sin(cyc(m,555)))[:,None];B=Bus(m,True,8)
    for q in RNG.uniform(0,AM,12):B.add(drip(RNG.uniform(500,1300)),q,.22,RNG.uniform(-.9,.9))
    for q in(6.7,18.9):B.add(metal(92,3.,.8,.15,.2),q,.35,RNG.uniform(-.6,.6))
    amb(n,y+B.dry()*.4+B.wet(SOUT)*.6,-25)
@reg('a_pluie',loop=True)
def _(n):
    m=L(AM);y=bed(m,[(700,3500,-1,.35,1.),(3500,12000,-2,.30,1.),(60,400,-3,.22,.6)])*(.8+.2*loopctl(m,.4))[:,None];B=Bus(m,True,2)
    D=[mixl((click(.012,1500*RNG.uniform(.5,1.6),11000,.0015),0,0),(np.sin(TAU*np.cumsum(RNG.uniform(900,3200)*(1+4*t_(.03)))/SR)*E(.03,.006),.002,-6)) for _ in range(40)]
    for q in RNG.uniform(0,AM,3200):B.add(D[RNG.integers(40)],q,RNG.exponential(.32),RNG.uniform(-1,1))
    for q in RNG.uniform(0,AM,40):B.add(drip(RNG.uniform(500,1200)),q,.35*RNG.random(),RNG.uniform(-.9,.9))
    amb(n,y+B.dry()*.9+B.wet(FORET)*.15,-24)
@reg('a_tunnel',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.12,.35,(90,420),0.,1.)
    for f in(92.5,138.5,185):y+=.22*np.stack([loopnoise(m,f*.985,f*1.015,0,4),loopnoise(m,f*.985,f*1.015,0,4)],1)*g[:,None]**2
    B=Bus(m,True,9)
    for q in RNG.uniform(0,AM,16):B.add(drip(),q,.4*RNG.uniform(.3,1),RNG.uniform(-.9,.9))
    for q in(7.7,19.4):B.add(metal(123,2.6,.7,.2,.2),q,.25,RNG.uniform(-.7,.7))
    B.add(stones(.8,8,900,.2),13.3,.25,.6);amb(n,y*.8+B.dry()*.35+B.wet(SOUT)*.8,-28)
@reg('a_nuit_prison',loop=True)
def _(n):
    m=L(AM);y,g=wind(m,.13,.35,(130,800),.05,.6);y*=.6;y+=(.07*np.sin(cyc(m,100))+.05*np.sin(cyc(m,200))+.02*np.sin(cyc(m,600)))[:,None];B=Bus(m,True,9)
    for k in range(14):B.add(mixl((thud(66,.16,1,1.8,.035),0,0),(bp(N(.05),600,3000,1)*E(.05,.007),0,-6)),3.+k*.62,.22*np.sin(np.pi*(k+1)/15),-.8+k*.11)
    for q in(1.5,13.8,14.05,21.9):B.add(sum(np.pad(metal(RNG.uniform(900,2400),.4,.5,.5,.7),(p:=int(RNG.integers(0,9000)),9000-p)) for _ in range(6)),q,.035,.6)
    for q,f in((11.6,123),(24.,98)):B.add(metal(f,2.6,.8,.2,.3),q,.35,RNG.uniform(-.8,.8))
    x=cricket(13.,4250,14);B.add(x*np.sin(np.pi*np.linspace(0,1,len(x)))**.5,10,.018,.75);B.add(f_owl(1),17.6,.10,-.8);B.add(bp(np.tanh(tone(hz('F#5'),.5,1,.4)),500,2800),8.6,.05,.3)
    amb(n,y+B.dry()*.45+B.wet(VALLEE)*.7,-29)
if __name__=='__main__':
    rx=sys.argv[1] if len(sys.argv)>1 else '.';import time
    for n,(f,k) in REG.items():
        if not re.search(rx,n) or (not os.environ.get('FORCE') and any(os.path.exists(f'{OUT}/{n}{e}.ogg') for e in('','_1'))):continue
        t0=time.time();seed(zlib.crc32(n.encode()))
        try:f(n);print(n,round(time.time()-t0,1),flush=True)
        except Exception as e:
            import traceback;print('ERR',n,repr(e),[q.lineno for q in traceback.extract_tb(e.__traceback__) if 'sfx' in q.filename],flush=True)
    print('ok')
