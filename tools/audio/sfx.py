"""Bruitages, ambiances et ponctuations musicales.  python3 sfx.py [regex]"""
import sys,re,glob
from dsp import *
from music import glass,clar,pizz,seqn,rev,motif,MOT
W=os.environ.get('WALLA','/tmp/claude-0/s/695267905587/scratchpad/audio/walla')
REG={}
def reg(*names,**k):
    def d(f):
        for n in names:REG[n]=(f,k)
        return f
    return d
def mixl(*p,tail=0.):
    """[(x,t,g dB)]"""
    n=max(len(x)+n_(t) for x,t,g in p)+n_(tail);y=np.zeros(n)
    for x,t,g in p:i=n_(t);y[i:i+len(x)]+=x*db(g)
    return y
def room(x,sp,wet=-12,mono=True):
    if x.ndim==2 and mono:x=x.mean(1)
    ir=make_ir(**sp);y=conv(x,ir)*db(wet)
    if mono:
        y=y[:,0].copy();y[:len(x)]+=x
    else:y[:len(x)]+=x if x.ndim==2 else x[:,None]
    return y
def cut(x,th=-46,b=.08):
    m=np.abs(x) if x.ndim==1 else np.abs(x).max(1);i=np.where(m>m.max()*db(th))[0];j=np.where(m>m.max()*db(-44))[0];a=max(0,j[0]-n_(.002));return fade(x[a:i[-1]+1],.001,b)
IMPACT=re.compile('step_(con|met|til|boot)|punch_h|frappe|wall|crate|metal_cl|body|door|lever|lights|camera_b|main_t|ui_deny|valve|rank|eye_blast|elev')
SREF=dict(f=REF['f'],g=[-15,-9,-6,-4.5,-5,-6,-7,-9,-12,-18,-27])
def out(name,x,pk=-1.5,lu=None,loop=False,q=.4):
    if IMPACT.match(name):
        P=n_(.1);x=match_eq(np.pad(x,(P,P))[:,None],.5,9,SREF)[P:-P,0]
    if not loop:x=cut(x)
    x=x-x.mean(0);
    if lu is not None:x=limit(x*db(lu-lufs(x)),pk)
    else:x=x/np.abs(x).max()*db(pk)
    write(name,x,q)
def N(d):return RNG.standard_normal(n_(d))
def E(d,tau):return np.exp(-t_(d)/tau)
def thud(f=70,d=.3,v=1.,b=1.8,tau=.07):
    t=t_(d);return fade(np.sin(TAU*np.cumsum(f*(1+(b-1)*np.exp(-t/.018)))/SR)*np.exp(-t/tau)*v,.0008,.02)
def click(d=.012,lo=1500,hi=9000,tau=.002):return bp(N(d),lo,hi,1)*E(d,tau)
def grit(d,dens,lo,hi,tau):
    x=np.zeros(n_(d));k=RNG.poisson(dens*d*3);p=RNG.exponential(tau,k);p=p[p<d*.95]
    for q in p:i=n_(q);g=click(.006,lo,hi,.0012)*RNG.uniform(.2,1);m=min(len(g),len(x)-i);x[i:i+m]+=g[:m]
    return x
def var(name,k,f,**kw):
    for i in range(1,k+1):out(f'{name}_{i}',f(i),**kw)
# ------------------------------------------------------------------ pas
@reg('step_concrete')
def _(n):
    def f(i):
        a=thud(RNG.uniform(78,96),.12,.7,1.5,.022);h=lp(bp(N(.05),500,3200,1)*E(.05,.007),4200);t=bp(N(.06),350,2400,1)*E(.06,.012)
        return room(mixl((a,0,0),(h,0,-1),(t,.055+RNG.uniform(0,.02),-6),(grit(.16,190,1800,7000,.05),.01,-13)),CELL,-15)
    var(n,4,f,pk=-5)
@reg('step_metal')
def _(n):
    def f(i):
        b=RNG.uniform(.94,1.06);m=metal(178*b,.55,.6,.72,.35,.04,12);g=metal(890*b,.25,.3,.6,.8,.06,10)
        return room(mixl((thud(92,.1,.6,1.4,.02),0,0),(m,0,-4),(g,.004,-14),(bp(N(.04),900,5000,1)*E(.04,.006),0,-8),(m*.4,.07,-9)),CELL,-13)
    var(n,4,f,pk=-5)
@reg('step_tile')
def _(n):
    def f(i):
        c=mixl((click(.02,1700,8000,.0035),0,0),(thud(150,.06,.7,1.4,.012),0,-3),(metal(1450*RNG.uniform(.95,1.05),.07,.4,.7,.6,.08,6),0,-12),(click(.02,1200,6000,.004),.06+RNG.uniform(0,.015),-9));return room(c,dict(CELL,bright=8500,damp=.35),-11)
    var(n,4,f,pk=-6)
@reg('step_soft')
def _(n):
    def f(i):
        d=.16;s=lp(bp(N(d),180,1500,1),1700)*np.sin(np.pi*np.linspace(0,1,n_(d))**.6)**1.5;return mixl((s,0,0),(thud(80,.1,.35,1.2,.025),.02,0),(grit(.14,60,1500,4500,.05),.02,-20))
    var(n,4,f,pk=-9)
@reg('step_boot')
def _(n):
    def f(i):
        b=RNG.uniform(.95,1.05);h=mixl((thud(66*b,.16,1.,1.9,.035),0,0),(bp(N(.05),600,3600,1)*E(.05,.007),0,-3),(thud(105*b,.08,.6,1.3,.018),.085,-4),(bp(N(.05),700,2800,1)*E(.05,.01),.085,-9),(sum(np.pad(metal(RNG.uniform(2600,4200),.1,.4,.5,.8,.08,6),(q:=int(RNG.integers(0,2500)),2500-q)) for _ in range(3)),.03,-27))
        return room(h,HALL,-19)
    var(n,4,f,pk=-3)
# ------------------------------------------------------------------ coups
@reg('punch_swing')
def _(n):var(n,3,lambda i:whoosh(.26+.03*i,260,1500+250*i,1,.7,1.3,.62),pk=-6)
def flesh(v=1.):
    return mixl((thud(88*RNG.uniform(.93,1.07),.18,1.,2.2,.035),0,0),(lp(N(.05),1500)*E(.05,.009),0,-1),(bp(N(.035),1200,5200,1)*E(.035,.004),.001,-4),(bp(N(.1),250,900,1)*E(.1,.025),.004,-7))
@reg('punch_hit')
def _(n):var(n,4,lambda i:room(np.tanh(flesh()*1.8),ROOM,-13))
@reg('punch_heavy')
def _(n):var(n,3,lambda i:room(np.tanh(mixl((flesh(),0,2),(thud(48,.45,1.,2.3,.1),0,1),(lp(N(.18),600)*E(.18,.04),.002,-3),(click(.02,900,4500,.004),0,0),(grit(.3,90,900,5000,.09),.02,-14))*1.7),HALL,-15),pk=-1.2)
@reg('frappe')
def _(n):
    def f(i):
        pre=fade(rev(whoosh(.16,200,1400,1,.6,1,.3)),.01,.004)*.55;t=t_(1.6);sub=np.sin(TAU*np.cumsum(30+78*np.exp(-t/.07))/SR)*np.exp(-t/.34)*np.clip(t/.002,0,1)
        crack=mixl((bp(N(.09),700,9000,1)*E(.09,.006),0,0),(hp(N(.03),4000)*E(.03,.0025),0,0));air=ladder(N(1.1),140+3400*E(1.1,.11),.5)*E(1.1,.2)*np.clip(t_(1.1)/.012,0,1)
        ring=fork('F#4',1.4,1.,1.2);b=mixl((sub,0,2),(crack,0,3),(air,.004,3),(flesh(),0,3),(ring,.01,-15),(grit(.8,120,700,5000,.2),.03,-11))
        return room(np.concatenate([pre,np.tanh(b*1.6)*.95]),ROTONDE,-15)
    var(n,3,f,pk=-1.6)
def rubble(d,dens,f0=300,tau=.3):
    y=np.zeros(n_(d))
    for q in RNG.exponential(tau,int(dens)):
        if q>d*.9:continue
        f=f0*2**RNG.uniform(-1,2.3);L=RNG.uniform(.03,.14);z=mixl((bp(N(L),f*.6,min(f*3,14000),1)*E(L,L*.16),0,0),(thud(f*.45,L,.6,1.3,L*.2),0,-2))*(f0/f)**.35*RNG.uniform(.3,1);i=n_(q);m=min(len(z),len(y)-i);y[i:i+m]+=z[:m]
    return y
@reg('wall_break')
def _(n):
    t=t_(1.4);out(n,room(np.tanh(mixl((np.sin(TAU*np.cumsum(28+60*np.exp(-t/.09))/SR)*np.exp(-t/.3),0,2),(bp(N(.2),300,5000,1)*E(.2,.025),0,2),(lp(N(1.2),420)*E(1.2,.2),0,2),(rubble(2.4,110,280,.42),.01,2),(rubble(2.2,40,900,.7),.1,-4),(bp(N(2.),900,4500,1)*np.clip(t_(2.)/.2,0,1)*E(2.,.5),.05,-19))*1.35),HALL,-12),-1.)
@reg('crate_break')
def _(n):
    def wood(f,d=.16):r=np.array([1,2.57,4.95,7.1,9.3])*f*(1+RNG.normal(0,.05,5));return modal(np.hanning(60)*N(60/SR),r,d*np.array([1,.6,.4,.3,.2]),np.array([1,.8,.6,.4,.3]),n_(d*1.5))
    def f(i):
        w=[wood(RNG.uniform(140,520)) for _ in range(16)];w=[x/np.abs(x).max() for x in w];tt=np.sort(RNG.exponential(.11,16));tt[0]=0
        return room(np.tanh(mixl((flesh(),0,0),(bp(N(.07),500,6500,1)*E(.07,.01),0,0),*[(x,q,-4-10*q-RNG.uniform(0,6)) for x,q in zip(w,tt) if q<.7],(grit(.6,140,900,6000,.15),.01,-6))*1.4),CELL,-13)
    var(n,3,f)
@reg('glass_break')
def _(n):
    def f(i):
        p=[(metal(RNG.uniform(1900,6200),RNG.uniform(.12,.5),.7,.55,.9,.12,7),q,-9-8*q-RNG.uniform(0,9)) for q in RNG.exponential(.16,34) if q<1.1]
        return room(mixl((click(.05,2200,15000,.006),0,3),(bp(N(.25),3000,13000,1)*E(.25,.04),0,-3),(thud(170,.08,.5,1.5,.015),0,-6),*p),CELL,-13)
    var(n,3,f,pk=-2)
@reg('metal_clang')
def _(n):var(n,4,lambda i:room(mixl((metal([330,245,410,290][i-1],1.1,.9,.45,.75,.06),0,0),(metal([1210,980,1530,1100][i-1],.5,.5,.5,.9,.08),0,-7),(click(.01),0,-4),(metal([330,245,410,290][i-1]*1.02,.5,.6,.6,.6,.06),.11+.02*i,-11),(thud(110,.12,.8,1.5,.025),0,-11)),HALL,-13),pk=-2.5)
@reg('body_fall')
def _(n):var(n,3,lambda i:room(mixl((thud(62,.25,1.,1.7,.05),0,0),(lp(N(.12),700)*E(.12,.025),0,0),(thud(80,.2,.8,1.5,.04),.13+.03*i,-4),(lp(N(.1),900)*E(.1,.02),.13+.03*i,-5),(bp(N(.35),500,2600,1)*np.sin(np.pi*np.linspace(0,1,n_(.35)))**2,.03,-20)),CELL,-15),pk=-3)
@reg('choke')
def _(n):
    c=bp(N(.9),400,2400,1)*(np.abs(signal.sosfilt(signal.butter(1,9,fs=SR,output='sos'),N(.9)))*6)*np.sin(np.pi*np.linspace(0,1,n_(.9)))
    b=breath(.75,True,.9,1.15);out(n,room(mixl((c/np.abs(c).max(),0,-9),(b,.05,0),(breath(.6,False,.7,.7),.85,-3),(thud(70,.2,.6,1.4,.04),1.35,-6)),ROOM,-16),-5)
# ------------------------------------------------------------------ portes, mecanismes
@reg('door_open')
def _(n):
    t=t_(.9);sc=bp(N(.9),500,3200,1)*(.5+.5*np.sin(TAU*(17+9*t)*t))*np.sin(np.pi*np.linspace(0,1,len(t)))**.8
    res=modal(sc*.02,np.array([233,412,690,1130,1710.]),np.array([.35,.3,.2,.15,.1]),np.ones(5),n_(1.1));res/=np.abs(res).max();out(n,room(mixl((metal(480,.18,.9,.7,.8),0,-4),(thud(90,.1,.8,1.3,.02),0,-4),(res,.08,-12),(lp(N(.8),500)*np.sin(np.pi*np.linspace(0,1,n_(.8)))**2,.1,-13),(thud(75,.16,1,1.4,.035),.93,-3),(metal(210,.4,.6,.6,.4),.93,-10)),CELL,-12),-3)
@reg('door_close')
def _(n):out(n,room(mixl((lp(N(.35),650)*np.linspace(0,1,n_(.35))**2,0,-12),(thud(72,.25,1,1.6,.05),.34,0),(metal(196,.7,.8,.6,.45),.34,-6),(metal(530,.16,.9,.7,.8),.44,-6),(click(.012),.44,-9)),CELL,-12),-2.5)
@reg('door_metal_slam')
def _(n):out(n,room(np.tanh(mixl((thud(52,.6,1,1.9,.12),0,2),(metal(123.5,2.2,1.,.25,.55,.04),0,1),(metal(311,1.4,.7,.4,.7),.003,-5),(bp(N(.1),400,4000,1)*E(.1,.014),0,0),(metal(560,.2,.8,.7,.8),.16,-8))*1.2),ROTONDE,-10),-1.2)
@reg('door_locked')
def _(n):var(n,2,lambda i:room(mixl(*[(mixl((metal(RNG.uniform(420,520),.14,.9,.75,.8),0,0),(thud(120,.06,.8,1.3,.013),0,-2)),q,g) for q,g in((0,0),(.085,-3),(.19,-1),(.27,-6))]),CELL,-14),pk=-4)
def tone(f,d,v=1.,h=.15,a=.003,r=.02):t=t_(d);return fade((np.sin(TAU*f*t)+h*np.sin(TAU*2*f*t)+h*.5*np.sin(TAU*3*f*t))*v,a,r)
@reg('lock_beep_ok')
def _(n):out(n,room(mixl((tone(hz('F#5'),.075),0,0),(tone(hz('C#6'),.14),.09,0),(metal(620,.12,.8,.7,.8),.27,-3),(thud(130,.06,.8,1.3,.012),.27,-3)),ROOM,-14),-6)
@reg('lock_beep_no')
def _(n):out(n,room(mixl((tone(hz('G4'),.11,1,.5),0,0),(tone(hz('F#4'),.2,1,.5),.14,0)),ROOM,-14),-6)
@reg('lever')
def _(n):out(n,room(mixl((bp(N(.28),600,2600,1)*np.sin(np.pi*np.linspace(0,1,n_(.28)))**2*(.6+.4*np.sin(TAU*55*t_(.28))),0,-12),(metal(380,.25,.9,.65,.7),.27,-1),(thud(85,.14,1,1.5,.03),.27,0),(click(),.27,-4),(metal(900,.1,.5,.7,.8),.36,-12)),CELL,-13),-3)
@reg('valve')
def _(n):
    t=t_(1.5);cr=np.zeros(len(t))
    for q in np.cumsum(RNG.uniform(.05,.12,17)):
        if q<1.4:i=n_(q);z=metal(RNG.uniform(640,760),.09,.7,.7,.6,.03,8);m=min(len(z),len(cr)-i);cr[i:i+m]+=z[:m]*np.sin(np.pi*q/1.45)
    sq=np.sin(TAU*np.cumsum(620+130*np.sin(TAU*1.4*t)+25*np.sin(TAU*31*t))/SR)*np.sin(np.pi*t/1.5)**2;out(n,room(mixl((cr,0,-4),(bp(sq+.3*N(1.5),450,2400,1),0,-15),(thud(70,.2,1,1.5,.05),1.45,-1),(metal(240,.6,.8,.5,.5),1.45,-4)),HALL,-13),-3)
@reg('badge')
def _(n):out(n,room(mixl((bp(N(.09),1500,7000,1)*np.linspace(.2,1,n_(.09)),0,-10),(click(),.09,-3),(tone(hz('C#6'),.05),.12,-4),(tone(hz('F#6'),.12),.18,-4)),ROOM,-15),-7)
@reg('pickup')
def _(n):var(n,2,lambda i:room(mixl((brush('swirl',.1,1.),0,-6),(vibes(['C#5','A4'][i-1],.5,.8,.4),.04,-3),(vibes(['F#5','D5'][i-1],.7,.8,.35),.11,-2),(click(.01,2000,8000),.03,-14)),PLATE,-15),pk=-6)
# ------------------------------------------------------------------ dons
@reg('oubli')
def _(n):
    b=sum(vibes(k,1.5,.7)[:n_(1.5)]*g for k,g in(('F#4',1),('C#5',.7),('G#5',.6),('D5',.35)));r=fade(b[::-1]*np.linspace(0,1,len(b))**1.2,.05,.012)
    br=breath(1.3,True,.9,.9);post=mixl((breath(1.5,False,.5,.7),0,-4),(fork('F#5',2.2,.5,.8),0,-8),(thud(45,.5,.7,1.5,.14),0,-3));y=mixl((r,0,-2),(br,.2,-5),(post,1.5,0));out(n,room(y,ABYSS,-9),-3)
@reg('main_grab')
def _(n):
    d=.5;t=t_(d);s=np.sin(TAU*np.cumsum(60+130*(t/d)**2)/SR)*np.sin(np.pi*t/d)**.7;out(n,room(mixl((s,0,-1),(whoosh(d,180,1100,1,.9,1,.8),0,-5),(bowed(float(hz('F#4')),.35,.8,(1,2.01,2.756),.3,.3,.4),.1,-6),(thud(70,.2,.7,1.3,.05),.44,-3)),HALL,-13),-4)
def L(d):return n_(d)
def cyc(n,f):return max(1,round(f*n/SR))*TAU*np.arange(n)/n
@reg('main_hold',loop=True)
def _(n):
    m=L(4);y=sum(g*np.sin(cyc(m,f)+.6*np.sin(cyc(m,.5*k+.25))) *(1+.4*np.sin(cyc(m,.25*(k+1))+k)) for k,(f,g) in enumerate(((92.5,1),(93.25,.7),(185.25,.4),(277.5,.25),(555,.08))));y+=.35*loopnoise(m,150,900,-3)*(.6+.4*np.sin(cyc(m,6.)));out(n,y,-3,-20,True)
@reg('main_throw')
def _(n):var(n,2,lambda i:room(mixl((whoosh(.34,220,2600,1,.9,.8,.3),0,0),(thud(60,.35,1,2.6,.08),0,0),(bp(N(.12),400,3000,1)*E(.12,.02),0,-7),(fork('F#4',.6,.6,2.),0,-14)),HALL,-14),pk=-2)
@reg('ombre')
def _(n):
    def f(i):
        a=rev(whoosh(.22,150,1900,1,.9,1,.35));t=t_(.5);s=np.sin(TAU*np.cumsum(180*np.exp(-t/.09)+38)/SR)*E(.5,.12);h=glass(['C#6','F#6'][i-1],.9,.6);return room(mixl((a,0,-3),(s,.21,0),(whoosh(.3,300,3800,1,.7,.8,.2),.2,-6),(rev(h)[-n_(.3):],0,-14),(h,.22,-16)),HALL,-11)
    var(n,2,f,pk=-3)
@reg('souffle_in')
def _(n):
    t=t_(1.1);d=np.sin(TAU*np.cumsum(40+150*np.exp(-t/.4))/SR)*np.clip(t/.05,0,1)*np.exp(-t/.8);out(n,room(mixl((breath(.62,True,1.,1.05),0,0),(d,.45,-1),(heart(1.),.62,2),(ladder(N(1.3),4500*E(1.3,.25)+90,.7)*E(1.3,.4),.55,-9)),ABYSS,-12),-3)
@reg('souffle_loop',loop=True)
def _(n):
    m=L(6);b=loopnoise(m,30,220,-4)*.5+loopnoise(m,200,700,-6)*.22*(.6+.4*np.sin(cyc(m,1/3)));y=np.stack([b,np.roll(b,int(m*.37))],1);dr=sum(g*np.sin(cyc(m,f)+p) for f,g,p in((46.17,.7,0),(46.5,.5,1),(92.33,.25,2),(138.67,.1,.4)));y+=dr[:,None]
    B=Bus(m,True,4);h=lp(heart(1.,38,.42),190)
    for q in(0,2,4):B.add(h,q,2.2,0)
    for q,k,p in((.9,'F#5',-.6),(3.1,'C#6',.6),(4.8,'G#5',0)):B.add(fork(k,3.,.10),q,1,p)
    y+=B.fold();out(n,y,-3,-21,True)
@reg('souffle_out')
def _(n):out(n,room(mixl((rev(ladder(N(.5),200+3800*E(.5,.12),.5)*E(.5,.16)),0,-6),(breath(1.1,False,1.,.95),.42,0),(whoosh(.5,250,3000,1,.6,.7,.15),.45,-7),(thud(80,.25,.8,.55,.06),.46,-4)),HALL,-12),-4)
@reg('echo_ping')
def _(n):
    t=t_(2.2);p=fork('F#5',2.2,1.,.7)*1.4+.5*fork('F#4',2.2,1.,.4);s=np.sin(TAU*np.cumsum(hz('F#6')*np.exp(-t/2.6))/SR)*E(2.2,.16)*.22;y=mixl((p,0,0),(s,0,0),(p*.35,.32,0),(p*.16,.64,0),(p*.07,.96,0),(thud(92.5,.4,.6,1.3,.1),0,-3));out(n,room(y,ABYSS,-7),-3)
# ------------------------------------------------------------------ securite
@reg('laser_hum',loop=True)
def _(n):
    m=L(3);y=sum(g*np.sin(cyc(m,f)+3*np.sin(cyc(m,1.)+k)*.1) for k,(f,g) in enumerate(((100,.7),(200,.5),(300,.3),(1470,.10),(1472,.10),(2940,.04))));y*=1+.12*np.sin(cyc(m,8));y+=.12*loopnoise(m,2500,7500)*(.5+.5*np.sin(cyc(m,100)))**3;out(n,y,-4,-24,True)
@reg('laser_alarm')
def _(n):out(n,room(np.concatenate([mixl((tone(hz('C#6'),.09,1,.5),0,0),(tone(hz('G5'),.09,1,.5),.09,0)) for _ in range(3)]),HALL,-13),-3)
@reg('alarm',loop=True)
def _(n):
    m=L(4);t=np.arange(m)/SR;c=1.;u=(t%c)/c;f=np.where(u<.5,370+170*np.sin(np.pi*u),0);f=370+175*np.sin(np.pi*u)**1.5;ph=np.cumsum(f)/SR;ph*=np.round(ph[-1])/ph[-1]
    s=np.tanh(1.8*(np.sin(TAU*ph)+.4*np.sin(TAU*2*ph)+.25*np.sin(TAU*3*ph)));s=periodic(lambda x:peak(bp(x,350,3600,1),1100,4,1.2),s)
    B=Bus(m,True,6);B.add(s,0,1,0);y=B.dry()*.55+B.wet(ROTONDE)*.6;out(n,y.mean(1),-3,-18,True)
@reg('camera_servo')
def _(n):
    t=t_(.85);e=np.clip(t/.08,0,1)*np.clip((.85-t)/.1,0,1);f=330+120*np.clip(t/.12,0,1)-60*np.clip((t-.7)/.15,0,1);ph=TAU*np.cumsum(f)/SR;s=(np.sin(ph)+.5*np.sin(2*ph)+.35*np.sin(5.02*ph)+.2*np.sin(9*ph))*(1+.25*np.sin(TAU*43*t))+.25*bp(N(.85),1800,6000,1);out(n,room(mixl((s*e,0,-6),(click(),0,-7),(click(),.85,-5)),ROOM,-15),-8)
@reg('camera_break')
def _(n):
    t=t_(.5);z=N(.5)*(RNG.random(len(t))<.02*np.exp(-t/.15)*8)*E(.5,.15);out(n,room(mixl((metal(720,.3,.9,.6,.9),0,-2),(click(.04,2000,12000,.006),0,0),*[(metal(RNG.uniform(2500,6000),.2,.5,.6,.9,.1,6),q,-14) for q in RNG.exponential(.12,12)],(bp(z,1500,9000,1),.05,-6),(np.sin(TAU*np.cumsum(900*np.exp(-t/.12)+60)/SR)*E(.5,.13),.04,-10)),CELL,-14),-2.5)
@reg('drone_hum',loop=True)
def _(n):
    m=L(4);y=np.zeros(m)
    for f,g in((118,1),(121.5,.9),(236,.5),(243,.45),(354,.3),(590,.2),(826,.12)):y+=g*np.sin(cyc(m,f)+.8*np.sin(cyc(m,.5)+f))
    y=np.tanh(y*.5)*(1+.18*np.sin(cyc(m,29.5)))+.22*loopnoise(m,900,5000)*(1+.5*np.sin(cyc(m,118)));out(n,y,-4,-22,True)
@reg('drone_zap')
def _(n):
    t=t_(.55);b=np.sign(np.sin(TAU*50*t+2*np.sin(TAU*13*t)))*bp(N(.55),900,8000,1)*E(.55,.16)+.7*np.tanh(3*np.sin(TAU*np.cumsum(140+1800*E(.55,.04))/SR))*E(.55,.07);out(n,room(mixl((b,0,0),(click(),0,0),(thud(70,.2,.8,1.6,.04),0,-3)),CELL,-14),-3)
@reg('taser')
def _(n):
    d=.8;y=np.zeros(n_(d));q=0
    while q<d-.03:i=n_(q);z=click(.012,1600,12000,.0016)*RNG.uniform(.5,1);y[i:i+len(z)]+=z;q+=RNG.uniform(.010,.019)
    t=t_(d);y+=.3*np.sign(np.sin(TAU*62*t))*bp(N(d),2000,8000,1)*.5;out(n,room(y*np.clip((d-t)/.08,0,1),ROOM,-15),-3)
@reg('tracker_hum',loop=True)
def _(n):
    m=L(4);f=hz('F#4');y=np.sin(cyc(m,f))+.7*np.sin(cyc(m,f+.75)+1)+.25*np.sin(cyc(m,f*2+.5))+.10*np.sin(cyc(m,f*6.267))*(.5+.5*np.sin(cyc(m,.5)))+.35*np.sin(cyc(m,f/4));y*=1+.25*np.sin(cyc(m,.25));y+=.05*loopnoise(m,300,2500,-3);out(n,y,-4,-21,True)
@reg('tracker_detect')
def _(n):
    y=mixl((metal(hz('F#5'),.05,.8,.5,.9),0,-6),(fork('F#5',2.4,1.,3.),0,3),(fork('F#4',2.4,1.,2.),.0,1),(fork('G5',1.8,1.,2.),.14,0),(bowed(float(hz('F#3')),1.2,.9,(1,1.414,2.756),.6,.5,.8),.05,-1),(thud(46,.6,1,1.8,.16),0,0));out(n,room(y,ROTONDE,-9),-2)
@reg('tracker_deaf')
def _(n):
    t=t_(1.8);sw=np.sin(TAU*np.cumsum(hz('F#6')*(1+.15*np.sin(TAU*11*t)*t)*np.exp(-t*.9))/SR)*E(1.8,.7);y=mixl(*[(fork(k,1.6,1.,5.),.03*i,-3) for i,k in enumerate(('F#5','G5','F5','C6','B4','G#5'))],(sw,.1,-10),(metal(740,1.6,1.,.2,.9),0,-4),(lp(N(.4),900)*E(.4,.08),0,-3),(thud(55,.4,1,2,.09),0,0));out(n,room(np.tanh(y*1.2),ROTONDE,-9),-2)
# ------------------------------------------------------------------ machines
@reg('steam_jet')
def _(n):
    t=t_(1.3);out(n,room(bp(N(1.3),900,9500,1)*np.clip(t/.03,0,1)*np.exp(-t/.5)*np.clip((1.3-t)/.2,0,1)+.35*lp(N(1.3),500)*E(1.3,.12),HALL,-15),-4)
@reg('steam_loop',loop=True)
def _(n):m=L(4);y=loopnoise(m,1100,8500,-1)*(.85+.15*loopctl(m,6))+.25*loopnoise(m,200,900);out(n,y,-4,-22,True)
@reg('fan_loop',loop=True)
def _(n):
    m=L(4);bl=.5+.5*np.sin(cyc(m,7.5));y=loopnoise(m,60,700,-3)*(.45+.55*bl**2)+.25*loopnoise(m,700,3500,-3)*(.3+.7*bl**3)+.5*np.sin(cyc(m,46.25))+.25*np.sin(cyc(m,92.5)+1)+.12*np.sin(cyc(m,185));out(n,y,-4,-21,True)
@reg('washer_loop',loop=True)
def _(n):
    m=L(5);B=Bus(m,True,3)
    for k in range(5):
        for q,g in((0,1),(.38,.55)):B.add(mixl((thud(58,.3,.9,1.4,.06),0,0),(lp(N(.35),700)*np.sin(np.pi*np.linspace(0,1,n_(.35)))**1.5,0,-6)),k+q+RNG.uniform(0,.02),g*RNG.uniform(.85,1.1))
    y=B.dry().mean(1)*.8+.35*np.sin(cyc(m,50))+.2*np.sin(cyc(m,100)+.4)+.1*np.sin(cyc(m,148))+.28*loopnoise(m,150,1100,-3)*(.6+.4*np.sin(cyc(m,1)))+.10*loopnoise(m,1500,5000)*(.5+.5*np.sin(cyc(m,1)+1))**2;out(n,y,-3,-21,True)
@reg('radio_click')
def _(n):var(n,2,lambda i:mixl((click(.01,900,4500,.002),0,0),(bp(N(.09+.05*i),700,3300,2)*.35,.01,-3),(click(.01,900,4500,.002),.1+.05*i,-3)),pk=-8)
@reg('lights_out')
def _(n):out(n,room(mixl((metal(155,.9,.9,.4,.5),0,-3),(thud(58,.5,1,1.6,.1),0,1),(click(),0,-3),(np.concatenate([(np.sin(TAU*np.cumsum(100*E(1.4,.6)+20)/SR)+.4*np.sin(TAU*np.cumsum(200*E(1.4,.6)+40)/SR))*E(1.4,.35)]),.02,-7),(thud(58,.4,.8,1.6,.08),.24,-6),(metal(148,.8,.6,.4,.4),.24,-11)),ROTONDE,-9),-2)
@reg('lights_on')
def _(n):
    t=t_(1.3);fl=(RNG.random(40)<.55).repeat(n_(1.3)//40+1)[:len(t)]*(t<.55)+(t>=.55);h=(np.sin(TAU*100*t)+.5*np.sin(TAU*200*t)+.3*np.sin(TAU*2400*t)*.3)*lp(fl.astype(float),200)*np.clip((1.3-t)/.4,0,1);out(n,room(mixl((metal(230,.5,.9,.6,.6),0,-3),(thud(75,.2,1,1.5,.04),0,0),(h,.03,-14),*[(click(.01,2500,9000),q,-13) for q in(.12,.2,.33,.41,.55)]),ROTONDE,-12),-4)
@reg('elevator')
def _(n):
    d=4.5;t=t_(d);e=np.clip(t/.7,0,1)*np.clip((d-t)/.8,0,1);f=.55+.45*np.clip(t/1.,0,1)-.4*np.clip((t-3.8)/.7,0,1);ph=TAU*np.cumsum(f)/SR;m=sum(g*np.sin(ph*k+k) for k,g in((55,1),(110,.6),(165,.3),(331,.2),(662,.08)))+.5*bp(N(d),120,1400,1);out(n,room(mixl((m*e,0,-9),(metal(170,.8,.9,.5,.5),0,-3),(thud(55,.4,1,1.6,.08),0,0),(thud(60,.4,1,1.6,.08),4.35,-1),(metal(185,.8,.8,.5,.5),4.35,-4),(vibes('C#5',1.5,.7,.1),4.75,-7),(vibes('F#4',1.8,.7,.1),5.05,-7)),CELL,-12),-3)
@reg('glass_tank')
def _(n):
    y=[(modal(np.hanning(50),np.array([412,418,1130,2210,3650.])*q,np.array([1.4,1.2,.6,.3,.2]),np.array([1,.7,.5,.3,.15]),n_(1.5)),t0,g) for q,t0,g in((1,0,0),(1.02,.02,-9))];y=[(x/np.abs(x).max(),a,b) for x,a,b in y]
    bub=[]
    for q in RNG.uniform(.1,1.5,14):f=RNG.uniform(280,900);t=t_(.07);bub.append((np.sin(TAU*np.cumsum(f*(1+3*t))/SR)*E(.07,.02),q,-17-RNG.uniform(0,6)))
    out(n,room(mixl(*y,(thud(120,.12,.6,1.3,.02),0,-6),*bub),HALL,-11),-4)
@reg('mirror_ring')
def _(n):var(n,2,lambda i:room(mixl(*[(glass(k,2.4,.8),.0+.018*j,-3*j) for j,k in enumerate((('F#5','C#6','G#6'),('A5','E6','F#6'))[i-1])],(click(.008,3000,12000),0,-9),(metal(2350,.9,.5,.2,.9,.05,8),0,-13)),HALL,-10),pk=-4)
# ------------------------------------------------------------------ l'Oeil
@reg('eye_beam',loop=True)
def _(n):
    m=L(4);y=sum(g*np.tanh(1.5*np.sin(cyc(m,f)+1.2*np.sin(cyc(m,k*.25+.25)))) for k,(f,g) in enumerate(((46.25,1),(46.75,.8),(69.25,.5),(92.5,.4))));y=periodic(lambda x:lp(x,900),y);y+=sum(.10*np.sin(cyc(m,hz(q))*1.+k)*(.5+.5*np.sin(cyc(m,.5)+k*2)) for k,q in enumerate(('F#4','G4','C5')));y+=.22*loopnoise(m,400,3500,-3)*(.6+.4*np.sin(cyc(m,2.)));out(n,y,-3,-19,True)
@reg('eye_charge')
def _(n):
    d=1.8;t=t_(d);u=t/d;s=sum(np.sin(TAU*np.cumsum(f*2**(1.6*u**1.7))/SR+k) for k,f in enumerate((92.5,93.6,138.6,196)))*u**1.3;s=ladder(np.tanh(s)*1.,300+5200*u**2,1.4);out(n,room(mixl((s,0,0),(rev(metal(370,1.8,1,0,.9)),0,-5),(bp(N(d),800,7000,1)*u**3,0,-9)),ROTONDE,-15),-3)
@reg('eye_blast')
def _(n):
    t=t_(1.8);z=np.sin(TAU*np.cumsum(28+420*E(1.8,.05))/SR)*E(1.8,.38);y=mixl((z,0,3),(ladder(N(1.6),160+7000*E(1.6,.12),.6)*E(1.6,.28),0,4),(click(.05,600,12000,.008),0,3),(metal(185,1.8,1,.2,.8),.01,-4),*[(fork(k,1.8,1.,4.),.02,-10) for k in('F#4','G4','C5')]);out(n,room(np.tanh(y*1.5),ROTONDE,-9),-1.)
# ------------------------------------------------------------------ corps, coeur
@reg('heartbeat',loop=True)
def _(n):
    m=L(4);B=Bus(m,True,3)
    for k in range(4):h=heart(1.);h=h+.35*np.tanh(3*bp(h,90,260,1));B.add(h,k+.02,RNG.uniform(.95,1.05))
    out(n,B.dry().mean(1),-2,-20,True)
@reg('breath_hold')
def _(n):out(n,room(mixl((breath(.55,True,1.,1.1),0,0),(click(.02,400,1800,.004),.56,-14),(heart(.9),.75,-2)),ROOM,-15),-4)
def loadw(p):
    x,s=sf.read(p);return signal.resample_poly(x,2,1)
@reg('grunt_m','pain_m',voice=True)
def _(n):
    src=[('han_84_0',-1.5),('han_108_0',0),('ah_27_0',-2),('ouh_84_0',-1)] if n=='grunt_m' else [('aie_108_1',1.5),('ah_84_1',1.),('ouh_27_1',1.)]
    for i,(s,p) in enumerate(src,1):
        x=loadw(f'{W}/{s}.wav');m=np.sqrt(np.convolve(x**2,np.ones(882)/882,'same'));pk=np.argmax(m);a=np.where(m[:pk]<m.max()*.12)[0];a=a[-1] if len(a) else 0;b=np.where(m[pk:]<m.max()*.10)[0];b=pk+(b[0] if len(b) else len(x)-pk);d=.30 if n=='grunt_m' else .42;x=x[a:min(b,a+n_(d))]
        u=np.arange(len(x))/len(x);r=2**((p-3.2*u**1.2+1.2*np.exp(-u/.08))/12);pos=np.cumsum(r);pos=pos[pos<len(x)-1];y=np.interp(pos,np.arange(len(x)),x)
        t=np.arange(len(y))/SR;y*=1+.45*np.sin(TAU*68*t+2*np.sin(TAU*9*t))*np.clip(t/.03,0,1);y=np.tanh(peak(y,900,3,1)/np.abs(y).max()*2.4);w=breath(min(.34,len(y)/SR+.08),False,1.,1.1);out(f'{n}_{i}',room(mixl((fade(y,.006,.06),.015,0),(w,0,-7)),ROOM,-15),-4)
@reg('whistle')
def _(n):
    d=1.15;t=t_(d);am=.62+.38*np.sign(np.sin(TAU*34*t))*.8;f=2750+120*lp(np.sin(TAU*34*t),300)+60*np.clip(t/.05,0,1);e=np.clip(t/.03,0,1)*np.clip((d-t)/.05,0,1);s=(np.sin(TAU*np.cumsum(f)/SR)+.25*np.sin(TAU*2*np.cumsum(f)/SR)+.18*bp(N(d),2200,4200,1))*lp(am,400)*e;out(n,room(s,ROTONDE,-10),-4)
# ------------------------------------------------------------------ interface
@reg('ui_tap')
def _(n):var(n,2,lambda i:mixl((thud(190+20*i,.05,1,1.4,.01),0,0),(click(.008,1800,7000,.0013),0,-7)),pk=-9)
@reg('ui_back')
def _(n):out(n,mixl((pizz('C#4',.6,.25),0,0),(pizz('F#3',.6,.3),.06,0)),-8)
@reg('ui_ok')
def _(n):out(n,room(mixl((vibes('F#4',.7,.8,.45),0,0),(vibes('C#5',.9,.8,.4),.075,0)),PLATE,-17),-7)
@reg('ui_deny')
def _(n):out(n,room(mixl((metal(165,.16,.8,.8,.3),0,0),(metal(155,.2,.8,.8,.3),.1,0),(thud(80,.1,.8,1.2,.03),.1,-3)),ROOM,-17),-8)
@reg('ui_open')
def _(n):out(n,room(mixl((brush('swirl',.22,1),0,-7),(whoosh(.25,250,1500,1,.5),0,-10),(vibes('C#4',.8,.6,.4),.12,-3)),PLATE,-17),-8)
@reg('ui_buy')
def _(n):out(n,room(mixl((metal(1900,.3,.8,.5,.8,.05,8),0,-8),(metal(2350,.3,.8,.5,.8,.05,8),.07,-7),(vibes('F#4',.8,.8,.3),.1,0),(vibes('A4',.8,.8,.3),.17,0),(vibes('C#5',1.2,.9,.3),.24,0)),PLATE,-16),-6)
@reg('ui_tick')
def _(n):var(n,2,lambda i:mixl((click(.012,1200,5200,.0022),0,0),(metal(1300+180*i,.04,.5,.8,.6,.08,5),0,-8)),pk=-12)
@reg('rank_down')
def _(n):var(n,4,lambda i:room(mixl((click(.018,900,7000,.003),0,0),(thud(135*RNG.uniform(.94,1.06),.09,1,1.4,.018),0,0),(metal(RNG.uniform(1700,2100),.1,.7,.7,.8,.08,8),0,-10),(click(.012,1500,6000,.002),.045,-12),(metal(2900,.35,.4,.3,.6,.03,4),.05,-24)),ROOM,-13),pk=-3)
@reg('paper')
def _(n):
    def f(i):
        d=.42;y=np.zeros(n_(d));e=np.sin(np.pi*np.linspace(0,1,n_(d))**.7)**1.4
        for q in RNG.uniform(0,d*.95,90):k=n_(q);z=click(.012,1500,10000,.0022)*RNG.uniform(.1,1)**2;m=min(len(z),len(y)-k);y[k:k+m]+=z[:m]
        return (y+bp(N(d),1600,8000,1)*.10*lp(np.abs(N(d)),40))*e
    var(n,3,f,pk=-9)
# ------------------------------------------------------------------ ponctuations musicales
def st(n,ev,sp=HALL,wet=-9,lu=-16,d=5.,pk=-1.2):
    b=np.zeros((n_(d),2))
    for x,t,g,p in ev:
        x=pan(x,p) if x.ndim==1 else x;i=n_(t);m=min(len(x),len(b)-i);b[i:i+m]+=x[:m]*db(g)
    y=conv(b,make_ir(**sp))[:n_(d+1.5)]*db(wet);y[:len(b)]+=b;y=cut(match_eq(y,.3,4),-50,.4);y=y-y.mean(0)
    for _ in range(2):y=limit(y*db(lu-lufs(y)),pk)
    write(n,y,.45)
@reg('s_seen')
def _(n):
    e=[(strings(k,.9,.95,.012,.8,6,.95,1.5,.6),.10,0,None) for k in('F#5','G5','C6')]+[(brass('F#2',1.0,1.,.01,.6,4,.5),.10,2,None),(drum(48,1.2,1.,.8,2.2,1.),.10,2,0),(metal(740,1.2,1.,.3,.9),.10,-6,.5),(bowed('F#5',1.4,.8,(1,1.414,2.756),.4,.2,1.),.1,-3,-.5),(rev(whoosh(.12,400,3000,1,.5,1,.2)),0,-6,0),(heart(1.),1.35,2,0),(heart(.8),2.1,1,0)];st(n,e,ROTONDE,-10,-15,3.2)
@reg('s_alert')
def _(n):
    e=[(drum(44,1.8,1.,.6,2.,.8),0,2,0),(drum(66,.6,.9,.6,1.6,1),.33,-1,-.2),(drum(60,.6,1.,.6,1.6,1),.5,0,.2)]+[(brass(k,1.7,1.,.03,.9,5,.4),.5,g,None) for k,g in(('F#1',2),('C#2',0),('F#2',0),('G2',-2),('C3',-4))]+[(brass('F#1',.28,.9,.02,.1,4,.4),0,0,None),(metal(233,2.,1,.2,.8),.5,-6,-.5)]+[(strings(k,1.6,.9,.05,.9,6,.9,1,.8),.5,-2,None) for k in('F#4','G4','C5')];st(n,e,ROTONDE,-10,-15,4.)
@reg('s_forgot')
def _(n):
    e=[]
    for i,(k,b,d) in enumerate(motif(4)):x=vibes(k,2.,.7,.1);e.append((fade(x[:n_(.5)][::-1],.05,.01),max(0,b*.26-.0),-10,-.5+.25*i));e.append((x,b*.26+.5,-2-3.2*i,-.4+.2*i));e.append((fork(k,2.2,.5),b*.26+.5,-9-2*i,.4-.2*i))
    e+=[(breath(1.6,False,.8,.75),.9,-6,0),(strings('F#2',1.6,.4,.6,1.8,4,.15),.4,-6,None)];st(n,e,ABYSS,-7,-18,4.5)
@reg('s_success')
def _(n):
    e=[(piano(k,1.4 if i<4 else 3.4,.62+.04*i,.35),b*.30,0,-.1+.05*i) for i,(k,b,d) in enumerate([('F#4',0,0),('C#5',1.5,0),('D#5',2,0),('A#4',3.5,0),('G#4',4,0),('F#4',5,0)])]+[(strings(k,1.5,.5,.4,.5,5,.4),0,-5,None) for k in('F#2','C#3','A#3')]+[(strings(k,3.,.6,.5,1.6,5,.5),1.5,-4,None) for k in('F#2','C#3','F#3','A#3')]+[(fork('F#5',3,.5),1.5,-5,.4),(heart(.6),1.5,-1,0),(piano('F#2',3.2,.6,.6),1.5,-2,-.3)];st(n,e,HALL,-8,-17,5.)
@reg('s_fail')
def _(n):
    e=[(metal(98,3.2,1.,.05,.5,.03),0,0,-.2),(drum(40,2.2,1.,.4,1.7,.7),0,2,0),(brass('F#1',2.4,.7,.05,1.4,4,.3),0,0,None)]+[(piano(k,2.6,.6,.5),t,0,p) for k,t,p in(('A3',.7,.1),('G#3',1.15,0),('G3',1.6,-.1),('F#3',2.3,0),('F#2',2.3,-.3),('C3',2.3,.2))]+[(strings(k,2.2,.5,.5,1.8,5,.3),.6,-5,None) for k in('F#2','C3','A3')]+[(metal(610,.6,.8,.5,.7),2.32,-13,.6)];st(n,e,ROTONDE,-9,-17,5.5)
@reg('s_chapter')
def _(n):
    e=[(drum(38,2.6,1.,.3,1.6,.6),1.1,2,0),(rev(metal(185,1.1,1.,0,.7)),0,-6,0),(metal(123.5,3.6,1.,.02,.5,.03),1.1,-2,.2)]+[(piano(k,1.+d*.35,.68,.35),1.1+b*.36,2,.1) for k,b,d in motif(3)]+[(piano(k[:-1]+str(int(k[-1])-1),1.+d*.35,.6,.5),1.1+b*.36,0,-.15) for k,b,d in motif(3)]+[(strings(k,3.4,.55,.8,1.8,5,.3),1.1,-4,None) for k in('F#2','C#3','F#3')]+[(heart(.8),1.1+2.6,1,0),(heart(.6),1.1+3.6,0,0)];st(n,e,ROTONDE,-8,-17,6.5)
@reg('s_shard')
def _(n):e=[(glass(k,2.4,.7),.09*i,-1.5*i,p) for i,(k,p) in enumerate((('F#5',-.5),('C#6',-.1),('D6',.3),('G#6',.6)))]+[(fork('F#5',2.6,.7),0,-3,0),(vibes('F#4',1.6,.6,.2),0,-4,0),(whoosh(.5,600,4000,.6,.5),0,-12,0)];st(n,e,HALL,-8,-18,3.)
@reg('s_unlock')
def _(n):
    e=[(strings(k,2.4,.65,.9,1.4,6,.55),.0,-1,None) for k in('F#2','C#3','F#3','A3','C#4')]+[(strings(k,1.6,.7,.4,1.4,6,.6),1.5,0,None) for k in('F#3','A#3','C#4','F#4')]+[(drum(46,1.8,1.,.4,1.9,.7),1.5,2,0),(rev(metal(370,1.4,1,0,.8)),.12,-7,0),(fork('F#5',3.4,.9),1.5,-1,.3),(fork('A#5',3.,.6),1.62,-4,-.3),(fork('C#6',3.,.6),1.74,-4,.5),(heart(1.),0,1,0),(heart(1.),.75,1,0),(breath(1.4,True,.7),.1,-7,0),(choir('F#3',2.,.6,'a',.3,1.4),1.5,-4,None),(choir('A#3',2.,.5,'a',.3,1.4),1.5,-5,None)];st(n,e,ROTONDE,-8,-16.5,5.5)
# ------------------------------------------------------------------ foules
def crowd(m,kind,cnt,g=1.,lpf=3000,shift_=(.88,1.12),dens=None):
    """nappe de voix : superposition de phrases reelles, periodique"""
    F=sorted(glob.glob(f'{W}/{kind}[0-9]*.wav'));B=Bus(m,True,10)
    for i in range(cnt):
        x=loadw(F[RNG.integers(len(F))]);r=RNG.uniform(*shift_);x=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x);di=RNG.uniform(0,1);x=lp(x,lpf*(1.2-di*.75),1);B.add(x,RNG.uniform(0,m/SR),db(-10*di)*RNG.uniform(.6,1),RNG.uniform(-.95,.95))
    return B
@reg('crowd_cheer','crowd_gasp','riot_shout',voice=True)
def _(n):
    d=3.2 if n!='crowd_gasp' else 1.6;k={'crowd_cheer':46,'crowd_gasp':0,'riot_shout':26}[n];b=np.zeros((n_(d+2),2));F=sorted(glob.glob(f'{W}/s[0-9]*.wav'));A=sorted(glob.glob(f'{W}/ah_*.wav')+glob.glob(f'{W}/ouh_*.wav'))
    def pr(x,t0,g,p):x=pan(x,p);i=n_(t0);m=min(len(x),len(b)-i);b[i:i+m]+=x[:m]*g
    for i in range(k):x=loadw(F[RNG.integers(len(F))]);r=RNG.uniform(.85,1.15);x=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x);pr(x,RNG.beta(1.3,3)*1.9 if n=='crowd_cheer' else RNG.uniform(0,1.2),RNG.uniform(.3,1),RNG.uniform(-.95,.95))
    for i in range(50 if n!='riot_shout' else 14):x=loadw(A[RNG.integers(len(A))]);r=RNG.uniform(.55,.8) if n=='crowd_gasp' else RNG.uniform(.6,1.);x=np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x);x=fade(x,.05,.15);pr(x,RNG.uniform(0,.16) if n=='crowd_gasp' else RNG.uniform(0,1.4),RNG.uniform(.3,1)*(1 if n=='crowd_gasp' else .6),RNG.uniform(-.95,.95))
    t=np.arange(len(b))/SR;z=np.stack([bp(RNG.standard_normal(len(b)),500,3800,1) for _ in(0,1)],1);z*=(np.clip(t/.25,0,1)*np.exp(-np.clip(t-.6,0,9)/.9))[:,None]*{'crowd_cheer':1.6,'crowd_gasp':.4,'riot_shout':.8}[n];b+=z
    if n!='crowd_gasp':
        for i in range(70):q=RNG.beta(1.5,2.2)*d;b_=bp(N(.04),900,3500,1)*E(.04,.008);pr(b_,q,RNG.uniform(.5,1.6),RNG.uniform(-.9,.9)) if n=='crowd_cheer' else pr(metal(RNG.uniform(400,900),.3,.5,.6,.8),q,.25,RNG.uniform(-.9,.9)) if i<14 else None
    y=conv(b,make_ir(**ROTONDE))*.35;y[:len(b)]+=b*.8;y=match_eq(cut(y,-44,.6),.35,4);y=limit(y*db(-16-lufs(y)),-1.2);write(n,fade(y,.02,.5),.4)
# ------------------------------------------------------------------ ambiances (24 s, stereo)
AM=24
def bed(m,layers):
    y=np.zeros((m,2))
    for lo,hi,sl,g,w in layers:
        a,b,c=(loopnoise(m,lo,hi,sl) for _ in range(3));y[:,0]+=g*(a*(1-w)+b*w);y[:,1]+=g*(a*(1-w)+c*w)
    return y
def wr(x,sp,wet):
    B=Bus(len(x),True,1);return x+B.fold(conv(x,make_ir(**sp)))*db(wet)
def amb(n,y,lu=-26,eq=.0,tilt=0):
    if eq:y=match_eq(y,eq,5,tilt=tilt)
    y=periodic(lambda x:hp(x,32),y);y-=y.mean(0);y=limit(y*db(lu-lufs(y)),-3);write(n,y,.32);
def drip(f=None):
    f=f or RNG.uniform(700,1700);t=t_(.12);return np.sin(TAU*np.cumsum(f*(1+.9*t/.12))/SR)*E(.12,.018)*np.clip(t/.001,0,1)+np.pad(click(.01,1500,6000),(0,n_(.12)-n_(.01)))*.3
@reg('a_cells')
def _(n):
    m=L(AM);y=bed(m,[(35,160,-3,.6,.5),(160,900,-5,.35,.8),(900,4000,-5,.08,.9)])*(.8+.2*loopctl(m,.3))[:,None];y+=.12*np.sin(cyc(m,50))[:,None]+.05*np.sin(cyc(m,100))[:,None];B=Bus(m,True,10)
    for q in RNG.uniform(0,AM,9):B.add(drip(),q,.35*RNG.uniform(.4,1),RNG.uniform(-.9,.9))
    for q,f in((4.2,155),(13.5,196),(19.7,123)):B.add(metal(f,2.5,.6,.2,.15),q,.35,RNG.uniform(-.8,.8))
    for q in(8.1,8.75,9.4,10.05):B.add(lp(thud(66,.16,.8,1.7,.03),500),q,.5,-.7+.2*(q-8))
    B.add(lp(breath(2.4,True,.6,.6),1800),16,.5,.6);B.add(lp(breath(2.6,False,.6,.55),1600),18.4,.5,.6);y+=B.dry()*.5+B.wet(ROTONDE)*1.;amb(n,y,-28)
@reg('a_laundry')
def _(n):
    m=L(AM);y=bed(m,[(40,220,-3,.6,.4),(220,1500,-4,.35,.7),(1500,7000,-3,.12,.9)]);B=Bus(m,True,8)
    for k in range(32):
        B.add(mixl((thud(56,.3,.9,1.4,.07),0,0),(lp(N(.4),800)*np.sin(np.pi*np.linspace(0,1,n_(.4)))**1.5,0,-5)),k*.75,.7*RNG.uniform(.8,1.1),-.55);
    for k in range(20):B.add(lp(N(.7),1200)*np.sin(np.pi*np.linspace(0,1,n_(.7)))**2,k*1.2+.3,.25,.6)
    for q in RNG.uniform(0,AM,10):B.add(metal(RNG.uniform(900,1700),.2,.5,.6,.7),q,.10,RNG.uniform(.2,.9))
    y+=(.25*np.sin(cyc(m,50))+.15*np.sin(cyc(m,99.5))+.06*np.sin(cyc(m,298)))[:,None];y+=B.dry()*.8+B.wet(HALL)*.35;amb(n,y,-26)
@reg('a_kitchen')
def _(n):
    m=L(AM);y=bed(m,[(50,260,-3,.45,.4),(260,1800,-4,.3,.7),(1800,8000,-3,.07,.9)]);y+=(.35*np.sin(cyc(m,49.6))+.2*np.sin(cyc(m,99.2)+.5)+.07*np.sin(cyc(m,148.8)))[:,None]*(.7+.3*loopctl(m,.2))[:,None];B=Bus(m,True,8)
    for q in RNG.uniform(0,AM,8):B.add(metal(RNG.uniform(700,2200),RNG.uniform(.3,.9),.5,.4,.7),q,.10,RNG.uniform(-.9,.9))
    for q in np.arange(0,AM,1.5):B.add(drip(1150),q+RNG.uniform(0,.03),.22,.5)
    for q in(5.,14.5):B.add(bp(N(2.2),2500,8000,1)*np.sin(np.pi*np.linspace(0,1,n_(2.2)))**2,q,.10,-.5)
    y+=B.dry()*.6+B.wet(dict(CELL,bright=8000,damp=.4))*.6;amb(n,y,-27)
@reg('a_boiler')
def _(n):
    m=L(AM);y=bed(m,[(28,120,-2,1.,.35),(120,600,-4,.5,.7),(600,3000,-5,.15,.9),(3000,9000,-2,.05,1.)]);y+=(.5*np.sin(cyc(m,37))+.4*np.sin(cyc(m,37.6)))[:,None]*(.6+.4*loopctl(m,.25))[:,None];B=Bus(m,True,8)
    for k in range(12):B.add(mixl((thud(44,.6,1,1.4,.14),0,0),(metal(110,1.2,.6,.4,.2),0,-9)),k*2,.7,-.3);B.add(lp(N(.9),500)*np.sin(np.pi*np.linspace(0,1,n_(.9)))**2,k*2+.8,.35,.3)
    for q in(3.3,9.8,17.1,21.4):B.add(bp(N(1.4),1500,9000,1)*np.clip(t_(1.4)/.04,0,1)*E(1.4,.45),q,.22,RNG.uniform(-.9,.9))
    for q in RNG.uniform(0,AM,6):B.add(metal(RNG.uniform(180,420),1.4,.6,.3,.4),q,.2,RNG.uniform(-.8,.8))
    y+=B.dry()*.7+B.wet(HALL)*.6;amb(n,y,-25)
@reg('a_lab')
def _(n):
    m=L(AM);y=bed(m,[(60,400,-3,.35,.6),(400,2500,-5,.16,.8),(2500,9000,-2,.03,1.)]);y+=sum(g*np.stack([np.sin(cyc(m,f)),np.sin(cyc(m,f+.17)+1)],1) for f,g in((92.5,.22),(185,.14),(277.5,.06),(739.9,.018),(1108,.010)));B=Bus(m,True,10)
    for k in range(8):B.add(tone(hz('F#6'),.07,.5,.05,.01,.03),k*3+.5,.10,.6)
    for q in RNG.uniform(0,AM,26):f=RNG.uniform(260,800);t=t_(.08);B.add(np.sin(TAU*np.cumsum(f*(1+3.5*t))/SR)*E(.08,.022),q,.16,-.5+RNG.uniform(-.2,.2))
    for q in(6.,18.):B.add(lp(breath(3.,True,.5,.7),2500),q,.35,0);B.add(lp(breath(3.4,False,.5,.65),2200),q+3,.35,0)
    y+=B.dry()*.5+B.wet(HALL)*.7;amb(n,y,-28)
@reg('a_archives')
def _(n):
    m=L(AM);y=bed(m,[(45,260,-4,.4,.6),(260,1600,-5,.16,.8),(1600,6000,-4,.03,1.)]);y+=.05*(np.sin(cyc(m,100))+.6*np.sin(cyc(m,200)))[:,None];B=Bus(m,True,8)
    for q in(2.2,7.9,12.4,20.3):B.add(sum(np.pad(click(.012,1500,8000,.002)*RNG.uniform(.2,1),(p:=int(RNG.integers(0,n_(.5))),n_(.5)-p)) for _ in range(40)),q,.09,RNG.uniform(-.8,.8))
    for k in range(24):B.add(click(.012,1100,3800,.002),k+.2*(k%2)*0,.16 if k%2 else .20,.35)
    for q in(5.1,15.8):B.add(bp(np.abs(N(.8))*N(.8),300,1200,1)*np.sin(np.pi*np.linspace(0,1,n_(.8)))**2,q,.10,-.7)
    for q in(10.2,22.):B.add(lp(thud(60,.5,.8,1.4,.1),300),q,.5,.4)
    y+=B.dry()*.7+B.wet(CELL)*.5;amb(n,y,-30)
@reg('a_tower')
def _(n):
    m=L(AM);w=loopctl(m,.35,.25,1.);y=bed(m,[(50,300,-3,.7,.5)])*w[:,None];a=loopnoise(m,250,1100,-4);b=loopnoise(m,250,1100,-4);y+=np.stack([a*w**2,b*np.roll(w,n_(1.1))**2],1)*.55
    ph=np.cumsum(np.fft.irfft(np.fft.rfft(420+260*w)*(np.arange(m//2+1)<200),m))/SR;ph*=round(ph[-1])/ph[-1];y+=(np.sin(TAU*ph)*w**3*.035)[:,None];y+=sum(g*np.stack([np.sin(cyc(m,f)),np.sin(cyc(m,f+.21)+1)],1) for f,g in((46.25,.35),(92.5,.18),(98,.07)));B=Bus(m,True,10)
    for q,f in((3.,'F#4'),(11.,'C#5'),(17.5,'F#4')):B.add(fork(f,6,.4,.5),q,.13,RNG.uniform(-.7,.7))
    for q in(7.4,14.9,21.8):B.add(metal(88,3.4,.7,.1,.1),q,.3,RNG.uniform(-.7,.7))
    y+=B.dry()*.5+B.wet(ABYSS)*.6;amb(n,y,-26)
@reg('a_yard')
def _(n):
    m=L(AM);y=bed(m,[(60,350,-3,.4,.6),(350,2000,-5,.18,.9),(2000,8000,-3,.03,1.)])*(.6+.4*loopctl(m,.3))[:,None];c=crowd(m,'m',16,1,2600);y+=(c.dry()*.25+c.wet(ROTONDE)*.4)*.5;B=Bus(m,True,8)
    for q in(1.,1.75,2.4,6.8,7.5,8.1,14.,14.7,15.3,15.8):B.add(mixl((thud(105,.12,.9,1.5,.03),0,0),(bp(N(.04),500,2000,1)*E(.04,.008),0,-6)),q,.35,.5)
    for q in(11.,20.):B.add(metal(420,.8,.5,.5,.5),q,.12,-.6)
    y+=B.dry()*.4+B.wet(ROTONDE)*.5;amb(n,y,-27)
@reg('a_rotunda')
def _(n):
    m=L(AM);y=bed(m,[(55,300,-3,.35,.6),(300,1800,-5,.12,.9)]);c=crowd(m,'m',42,1,3200);y+=c.dry()*.22+c.wet(ROTONDE)*.42;B=Bus(m,True,8)
    for q in RNG.uniform(0,AM,22):B.add(metal(RNG.uniform(1100,2600),RNG.uniform(.1,.35),.5,.5,.7),q,RNG.uniform(.05,.16),RNG.uniform(-.9,.9))
    for q in RNG.uniform(0,AM,7):B.add(bp(np.abs(N(.35))*N(.35),350,1500,1)*np.sin(np.pi*np.linspace(0,1,n_(.35))),q,.25,RNG.uniform(-.8,.8))
    for q in(9.,21.2):B.add(metal(140,2.4,.8,.2,.4),q,.25,RNG.uniform(-.8,.8))
    y+=B.dry()*.5+B.wet(ROTONDE)*.6;amb(n,y,-26)
@reg('a_crowd')
def _(n):
    m=L(AM);c=crowd(m,'s',110,1,3600);d=crowd(m,'m',40,1,3000,(.8,1.05));s=loopctl(m,.4,.45,1.)[:,None];y=(c.dry()*.4+c.wet(CELL)*.45)*s+(d.dry()*.25+d.wet(CELL)*.3);y+=bed(m,[(300,3200,-4,.45,.8)])*s;B=Bus(m,True,8)
    for k in range(48):B.add(sum(np.pad(thud(RNG.uniform(60,85),.2,.6,1.4,.04),(p:=int(RNG.integers(0,2200)),2200-p)) for _ in range(5)),k*.5,.30 if k%4<3 else .0,0)
    y+=B.dry()*.8+B.wet(HALL)*.3;amb(n,y,-23)
@reg('a_riot')
def _(n):
    m=L(AM);c=crowd(m,'s',75,1,2400);s=loopctl(m,.5,.4,1.)[:,None];y=(c.dry()*.18+c.wet(ROTONDE)*.6)*s+bed(m,[(35,200,-2,.7,.4),(200,2500,-5,.35,.8)]);B=Bus(m,True,10)
    for k in range(64):
        if k%8 in(0,1,2,4,5,6):
            for p in(-.8,.2,.9):B.add(metal(RNG.uniform(480,900),.25,.6,.6,.7),k*.375+RNG.normal(0,.014),.12,p)
    for q in(2.7,8.8,13.1,19.6):B.add(mixl((thud(42,1.,1,1.8,.2),0,0),(rubble(1.4,30,260,.3),.02,-6)),q,.7,RNG.uniform(-.8,.8))
    al=np.concatenate([tone(440,.45,.5,.4,.02,.05),tone(330,.45,.5,.4,.02,.05)])
    for k in range(6):B.add(lp(al,1500),12+k*.9 if k<6 else 0,.06,-.9)
    y+=B.dry()*.4+B.wet(ROTONDE)*.7;amb(n,y,-24)
@reg('a_pa_hum')
def _(n):
    m=L(20);y=sum(g*np.sin(cyc(m,f)+k) for k,(f,g) in enumerate(((100,.6),(150,.25),(200,.4),(300,.25),(400,.12),(1000,.03))))*(1+.08*np.sin(cyc(m,.5)));y=y+.22*loopnoise(m,400,3400,-2)*(.8+.2*loopctl(m,1.))
    cr=np.zeros(m)
    for q in RNG.uniform(0,19.9,24):i=n_(q);z=click(.008,900,3500,.0012);cr[i:i+len(z)]+=z*RNG.uniform(.2,.9)
    y=y+cr*.8;amb(n,np.stack([y,np.roll(y,17)],1),-30)
if __name__=='__main__':
    rx=sys.argv[1] if len(sys.argv)>1 else '.'
    import zlib
    for n,(f,k) in REG.items():
        if not re.search(rx,n):continue
        if (k.get('voice') or n in('a_yard','a_rotunda','a_crowd','a_riot')) and not glob.glob(W+'/s*.wav'):print('attend walla',n);continue
        if not os.environ.get('FORCE') and any(os.path.exists(f'{OUT}/{n}{e}.ogg') for e in('','_1')):continue
        seed(zlib.crc32(n.encode()));
        try:f(n)
        except Exception as e:
            import traceback;print('ERR',n,repr(e),traceback.extract_tb(e.__traceback__)[-1].lineno if 0 else [q.lineno for q in traceback.extract_tb(e.__traceback__) if 'sfx.py' in q.filename],flush=True)
    print('ok')
