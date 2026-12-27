"""Partition et mixage de toutes les musiques. python3 music.py [nom...]"""
import sys
from dsp import *
class Track:
    def __init__(s,name,bpm,beats,loop=True,tail=12.,n=None):
        s.name=name;s.n=n or n_(beats*60/bpm);s.spb=s.n/SR/beats;s.beats=beats;s.loop=loop;s.G={};s.C={};s.tail=tail
    def grp(s,name,g=1.,sends=None,fn=None):
        s.G[name]=(Bus(s.n,s.loop,s.tail),db(g),sends or {},fn);return s
    def at(s,grp,x,beat,g=0.,p=0.,hum=.006):
        s.G[grp][0].add(x,beat*s.spb+(RNG.normal(0,hum) if hum else 0),db(g+(RNG.normal(0,.7) if hum else 0)),p)
    def rr(s,key,fn,k=4):
        """round robin : k prises differentes"""
        if key not in s.C:s.C[key]=[[fn() for _ in range(k)],-1]
        c=s.C[key];c[1]=(c[1]+1+RNG.integers(0,max(1,k-1)))%k;return c[0][c[1]]
    def mix(s):
        L=s.n if s.loop else s.n+n_(s.tail);o=np.zeros((L,2));snd={}
        for k,(b,g,se,fn) in s.G.items():
            x=b.dry()
            if fn:x=periodic(fn,x) if s.loop else fn(x)
            x=x*g;o+=x
            if os.environ.get('STEMS'):print('   ',k,round(lufs(x),1),end='')
            for sp,a in se.items():snd[sp]=snd.get(sp,0)+x*db(a)
        for sp,x in snd.items():
            y=conv(hp(x,70,1),make_ir(**globals()[sp]))
            if s.loop:y=Bus(s.n).fold(y)
            o+=y[:L]
        return o
    def out(s,lu,q=.38,**k):
        x=master(s.mix(),lu,s.loop,**k);write(s.name,x,q);print(s.name,len(x)/SR,round(lufs(x),1),flush=True);return x
def duck(beats,spb,depth=.35,rel=.22):
    """creux rythmiques (sidechain) aux temps donnes"""
    def f(x):
        n=len(x);g=np.ones(n)
        for b in beats:
            for o in(0,n//2):
                i=int(b*spb*SR)+o;k=min(n-i,n_(rel))
                if k>0:g[i:i+k]=np.minimum(g[i:i+k],1-depth*(1-np.linspace(0,1,k))**1.5)
        g=lp(g,40,1);return x*g[:,None]
    return f
def clar(note,dur=1.,vel=.5):
    """clarinette grave feutree : harmoniques impairs + souffle"""
    f=hz(note);n=n_(dur+.12);t=np.arange(n)/SR;v=1+.0022*np.sin(TAU*4.8*t+1)*np.clip((t-.25)/.4,0,1);ph=TAU*np.cumsum(f*v*(1-.012*np.exp(-t/.02)))/SR
    e=env(n,[(0,0),(.03,.7),(.09,1),(dur*.7,.85),(dur,.6),(dur+.12,0)]);y=np.zeros(n)
    for k in range(1,16):
        if f*k>9000:break
        y+=(1 if k%2 else .13+.03*k)/k**1.15*np.sin(k*ph+k)*e**(1+.10*k)*np.exp(-f*k/(1500+2600*vel))
    y+=bp(RNG.standard_normal(n),900,3800,1)*.018*e;return fade(y*e*vel,.004,.02)
def pizz(note,vel=.6,dur=.7):
    f=hz(note);P=SR/f;L=int(P);e=lp(RNG.standard_normal(L),1500+3500*vel);e=(e-e.mean())*np.hanning(L)**.2
    y=ks(e,P,n_(dur),10**(-3/(f*(.9*(200/f)**.4))),.3);y=y/np.abs(y).max();y=y+.5*bp(y,250,520,1)+.25*bp(y,900,1500,1);return fade(y*vel*.7,.001,.06)
def glass(note,dur=3.,vel=.4):
    f=hz(note);t=t_(dur);I=1.1*vel*np.exp(-t/.5);y=np.sin(TAU*f*t+I*np.sin(TAU*f*3.507*t))*np.exp(-t/(dur*.33))+.3*np.sin(TAU*f*2.003*t)*np.exp(-t/(dur*.17));return fade(y*vel*.6,.004,.2)
def rev(x,a=.01):return fade(x[::-1],a,.004)
def seqn(note,dur,fc,res=1.6,vel=.7,sub=.4):
    f=hz(note);n=n_(dur);t=np.arange(n)/SR;p=(f*t+RNG.uniform())%1.;q=(f*1.006*t+RNG.uniform())%1.
    s=.5*(2*p-1)+.5*(2*q-1)+sub*np.sin(TAU*f*t);e=np.exp(-t/(dur*.45));y=ladder(s,f+fc*np.exp(-t/(dur*.3)),res,1.3);return fade(y*e*vel,.002,.02)
MOT=[('F#',0,0,1.5),('C#',1,1.5,.5),('D',1,2,2),('A',0,4,1),('G#',0,5,3)]
def motif(o,t0=0,k=1.):return [(n+str(o+u),t0+b*k,d*k) for n,u,b,d in MOT]

def title():
    seed(1);T=Track('m_title',64,80)
    T.grp('pn',0,{'HALL':-9});T.grp('pn2',-2,{'HALL':-7});T.grp('metal',-5,{'ABYSS':-5});T.grp('str',4.5,{'HALL':-6});T.grp('ch',-2,{'ABYSS':-5});T.grp('low',-3,{});T.grp('hb',-1.5,{'ROOM':-12});T.grp('air',-10,{'HALL':-8});T.grp('fk',-15,{'ABYSS':-3})
    # A : le piano pose la question
    mel=[('F#3',0,1.6,.62),('C#4',1.5,.6,.5),('D4',2,2.3,.68),('A3',4,1.1,.5),('G#3',5,3.2,.55),
         ('F#3',8,1.6,.55),('C#4',9.5,.6,.5),('E4',10,2.3,.72),('D4',12,1.1,.55),('C#4',13,3.2,.58),
         ('B3',16,1.6,.6),('D4',17.5,.6,.55),('F#4',18,2.3,.78),('E4',20,1.1,.6),('C#4',21,3.2,.6),
         ('D4',24,1.6,.62),('C#4',25.5,.6,.5),('A3',26,2.3,.6),('G#3',28,2.2,.55),('F3',30,2.,.45)]
    for n,b,d,v in mel:T.at('pn',piano(n,d*T.spb+.9,v,.5),b,2,-.12,.012)
    LH=[('F#1','C#2'),('F#1','C#2'),('D1','A2'),('D1','F#2'),('B0','F#2'),('A1','C#3'),('D1','A2'),('C#1','G#2')]
    for i,(a,b) in enumerate(LH):
        T.at('pn',piano(a,3.6*T.spb,.5,.7),i*4,1,-.3,.012);T.at('pn',piano(b,2.6*T.spb,.36,.8),i*4+1.02,0,-.2,.015)
    # B : les cordes repondent, le piano ondule
    ch=[('F#1',['F#3','A3','C#4','G#4']),('E1',['E3','A3','C#4','F#4']),('D1',['D3','F#3','C#4','E4']),('B0',['D3','F#3','A3','C#4']),
        ('F#1',['F#3','A3','C#4','G#4']),('A0',['E3','A3','C#4','B3']),('G1',['D3','G3','B3','F#4']),('C#1',['C#3','G#3','B3','F4'])]
    for i,(r,c) in enumerate(ch):
        b0=32+i*4;T.at('pn2',piano(r,3.8*T.spb,.6,.5),b0,2,-.3,.01)
        pat=[0,1,2,3,2,1,2,1]
        for k in range(8):T.at('pn2',piano(c[pat[k]],.95*T.spb,.27+.1*(k==0)+.012*i+.04*(k==3),.8),b0+k*.5,0,.28-.1*k/8,.014)
        T.at('str',strings(r[:-1]+str(int(r[-1])+1),4.2*T.spb,.42+.02*i,.9,1.6,4,.3),b0-.12,-3,None)
    top=motif(3,32)+[('F#3',40,1.5),('C#4',41.5,.5),('E4',42,2),('D4',44,1),('C#4',45,3),('F#4',48,1.5),('G#4',49.5,.5),('A4',50,2.2),('G#4',52,1),('E4',53,3),('D4',56,1.5),('F#4',57.5,.5),('B4',58,2.2),('A4',60,1),('G#4',61,3.2)]
    for i,(n,b,d) in enumerate(top):T.at('str',strings(n,d*T.spb+.1,.5+.012*i,.22 if d<1.2 else .4,.7,6,.55),b-.1,2.2 if i<10 else 1,None,.01)
    for i,(n,b,d) in enumerate(top[10:]):T.at('str',strings(n[:-1]+str(int(n[-1])-1),d*T.spb+.1,.45,.3,.7,4,.4),b-.1,-2,None,.01)
    for b,ns in((48,('F#3','C#4')),(52,('E3','C#4')),(56,('D3','B3')),(60,('C#3','G#3'))):
        for n in ns:T.at('ch',choir(n,4*T.spb,.5,'o' if b>=56 else 'm',1.2,2.),b-.4,0,None)
    # C : souffle retenu, le diapason seul
    for (n,b,d),v in zip(motif(4,64),(.5,.4,.55,.4,.5)):T.at('fk',fork(n,5.5,v,.5),b+(.0),4,.15 if b%2 else -.1,.004);T.at('fk',fork(n[:-1]+str(int(n[-1])+1),3.,v*.35,.8),b+.02,0,.4)
    T.at('pn',piano('F#1',7.5,.55,.8),64,1,-.2);T.at('pn',piano('D1',5.5,.42,.8),72,0,-.2);T.at('pn',piano('F3',2.6,.32,.8),77,-1,.1);T.at('pn',piano('C#2',3.2,.4,.8),76,-1,-.2)
    for n,b,d,v,p in(('F#2',0,14,.5,-.4),('C#3',8,14,.4,.5),('A2',18,12,.4,-.5),('F#2',30,16,.45,.3),('F#3',44,14,.3,.6),('F#2',62,16,.55,-.2),('G#3',67,9,.4,.55),('D3',72,8,.35,-.6)):
        T.at('metal',bowed(n,d*T.spb*.85,v,(1,2.01,2.756,5.404),.35,3.,3.5),b,0,p,.03)
    for b,v in[(i*4,.35+.1*(i%2==0)) for i in range(8)]+[(32+i*2,.45+.018*i) for i in range(16)]+[(64,.6),(66,.5),(68,.4),(72,.26)]:T.at('hb',heart(v),b,2,0,.01)
    for i in range(20):
        r=(LH+[c[0] for c in ch]+['F#1','F#1','D1','C#1']);k=r[i] if isinstance(r[i],str) else r[i][0];f=hz(k);f=f*2 if f<40 else f;t=t_(4.4*T.spb)
        T.at('low',np.sin(TAU*f*t)*env(len(t),[(0,0),(.4,.8),(3.2,.7),(4.4*T.spb,0)])*(.28 if i>=8 and i<16 else .18),i*4-.1,0,0,0)
    T.at('air',breath(3.6,True,.7,.9),75.7,3,.1);T.at('air',breath(2.6,False,.5,.8),62.4,0,-.1)
    for b in(15.5,31.2,47,63.4):T.at('metal',metal(172,5,.35,.1,.15,.02,9),b,-8,RNG.uniform(-.7,.7))
    return T.out(-20,glue=1.8,air=1.)

def day():
    seed(2);T=Track('m_day',96,128);sw=.17
    S=lambda b:b+(sw if abs(b%1-.5)<.01 else 0)
    T.grp('bs',.5,{'ROOM':-15});T.grp('br',5,{'ROOM':-10});T.grp('vb',-8.5,{'ROOM':-10,'PLATE':-15});T.grp('pn',-1,{'ROOM':-9});T.grp('cl',-6.5,{'ROOM':-9,'PLATE':-14});T.grp('pz',3,{'ROOM':-9});T.grp('fx',2,{'CELL':-7})
    A=[['F#1','C#2','E2','D#2'],['F#1','E2','C#2','A1'],['B1','F#2','A2','G#2'],['B1','A2','F#2','D#2'],['F#1','C#2','E2','D#2'],['D2','A1','C2','A1'],['C#2','G#1','B1','F1'],['F#1','C#2','C#2','F1']]
    B=[['B1','D2','F#2','A2'],['E1','B1','D2','G#1'],['A1','C#2','E2','G#2'],['D2','C#2','B1','A1'],['G#1','B1','D2','F#2'],['C#2','B1','G#1','F1'],['F#1','A1','C#2','E2'],['C#2','G#1','F1','C#1']]
    form=[A,A,B,A]
    for s,F in enumerate(form):
        for i,bar in enumerate(F):
            b0=s*32+i*4
            for k,n in enumerate(bar):
                two=(s in(0,)) and i%4!=3
                if two and k in(1,3) and not(k==3 and i%2):continue
                T.at('bs',bass(n,(1.5 if two else .86)*T.spb,.72+.12*(k%2==0),.5),b0+k,0,-.08,.007)
            if i%4==3 or RNG.random()<.25:T.at('bs',bass(bar[3],.3*T.spb,.4,.8),S(b0+3.5),-3,-.08)
            for k in range(4):
                T.at('br',T.rr('sw',lambda:brush('swirl',.72*T.spb*1.2,.45),5),b0+k,-1 if k%2 else -4,.25)
                if k%2:T.at('br',T.rr('tap',lambda:brush('tap',.3,.62),5),b0+k,0,.2)
                T.at('br',T.rr('hat',lambda:hat(.07,.5,6500),4),b0+k if k%2 else S(b0+k+.5),-2,-.35)
            if s:T.at('br',T.rr('kick',lambda:drum(62,.35,.5,.15,1.3,.2),3),b0,-7,0);
            if i%4==3:
                for q in(2.5,3,3.5):T.at('br',T.rr('tap2',lambda:brush('tap',.2,.4),4),S(b0+q),-1,.1)
    CH={0:['A3','C#4','E4'],1:['A3','C#4','E4'],2:['A3','C#4','D#4'],3:['A3','C#4','D#4'],4:['A3','C#4','E4'],5:['F#3','C4','E4'],6:['F3','B3','E4'],7:['A3','C#4','G#4']}
    CB={0:['A3','D4','F#4'],1:['G#3','D4','F#4'],2:['G#3','C#4','E4'],3:['F#3','C#4','E4'],4:['F#3','B3','D4'],5:['F3','B3','E4'],6:['A3','C#4','E4'],7:['F3','B3','D4']}
    for s in range(4):
        for i in range(8):
            c=(CB if s==2 else CH)[i];b0=s*32+i*4
            for h in([1.5,3] if i%2==0 else [.5,2.5]) if s else ([2.5] if i%2 else []):
                for n in c:T.at('pn',piano(n,.16,.42+.05*(h%1>0),.35),S(b0+h),0,-.4,.005)
    # theme : le motif, de biais, D naturel puis D diese
    th=[('F#4',0,.9),('C#5',1.5,.4),('D5',2,1.4),('A4',4.5,.45),('G#4',5,2.),('F#4',8,.9),('C#5',9.5,.4),('D#5',10,1.4),('B4',12.5,.4),('A4',13,1.),('G#4',14.5,.4),
        ('F#4',16,.9),('C#5',17.5,.4),('D5',18,.9),('E5',19.5,.4),('F#5',20,1.),('E5',21.5,.4),('C5',22,1.2),('B4',24,.5),('G#4',24.5,.5),('F4',25.5,.5),('G#4',26.5,.4),('F#4',28,1.6)]
    for s in(0,1,3):
        for j,(n,b,d) in enumerate(th):
            if s==0 and 16<=b<24:continue
            T.at('vb',vibes(n,d*T.spb+.5,.55+.12*(b%4==0),.62),S(s*32+b),0,.3)
            if s==3:T.at('vb',vibes(n[:-1]+str(int(n[-1])-1),d*T.spb+.3,.4,.7),S(s*32+b),-3,.15)
            if s==1 and b>=8 or s==3 and b>=16:T.at('cl',clar(n[:-1]+str(int(n[-1])-1),d*T.spb,.6),S(s*32+b),0,-.25)
    cb=[('D4',0,1.4),('F#4',1.5,.4),('B4',2,1.8),('G#4',4,1.4),('F#4',5.5,.4),('E4',6,1.6),('C#4',8,1.4),('E4',9.5,.4),('A4',10,1.8),('F#4',12,1),('E4',13,.5),('D4',13.5,.4),('C#4',14,1.4),('B3',16,1.4),('D4',17.5,.4),('F#4',18,1.4),('F4',20,1.),('G#4',21,.5),('B4',21.5,1.8),('A4',24,.5),('G#4',24.5,.5),('F#4',25,2.),('C#4',28,.5),('D4',28.5,.5),('C#4',29,2.)]
    for n,b,d in cb:T.at('cl',clar(n,d*T.spb,.72),S(64+b),1.5,-.22)
    for i in range(8):
        for k,h in enumerate((.5,1.5,2.5)):T.at('pz',pizz(CB[i][k%3],.5),S(64+i*4+h),0,.45)
    for s,b in((0,18.5),(0,19.5),(0,21),(1,30.5),(3,30.5)):T.at('fx',metal(610,.7,.5,.4,.8,.03,8),S(s*32+b),-3,.6)   # cuillere sur gamelle
    for b in(31.5,63,95.5,127):T.at('fx',metal(140,1.6,.5,.3,.2),b,-3,-.6)
    return T.out(-20,glue=2.2,air=.5)

NCH=['F#','F#','D','D','B','B','G','C#']
def night_bed(T):
    T.grp('sub',-5,{})
    for b in range(24):
        t=t_(2.72);T.at('sub',np.sin(TAU*hz('F#1')*t)*env(len(t),[(0,0),(.05,1),(2.62,1),(2.72,0)])*.0,0,0,0,0)
def night_calm():
    seed(3);T=Track('m_night_calm',90,96)
    T.grp('pad',2,{'ABYSS':-5});T.grp('pn',1,{'ROTONDE':-4});T.grp('fk',-6,{'ABYSS':-2});T.grp('met',-2,{'ABYSS':-4});T.grp('hb',-1,{});T.grp('air',-9,{'ROTONDE':-6});T.grp('sub',-5)
    V={0:('F#2','C#3','A3'),2:('F#2','D3','A3'),4:('F#2','D3','B3'),6:('G2','D3','B3'),7:('F2','C#3','G#3')}
    for r in range(3):
        for i,c in V.items():
            L=8 if i<6 else 4;b0=r*32+i*4
            for k,n in enumerate(c):T.at('pad',strings(n,L*T.spb*.92,.34+.05*r,1.9 if L==8 else 1.,2.6,5,.16,.5),b0-.4,-2*(k==2),None)
            for k,n in enumerate(c[:2]):T.at('met',bowed(n[:-1]+str(int(n[-1])+1),L*T.spb*.9,.26,(1,2.756,5.404),.5,2.4 if L==8 else 1.2,3),b0,-3,(-.6,.6)[k])
            t=t_(L*T.spb+.4);f=hz('F#1') if i<6 else hz(c[0])/2;T.at('sub',np.sin(TAU*f*t)*env(len(t),[(0,0),(.7,.3),(L*T.spb-.5,.26),(L*T.spb+.4,0)]),b0,0,0,0)
    for n,b,v,p in[('F#4',2,.4,.1),('C#5',3.5,.3,.15),('D5',4,.42,.2),('G#4',14,.3,-.3),('F#4',24.5,.28,.2),
                   ('F#4',34,.4,.1),('C#5',35.5,.3,.15),('D5',36,.42,.2),('A4',38,.32,0),('G#4',39,.36,-.1),('B4',50,.32,.3),('A4',52,.28,.1),('F#4',53,.3,-.2),
                   ('F#5',68,.26,.4),('C#5',69.5,.3,.3),('D5',70,.36,.2),('A4',72,.3,0),('G#4',73,.34,-.1),('G4',88,.32,-.2),('F4',92,.3,-.1)]:
        T.at('pn',piano(n,3.6,v,.75),b,2,p,.02)
    for n,b in(('F#1',0),('F#1',32),('D1',40),('F#1',64),('B0',80),('G1',88),('C#1',92)):T.at('pn',piano(n,5.5,.42,.85),b,0,-.3,.01)
    for n,b,p in(('F#5',10,.6),('C#6',11,-.5),('F#5',27,-.7),('G#5',44,.6),('F#5',58,-.4),('C#6',60,.5),('D6',78,-.6),('F#5',94,.2)):T.at('fk',fork(n,6,.4,.6),b,0,p,.02)
    for i in range(12):T.at('hb',heart(.42),i*8,0,0,.006)
    for i in range(6):T.at('air',breath(4.2,True,.4,.75),i*16+1,0,-.35);T.at('air',breath(4.8,False,.36,.7),i*16+8,0,.35)
    for b,f,p in((6.5,900,.8),(21,1240,-.8),(30.3,730,.5),(47,1100,-.6),(62.5,840,.75),(76,1310,-.7),(86.3,960,.4)):T.at('fk',metal(f,1.2,.25,.2,.3,.02,5),b,-6,p)
    return T.out(-22,glue=1.6)
def night_suspect():
    seed(4);T=Track('m_night_suspect',90,96)
    T.grp('ost',1.5,{'CELL':-9,'ROTONDE':-15});T.grp('bs',0,{'ROOM':-14});T.grp('str',2,{'HALL':-6});T.grp('tk',7,{'CELL':-8});T.grp('hb',-1);T.grp('met',-7,{'ABYSS':-5});T.grp('pn',-4,{'ROTONDE':-6});T.grp('sub',-5);T.grp('dr',1,{'ROTONDE':-9})
    R={0:'F#2',1:'F#2',2:'D2',3:'D2',4:'B1',5:'B1',6:'G2',7:'C#2'};O={0:'F# F# A G# F# F# C# F#',2:'F# F# A F# D F# A F#',4:'F# F# B F# D F# B A',6:'G G B G D G B G',7:'G# G# B G# F G# B G#'}
    for bar in range(24):
        i=bar%8;r=bar//8;b0=bar*4;pt=O.get(i) or O[i-1];pt=pt.split()
        for k,nn in enumerate(pt):
            o=3 if nn!='C#' else 3
            T.at('ost',pizz(nn+str(o),.34+.18*(k%4==0)+.1*(k==3)+.04*r,.45),b0+k*.5,0,(-.35,.35)[k%2],.004)
            if r==2:T.at('ost',pizz(nn+str(o-1),.4,.4),b0+k*.5,-4,(.2,-.2)[k%2],.005)
        for h,v in((0,.75),(1.5,.5),(2.5,.6)) if bar%2==0 else ((0,.7),(2.5,.5),(3.5,.42)):T.at('bs',bass(R[i],.7*T.spb,v,.2),b0+h,0,0,.004)
        T.at('hb',heart(.55),b0,0,0,.003);T.at('hb',heart(.45),b0+2,0,0,.003)
        for k in range(16):
            if (k*5+bar)%7<4 or k%4==0:T.at('tk',T.rr('tick',lambda:hat(.045,.5,5200)+metal(2100,.09,.05,.5,.9)[:n_(.045)],6),b0+k*.25,-6+3*(k%4==0)+RNG.uniform(-3,0),.55*np.sin(k*1.1),.003)
        if bar%4==3:
            for k in range(3):T.at('dr',drum(74,.5,.45+.1*k),b0+2.5+k*.5,-3+k,-.2+k*.2)
    V={0:('C#4','F#4'),2:('D4','F#4'),4:('D4','B3'),6:('D4','G4'),7:('C#4','F4')}
    for r in range(3):
        for i,c in V.items():
            L=8 if i<6 else 4
            for k,n in enumerate(c):T.at('str',strings(n,L*T.spb*.9,.33+.09*r,1.2,1.3,5,.35,.3,.55),r*32+i*4,0,None)
            for n in(R[i],):T.at('str',strings(n,L*T.spb*.95,.4+.05*r,.8,1.2,5,.25,.4),r*32+i*4,1,None)
    for t0,g in((32,0),(64,1)):
        for n,b,d in motif(3,t0,2):T.at('pn',piano(n,2.2,.5,.4),b,g,.15,.008);T.at('pn',piano(n[:-1]+str(int(n[-1])-1),2.2,.45,.5),b,g-1,-.15,.008)
    for b in(15,30,47,62,79,94):x=bowed('G4',2.2,.5,(1,1.414,2.756,4.1),.6,1.8,.5);T.at('met',x,b-1,0,RNG.uniform(-.6,.6))
    return T.out(-20.5,glue=2.)
def night_alert():
    seed(5);T=Track('m_night_alert',90,96);kick=[b*4+k for b in range(24) for k in(0,1.5,2.75)]
    T.grp('sq',4,{'ROOM':-15,'HALL':-20},duck(kick,T.spb,.45,.2));T.grp('dr',-2,{'CELL':-11,'ROTONDE':-13});T.grp('br',-6,{'ROTONDE':-9});T.grp('str',6,{'HALL':-8},duck(kick,T.spb,.25,.2));T.grp('mt',5,{'ROTONDE':-9});T.grp('hh',5,{'ROOM':-12});T.grp('fx',-8,{'ROTONDE':-6})
    R=['F#1','F#1','D1','D1','B0','B0','G1','C#1'];P=[0,0,12,0,0,10,0,3,0,0,12,0,7,0,10,3]
    from_=lambda n,k:69+12*np.log2(hz(n)/440)+k
    for bar in range(24):
        i=bar%8;r=bar//8;b0=bar*4;root=R[i]
        for k in range(16):
            iv=P[k]
            if i in(2,3,6) and iv==3:iv=4
            if i in(2,3,6) and iv==10:iv=11
            if i==7:iv={3:4,10:10}.get(iv,iv)
            up=12 if hz(root)<40 else 0
            T.at('sq',seqn(from_(root,iv+up),.21,(700+500*np.sin(np.pi*2*(bar+k/16)/8-1.2)**2+700*(r==2))*(1.35 if k%4==0 else .9),1.9,.62+.2*(k%4==0)),b0+k*.25,-1,.25*np.sin(k*2.1),.002)
        for h,v in((0,1.),(1.5,.8),(2.75,.75)):T.at('dr',T.rr('kick',lambda:drum(52,.8,.95,.5,2.),4),b0+h,-1+2*np.log2(v),0,.003)
        for h in(1,3):T.at('dr',T.rr('snr',lambda:drum(118,.45,.75,.8,1.4,1.6)+.5*np.pad(bp(noise(.22),900,6500,1)*np.exp(-t_(.22)/.06)*.35,(0,n_(.45)-n_(.22))),4),b0+h,-3,.1,.003);T.at('mt',T.rr('bar',lambda:metal(310,1.,.7,.5,.7),4),b0+h,-5,-.45,.004)
        for k in range(16):T.at('hh',T.rr('hh',lambda:hat(.06,.55,7000),6),b0+k*.25,-4+3*(k%4==2)-3*(k%2),.4,.003)
        if bar%4==3:
            for k in range(6):T.at('dr',drum(96-6*k,.5,.55+.07*k),b0+2.5+k*.25,-3,-.5+.2*k,.004)
        st=['F#3','F#3','A3','F#3','C#4','F#3','D4','C#4'] if i<2 else ['F#3','F#3','A3','F#3','D4','F#3','A3','D4'] if i<4 else ['F#3','F#3','B3','F#3','D4','F#3','B3','D4'] if i<6 else ['G3','G3','B3','G3','D4','G3','B3','D4'] if i==6 else ['G#3','G#3','B3','G#3','C#4','G#3','B3','F4']
        for k,n in enumerate(st):T.at('str',T.rr('s'+n,lambda n=n:strings(n,.17,.8,.02,.12,5,.75,0),3),b0+k*.5,-1+2*(k%4==0),None,.004)
        if i in(0,4) or i==6:T.at('br',brass(root if hz(root)>40 else root[:-1]+'1',1.5,.9),b0,0,None,.004);T.at('dr',drum(38,2.,1.,.5,1.8,.7),b0,0,0,0)
    for (n,b,d) in motif(3,32,1)+motif(3,40,1)[:3]+[('F#4',44,1),('E4',45,3)]+motif(3,64,1)+[('F#3',72,1.5),('C#4',73.5,.5),('E4',74,2),('D4',76,1),('C#4',77,3),('B3',80,1.5),('D4',81.5,.5),('F#4',82,2),('G4',88,1.5),('F#4',89.5,.5),('D4',90,2),('C#4',92,2),('F4',94,2)]:
        T.at('br',brass(n[:-1]+str(int(n[-1])-(0 if b>=64 else 1)),d*T.spb*.92,.62,.05,.25,4,.0),b,-1,None,.006);T.at('br',brass(n[:-1]+str(int(n[-1])-1),d*T.spb*.92,.6,.05,.25,3,.0),b,-3,None,.006)
    for b in(30,62,94):T.at('fx',rev(metal(240,2*T.spb+.02,1.,.0,.8)),b,0,0,0)
    for b in(0,32,64):T.at('fx',hp(noise(2.5),900,1)*np.exp(-t_(2.5)/.6)*.22,b,0,0,0)
    return T.out(-19,glue=2.6)
def deep():
    seed(6);T=Track('m_deep',60,70)
    T.grp('gl',-3,{'ABYSS':-3});T.grp('pad',3,{'ABYSS':-5});T.grp('ch',-4,{'ABYSS':-4});T.grp('pn',-1,{'ROTONDE':-5});T.grp('tk',1,{'CELL':-5});T.grp('fk',-6,{'ABYSS':-2});T.grp('sub',-5);T.grp('hb',-1);T.grp('air',-10,{'ROTONDE':-6})
    H_=[('F#1',('C#3','A3','F4')),('F#1',('D3','A3','F#4')),('E1',('C3','G3','B3')),('D1',('C#3','F#3','A3')),('G1',('B2','D3','F#3')),('C#1',('B2','F3','G#3')),('F#1',('C#3','G#3','A3'))]
    for i,(r,c) in enumerate(H_):
        b0=i*10;t=t_(10.6);f=hz(r)*(2 if hz(r)<40 else 1);T.at('sub',np.sin(TAU*f*t+.5*np.sin(TAU*f*.5*t))*env(len(t),[(0,0),(1.2,.3),(9.,.26),(10.6,0)]),b0,0,0,0)
        for k,n in enumerate(c):
            T.at('pad',strings(n,9.,.33,2.6,3.2,5,.12,.4),b0-.5,-1.5*k,None)
            if i in(1,3,4,5):T.at('ch',choir(n,8.6,.42,'m' if i%2 else 'o',2.6,3.2),b0-.3,-1,None)
            T.at('gl',bowed(n[:-1]+str(int(n[-1])+1),7.5,.24,(1,2.01,3.93),.3,3,3.5),b0+1.5,-2,(-.7,.1,.7)[k],.05)
    arp=['F#5','C#5','G#5','A4','D5'];q=0
    for i in range(14):
        for k in range(5):
            if (i*5+k*3)%4 in(0,3) or k==0:
                n=arp[(i*2+k*3)%5]
                if i in(4,5) :n={'F#5':'G5','C#5':'C5','G#5':'E5','A4':'B4','D5':'E5'}[n]
                if i in(10,11):n={'F#5':'F5','C#5':'C#5','G#5':'G#5','A4':'B4','D5':'C#5'}[n]
                if i in(8,9):n={'F#5':'F#5','C#5':'B4','G#5':'G5','A4':'B4','D5':'D5'}[n]
                T.at('gl',glass(n,3.6,.3+.1*(k==0)),i*5+k+.5*((i+k)%3==0),0,.7*np.sin(q*2.4),.02);q+=1
    # motif a l'envers (retrograde) puis a l'endroit
    for n,b,d,v in[('G#3',10,3,.5),('A3',13,1,.42),('D4',14,2,.55),('C#4',16,.6,.42),('F#3',16.7,3.3,.52),('G#3',42,1.5,.4),('A3',43.5,.6,.4),('B3',44.1,3,.5),('F#3',60,1.5,.5),('C#4',61.5,.5,.42),('D4',62,2,.55),('A3',64,1,.42),('G#3',65,4,.5)]:
        T.at('pn',piano(n,d+1.2,v,.7),b,1,.1,.015);x=rev(piano(n,1.4,.5,.6),.4);T.at('pn',x,b-1.4,-6,-.5,.0)
    for i,(n,p) in enumerate((('F#5',.5),('F#4',-.6),('C#6',.7),('F#5',-.4),('G5',.5),('F5',-.5),('F#5',.0))):T.at('fk',fork(n,8,.45,.7),i*10+7,0,p,.02)
    for b in range(70):
        for k in range(2):
            if RNG.random()<.33:T.at('tk',T.rr('tk',lambda:metal(RNG.uniform(1700,3400),.12,.4,.4,.6,.1,8),9),b+k*.5+RNG.choice([0,.25]),RNG.uniform(-9,-1),RNG.uniform(-.9,.9),.004)
    for b in range(0,70,5):T.at('hb',heart(.42,43),b,0,0)
    for b in range(3,70,10):T.at('air',breath(3.8,True,.4,.65),b,0,-.3);T.at('air',breath(4.2,False,.34,.6),b+4.2,0,.3)
    return T.out(-21,glue=1.6)
def boss1():
    seed(7);T=Track('m_boss1',120,128)
    T.grp('tk',-0.5,{'CELL':-10,'ROTONDE':-14});T.grp('mt',5,{'ROTONDE':-8});T.grp('bs',-2,{'ROOM':-15});T.grp('br',-5,{'CELL':-10,'ROTONDE':-13});T.grp('str',6,{'HALL':-9});T.grp('st',7,{'ROTONDE':-5});T.grp('hh',4,{'ROOM':-10})
    big=lambda:drum(50,1.1,1.,.6,1.7,.8);mid=lambda:drum(84,.7,.85,.6,1.5,.8);hi=lambda:drum(132,.45,.75,.7,1.4,1.);stomp=lambda:sum(np.pad(drum(RNG.uniform(60,82),.3,.6,.5,1.3,1.5),(d:=int(RNG.integers(0,1100)),1100-d)) for _ in range(6))*.28;clap=lambda:sum(np.pad(bp(noise(.12),900,3200,1)*np.exp(-t_(.12)/.02),(d:=int(RNG.integers(0,1300)),1300-d)) for _ in range(9))*.13
    RIF=[('F#1',0,.9),('F#1',1.5,.4),('A1',2,.45),('F#1',2.5,.45),('C2',3,.45),('B1',3.5,.45)];RIF2=[('F#1',0,.9),('F#1',1.5,.4),('E1',2,.45),('F#1',2.5,.45),('A1',3,.9)]
    TR={0:0,1:0,2:0,3:0,4:5,5:5,6:0,7:0}
    m=lambda n,k:69+12*np.log2(hz(n)/440)+k
    for bar in range(32):
        s=bar//8;b0=bar*4;tr=TR[bar%8] if s!=2 else (-4 if bar%8<4 else -5 if bar%8<6 else -4 if False else 1)
        T.at('tk',T.rr('B',big,5),b0,0,0,.004);T.at('tk',T.rr('B',big,5),b0+1.5,-3,-.1,.004)
        if bar%2:T.at('tk',T.rr('B',big,5),b0+2.5,-2,.1,.004)
        for h,v in((1,-2),(3,-1)):T.at('tk',T.rr('M',mid,5),b0+h,v,.25,.004);T.at('st',T.rr('C',clap,5),b0+h,1,None,.004)
        for h in(0,2):T.at('st',T.rr('S',stomp,5),b0+h,0,None,.004)
        if s:
            for h in(.5,1.25,1.75,2.25,2.75,3.25,3.75):
                if RNG.random()<.8:T.at('tk',T.rr('H',hi,6),b0+h,-6+RNG.uniform(-2,1),RNG.choice([-.5,.5]),.005)
        for h in(1,3) if s in(0,2) else(1,2.5,3):T.at('mt',T.rr('A',lambda:metal(255,1.2,.8,.45,.8),5),b0+h,-3,-.5,.004)
        T.at('mt',T.rr('ch',lambda:sum(np.pad(metal(RNG.uniform(1500,2800),.25,.3,.5,.9),(d:=int(RNG.integers(0,5000)),5000-d)) for _ in range(5)),4),b0+3.5,-6,.6,.006)
        for k in range(8):T.at('hh',T.rr('hh',lambda:hat(.07,.6,6000),6),b0+k*.5,-3-3*(k%2==0),.4,.004)
        if bar%8==7:
            for k in range(8):T.at('tk',T.rr('M' if k%3 else 'B',mid,5),b0+2+k*.25,-5+k*.6,-.6+k*.17,.003)
        for n,h,d in(RIF if bar%2==0 else RIF2):
            nn=m(n,tr);T.at('bs',bass(float(nn) if False else nn,d*T.spb,.95,.9),b0+h,0,0,.003);T.at('bs',seqn(nn,d*T.spb+.05,900,1.2,.55,.6),b0+h,-2,0,.003)
            if s in(1,3):T.at('br',brass(nn+12,d*T.spb*.85,.75,.02,.12,4,.2),b0+h,-1,None,.005)
            if s==3:T.at('br',brass(nn,d*T.spb*.85,.8,.02,.12,3,.4),b0+h,-2,None,.005)
    # motif, lourd, en cors ; section 2 : mine de foule qui retient son souffle
    for n,b,d in motif(2,32,2)+motif(2,48,2)+motif(3,96,2)+[('F#3',112,3),('C#4',115,1),('E4',116,4),('D4',120,2),('C#4',122,3),('C4',125,3)]:
        T.at('br',brass(n,d*T.spb*.95,.7,.06,.3,5,.1),b,1,None,.006);T.at('str',strings(n[:-1]+str(int(n[-1])+1),d*T.spb,.7,.08,.3,6,.7,1,.5),b,0,None,.006)
    for b,c in((64,('D3','A3','D4')),(80,('C#3','G#3','C#4')),(88,('G3','B3','D4'))):
        L=16 if b==64 else 8
        for n in c:T.at('str',strings(n,L*T.spb*.96,.66,.3,.4,5,.6,.5,.8),b,-1,None)
    for b in(62,94,126):T.at('mt',rev(metal(200,1.02,1,.0,.8)),b,0,0,0)
    return T.out(-18.5,glue=2.8)
def boss2():
    seed(8);T=Track('m_boss2',240,36*7)   # croche = .25 s ; 7/8 (2+2+3)
    T.grp('fk',-8,{'ROTONDE':-7});T.grp('fk2',-8,{'ABYSS':-4});T.grp('pz',3,{'CELL':-9});T.grp('bs',1,{'ROOM':-14});T.grp('dr',1,{'ROTONDE':-9});T.grp('str',2,{'HALL':-7});T.grp('met',-6,{'ABYSS':-5});T.grp('sub',-4);T.grp('ch',1,{'ABYSS':-5});T.grp('air',-8,{'CELL':-6})
    C=['F#','F#','D','D','B','B','G','C#','F#'];roots={'F#':'F#1','D':'D2','B':'B1','G':'G1','C#':'C#2'}
    bars=['F#']*8+['F#','F#','D','D','B','B','G','C#']+['F#']*4+['F#','F#','D','D','B','B','G','C#']+['F#','F#','D','D','G','G','C#','C#']
    pats={'F#':['F#4','C#5','D5','A4','G#4','A4','C#5'],'D':['F#4','A4','D5','A4','F#4','E4','A4'],'B':['F#4','B4','D5','B4','F#4','D4','F#4'],'G':['G4','B4','D5','F#5','D5','B4','D5'],'C#':['G#4','B4','C#5','F5','C#5','B4','G#4']}
    for i,c in enumerate(bars):
        b0=i*7;dens=[0,0,1,1,2,2,2,2][i] if i<8 else 2 if i<16 else 0 if i<20 else 3
        for k,n in enumerate(pats[c]):
            if dens==0 and k not in(0,2,4):continue
            T.at('fk',fork(n,2.4,.4+.22*(k in(0,2,4)),RNG.uniform(.2,1.)),b0+k,0,-.55,.003)
            if dens>=2:T.at('fk',fork(pats[c][(k*3+i)%7][:-1]+'5',1.8,.34,.7),b0+k+.5,-2,.6,.003)   # canon decale
        if dens>=1:
            for k,n in((0,0),(2,7),(4,12),(5,7)):T.at('pz',pizz(69+12*np.log2(hz(roots[c])/440)+12+n,.55 if k else .7,.6),b0+k,0,.2-.1*k,.003)
        if dens>=2:
            for k,v in((0,.9),(4,.65)) if i%2==0 else((0,.9),(2,.5),(4,.65),(6,.5)):T.at('bs',bass(roots[c],(1.6 if k==0 else .8)*.25*1.4,v,.35),b0+k,0,0,.003)
        for k,v in(((0,0),) if dens==0 else((0,0),(4,-4)) if dens<3 else((0,0),(2,-5),(4,-2),(6,-6))):T.at('dr',T.rr('d',lambda:drum(54,.9,.85,.3,1.5,.5),4),b0+k,v,0,.003)
        if dens==3:
            for k in(1,3,5):T.at('dr',T.rr('r',lambda:metal(880,.18,.5,.4,.7,.05,8),6),b0+k,-9,.5,.004)
            for k in range(14):T.at('dr',T.rr('h',lambda:hat(.05,.5,6500),6),b0+k*.5,-9+3*(k%4==0),-.4,.003)
        t=t_(1.8);f=hz(roots[c]);f=f/2 if f>70 else f;T.at('sub',np.sin(TAU*f*t)*env(len(t),[(0,0),(.03,.3),(1.7,.24),(1.8,0)]),b0,0,0,0)
    for b,L,c in((56,14,('C#4','F#4')),(70,14,('D4','F#4')),(84,14,('B3','F#4')),(98,7,('B3','G4')),(105,7,('C#4','F4')),(140,14,('A3','C#4','F#4')),(154,14,('A3','D4','F#4')),(168,14,('B3','D4','F#4')),(182,7,('B3','D4','G4')),(189,7,('B3','C#4','F4')),(196,14,('C#4','F#4','A4')),(210,14,('D4','F#4','A4')),(224,14,('D4','G4','B4')),(238,14,('C#4','F4','G#4'))):
        for n in c:T.at('str',strings(n,L*.25*.95,.5+.12*(b>=140),.5,.8,5,.4+.2*(b>=140),.6,.35 if b<196 else .6),b,-1,None)
    for n,b,d in[(x,140+(y*3.5),z*3.5) for x,y,z in motif(2)]+[('B2',168,5),('D3',173,2),('F#3',175,7),('G3',182,7),('F3',189,7)]+[(x,196+(y*3.5),z*3.5) for x,y,z in motif(3)]+[('G3',224,5),('B3',229,2),('D4',231,7),('C#4',238,7),('F4',245,7)]:
        T.at('str',strings(n,d*.25*.97,.8,.1,.35,6,.6),b,3,None,.006)
    for b in(0,28,112,126):
        for n,p in(('F#3',-.6),('F#4',.6),('C#5',0)):T.at('met',bowed(n,6.,.4,(1,2.01,2.756),.3,2.2,2.5),b,0,p)
    for b,n in((112,'F#2'),(112,'C#3'),(126,'D3'),(126,'F#2')):T.at('ch',choir(n,3.6,.7,'o',.8,1.6),b,0,None)
    for (n,y,d) in motif(5):T.at('fk2',fork(n,6,.7,.9),112+y*3.5,3,.0,.002)
    T.at('air',breath(1.7,True,.8),133,0,0);T.at('met',rev(metal(185,2.,1,0,.6)),132,0,0,0);T.at('met',rev(metal(185,1.7,1,0,.6)),245,-3,0,0)
    return T.out(-19,glue=2.2)
def boss3():
    seed(9);T=Track('m_boss3',132,128);K=[b*4+k for b in range(32) for k in(0,2.5) if not 64<=b*4<80]
    T.grp('os',7,{'HALL':-9},duck(K,T.spb,.25,.2));T.grp('lo',2,{'ROOM':-14},duck(K,T.spb,.4,.2));T.grp('dr',0.5,{'ROTONDE':-11,'CELL':-14});T.grp('br',0,{'ROTONDE':-9});T.grp('ch',-1,{'ROTONDE':-6});T.grp('pn',-5,{'HALL':-9});T.grp('mt',6,{'ROTONDE':-7});T.grp('hh',-3,{'ROOM':-10});T.grp('gl',-8,{'ABYSS':-4});T.grp('mel',-2,{'HALL':-7})
    H=['F#','F#','D','D','B','B','G','C#'];VO={'F#':('F#3','A3','C#4','F#4'),'D':('F#3','A3','D4','F#4'),'B':('F#3','B3','D4','F#4'),'G':('G3','B3','D4','G4'),'C#':('G#3','B3','C#4','F4'),'A':('E3','A3','C#4','E4'),'E':('E3','G#3','B3','E4')}
    RT={'F#':'F#1','D':'D2','B':'B1','G':'G1','C#':'C#2','A':'A1','E':'E2'}
    seqs=H+H+['F#','F#','F#','F#','G','G','C#','C#']+['F#','D','A','E','B','D','G','C#']
    for i,c in enumerate(seqs):
        b0=i*4;s=i//8;mirror=16<=i<20;v=VO[c]
        if not mirror:
            for k in range(16):
                n=v[[0,1,2,1,3,1,2,1,0,1,2,1,3,2,1,2][k]];T.at('os',T.rr('o'+n,lambda n=n:strings(n,.075,.85,.012,.10,4,.8,0),4),b0+k*.25,-3+3*(k%4==0),None,.003)
            for k in range(8):T.at('lo',T.rr('l'+c,lambda c=c:seqn(RT[c],.24,1100,1.4,.8,.7)+0,3),b0+k*.5,-1+1.5*(k%4==0),0,.002)
            for h in(0,2.5):T.at('dr',T.rr('K',lambda:drum(50,.9,1.,.6,2.,.7),4),b0+h,0,0,.002)
            for h in(1,3):T.at('dr',T.rr('S',lambda:drum(122,.5,.85,.9,1.4,1.8),4),b0+h,-2,.08,.002)
            if s in(1,3):
                for h in(.75,1.75,3.25,3.75):T.at('dr',T.rr('T',lambda:drum(92,.5,.7,.5,1.4,.9),4),b0+h,-5,-.4,.004)
            for k in range(8):T.at('hh',T.rr('hh',lambda:hat(.08,.6,6500),6),b0+k*.5,-4+2*(k%2),.35,.003)
            T.at('mt',T.rr('mt',lambda:metal(225,1.6,.8,.3,.7),4),b0+3,-5,-.5,.004)
        if i%8==7:
            for k in range(8):T.at('dr',drum(120-9*k,.5,.6+.05*k,.5,1.5),b0+2+k*.25,-4+k*.4,-.6+k*.17,.003)
        if i%4==0:T.at('dr',drum(36,2.4,1.,.4,1.7,.8),b0,1,0,0);T.at('hh',hp(noise(2.4),2500,1)*np.exp(-t_(2.4)/.7)*.3,b0,0,0,0)
    for i in range(0,32,2):
        if 16<=i<20:continue
        for j in(0,1):
            c=seqs[i+j]
            if j and seqs[i+1]==seqs[i]:continue
            L=8 if seqs[i+1]==c else 4
            if i>=8:
                for n in VO[c][1:]:T.at('ch',choir(n,L*T.spb*.95,.55+.1*(i>=24),'a' if i>=24 else 'o',.25,.6),(i+j)*4,0 if i>=24 else -2,None)
            T.at('br',brass(RT[c],min(L,4)*T.spb*.9,.75,.05,.4,4,.4),(i+j)*4,-3,None)
    A=motif(3,0)+[('F#3',8,1.5),('C#4',9.5,.5),('E4',10,2),('D4',12,1),('C#4',13,3),('B3',16,1.5),('D4',17.5,.5),('F#4',18,2),('E4',20,1),('D4',21,3),('G4',24,2),('F#4',26,1),('D4',27,1),('C#4',28,2),('F4',30,2)]
    for n,b,d in A:
        T.at('mel',brass(n,d*T.spb*.95,.72,.04,.25,5,0),b,0,None,.005)
        T.at('mel',brass(n,d*T.spb*.95,.8,.04,.25,5,0),b+32,0,None,.005);T.at('mel',strings(n[:-1]+str(int(n[-1])+1),d*T.spb,.85,.06,.3,7,.8),b+32,2,None,.005)
    # le miroir : motif et son inversion simultanes, sans tambours
    for rr in(0,8):
        for (n,b,d) in motif(4,64+rr):T.at('gl',glass(n,3.2,.6),b,1,-.75,.003);T.at('gl',fork(n,4,.6,.8),b,0,-.75,.003)
        for n,b,d in[('F#6',0,0),('B5',1.5,0),('A5',2,0),('D6',4,0),('E6',5,0)]:T.at('gl',glass(n,3.2,.45),64+rr+b+.25,0,.75,.003)
        for n in('F#2','C#3','F#3'):T.at('ch',choir(n,7.6*T.spb,.6,'m',1.,1.),64+rr,0,None)
        for k in range(4):T.at('dr',heart(.9),64+rr+k*2,2,0,0)
    T.at('mt',rev(metal(185,2*T.spb,1.,0,.8)),78,2,0,0)
    for n,b,d in[('F#4',80,3),('G4',83,1),('G4',80,0),('B3',80,2),('D4',82,2),('F#4',84,3),('D4',87,1),('C#4',88,2),('F4',90,2),('G#4',92,3),('B4',95,1)]:
        if d:T.at('mel',strings(n,d*T.spb,.85,.06,.3,7,.7,1,.5),b,2,None);T.at('mel',brass(n[:-1]+str(int(n[-1])-1),d*T.spb*.95,.7,.04,.2,4,0),b,-1,None)
    F=[('F#4',96,1.5),('C#5',97.5,.5),('D5',98,2),('A4',100,1),('F#4',101,3),('E4',104,1.5),('A4',105.5,.5),('C#5',106,2),('B4',108,1),('G#4',109,3),('F#4',112,1.5),('B4',113.5,.5),('D5',114,2),('F#5',116,1),('E5',117,1),('D5',118,2),('G5',120,2),('F#5',122,1),('D5',123,1),('C#5',124,2),('F5',126,2)]
    for n,b,d in F:
        T.at('mel',strings(n,d*T.spb,.95,.05,.3,8,.85),b,2.5,None,.005);T.at('mel',brass(n[:-1]+str(int(n[-1])-1),d*T.spb*.95,.85,.04,.25,6,0),b,1,None,.005);T.at('mel',choir(n,d*T.spb,.5,'a',.1,.3),b,-3,None,.005)
        T.at('pn',piano(n[:-1]+str(int(n[-1])-3),d*T.spb+.3,.9,.1),b,0,-.2,.004);T.at('pn',piano(n[:-1]+str(int(n[-1])-2),d*T.spb+.3,.85,.1),b,0,-.1,.004)
    return T.out(-18,glue=2.8)
def riot():
    seed(10);T=Track('m_riot',140,144);K=[b*4+k for b in range(36) for k in(0,2)]
    T.grp('cups',7,{'ROTONDE':-7});T.grp('dr',0.5,{'CELL':-11,'ROTONDE':-15});T.grp('bs',-2,{'ROOM':-14},duck(K,T.spb,.35,.18));T.grp('gt',-4,{'CELL':-10},duck(K,T.spb,.25,.18));T.grp('br',-1.5,{'ROTONDE':-10});T.grp('str',5,{'HALL':-9});T.grp('hh',-2,{'ROOM':-10});T.grp('ch',3,{'ROTONDE':-7})
    P=['F#','F#','A','E','F#','F#','D','C#'];Q=['D','A','B','F#','D','A','G','C#'];S=['A','E','F#','D','A','E','D','C#']
    seqs=P[:4]+P+Q+P+S;RT={'F#':'F#1','A':'A1','E':'E2','D':'D2','C#':'C#2','B':'B1','G':'G1'};TH={'F#':3,'A':4,'E':4,'D':4,'C#':4,'B':3,'G':4}
    for i,c in enumerate(seqs):
        b0=i*4;s=0 if i<4 else 1+(i-4)//8;R=69+12*np.log2(hz(RT[c])/440)
        # les gobelets contre les barreaux : 3+3+2 / 3+3+2+...
        for k,h in enumerate((0,.75,1.5,2,2.75,3.5)):
            for q in range(3 if s!=2 else 2):T.at('cups',T.rr('c%d'%q,lambda q=q:metal((520,690,860)[q],.28,.6,.6,.8,.06,12),6),b0+h,-3-2*(k%3!=0),(-.75,.1,.75)[q],.014)
        for h in(0,2):T.at('dr',T.rr('K',lambda:drum(55,.6,1.,.6,2.1,.6),4),b0+h,0,0,.002)
        if s:
            T.at('dr',T.rr('K',lambda:drum(55,.6,1.,.6,2.1,.6),4),b0+2.75,-3,0,.002)
            for h in(1,3):T.at('dr',T.rr('S',lambda:drum(135,.4,.85,1.,1.3,2.),5),b0+h,-1,.05,.002)
            for k in range(8):T.at('hh',T.rr('h',lambda:hat(.07,.6,6500),6),b0+k*.5,-3-2*(k%2==0),.4,.003)
            for k in range(8):
                nn=R+(12 if k in(3,6) else 0);T.at('bs',T.rr(f'b{nn:.0f}',lambda nn=nn:bass(nn,.2,.95,.8)+.6*np.pad(seqn(nn,.22,1300,1.3,.8,.5),(0,n_(.55)-n_(.22))),3),b0+k*.5,-1+(k%4==0),0,.003)
            for k in range(8):
                if k in(0,1,3,4,6,7):
                    def pw(R=R):
                        x=sum(np.tanh(2.2*(ks(lp(RNG.standard_normal(int(SR/hz(R+a+12))),4200),SR/hz(R+a+12),n_(.24),.9925,.6))) for a in(0,7,12));x=np.tanh(x*1.1);x=lp(peak(hp(x,110),900,3,1),3800,2);return fade(np.stack([x,np.roll(x,310)],1)*.33,.002,.05)
                    T.at('gt',T.rr(f'g{R:.0f}',pw,4),b0+k*.5,-1+2*(k in(0,3,6)),None,.005)
        if i%8==3:
            for k in range(8):T.at('dr',drum(125-8*k,.45,.6+.05*k,.6,1.5),b0+2+k*.25,-3+k*.4,-.6+k*.17,.003)
        if i%4==0:T.at('hh',hp(noise(2.),2500,1)*np.exp(-t_(2.)/.55)*.32,b0,0,0,0)
        if s in(2,4):
            for a in(12,12+TH[c],19,24):T.at('ch',choir(R+a+(12 if a==12 else 0)*0,4*T.spb*.95,.5,'a',.12,.35,5),b0,-2,None)
    def ln(ns,g=0,o=0):
        for n,b,d in ns:
            T.at('br',brass(n,d*T.spb*.92,.85,.03,.2,5,0),b,g,None,.005);T.at('str',strings(n[:-1]+str(int(n[-1])+1),d*T.spb,.85,.04,.25,7,.8),b,g,None,.005)
    a=motif(3,16)+[('E4',24,1.5),('C#4',25.5,.5),('A3',26,2),('G#3',28,1),('B3',29,3),('F#3',32,1.5),('C#4',33.5,.5),('D4',34,2),('F#4',36,1),('E4',37,3),('D4',40,1),('C#4',41,1),('A3',42,2),('G#3',44,2),('F4',46,2)]
    ln(a);ln([('F#4',48,1.5),('D4',49.5,.5),('A3',50,2),('C#4',52,1.5),('E4',53.5,2.5),('D4',56,1.5),('B3',57.5,.5),('F#3',58,2),('A3',60,1),('C#4',61,3),('F#4',64,1.5),('E4',65.5,.5),('D4',66,2),('E4',68,1),('C#4',69,3),('B3',72,1),('D4',73,1),('G4',74,2),('F4',76,2),('G#4',78,2)],0)
    ln([(n,b+64,d) for n,b,d in a]);ln([('A3',112,1.5),('E4',113.5,.5),('A4',114,2),('G#4',116,1),('E4',117,3),('F#4',120,1.5),('A4',121.5,.5),('C#5',122,2),('A4',124,1),('F#4',125,3),('A3',128,1.5),('E4',129.5,.5),('A4',130,2),('B4',132,1),('G#4',133,3),('F#4',136,1),('A4',137,1),('D5',138,2),('C#5',140,2),('F4',142,2)],1)
    return T.out(-18.5,glue=2.8)
def end():
    seed(11);T=Track('m_end',66,64,False,8.)
    T.grp('pn',0,{'HALL':-8});T.grp('str',1.5,{'HALL':-6});T.grp('ch',-2,{'ABYSS':-5});T.grp('fk',-11,{'ABYSS':-3});T.grp('hb',1);T.grp('met',-6,{'ABYSS':-4});T.grp('air',-9,{'HALL':-8});T.grp('low',-4)
    r=lambda b:b*1.0
    T.at('air',breath(2.2,False,.5,.8),0,0,0)
    ml=[('F#3',2,1.8,.48),('C#4',3.5,.7,.42),('D4',4,2.6,.56),('A3',6,1.2,.42),('G#3',7,3.4,.46),
        ('F#3',10,1.8,.5),('C#4',11.5,.7,.44),('E4',12,2.6,.6),('D4',14,1.2,.46),('C#4',15,3.4,.5),
        ('B3',18,1.8,.54),('D4',19.5,.7,.5),('F#4',20,2.6,.66),('E4',22,1.2,.54),('C#4',23,1.8,.54),('D4',25,.8,.5),
        ('D4',26,1.8,.56),('C#4',27.5,.7,.5),('A3',28,2.2,.55),('B3',30,1.4,.5),('G#3',31.5,2.4,.5)]
    for n,b,d,v in ml:T.at('pn',piano(n,d*T.spb+1.,v,.6),b,2,.0,.018)
    for i,(a,c) in enumerate((('F#1','C#2'),('F#1','C#3'),('D1','A2'),('A1','E2'),('B0','F#2'),('A1','C#3'),('D1','A2'),('C#1','G#2'))):
        T.at('pn',piano(a,3.8*T.spb,.42,.75),2+i*4,0,-.3,.015);T.at('pn',piano(c,2.6*T.spb,.3,.85),3+i*4,0,-.2,.02)
    H=[('F#1',('F#3','A#3','C#4'),'F#'),('D#2',('D#3','F#3','A#3'),''),('B1',('D#3','F#3','B3'),''),('C#2',('F3','G#3','C#4'),''),('D2',('D3','F#3','A3'),''),('E2',('E3','G#3','B3'),''),('F#1',('F#3','A#3','C#4'),'')]
    # lumiere : fa diese majeur, le motif monte enfin et trouve la tonique
    for i,(b_,c,_) in enumerate(H):
        b0=34+i*4;L=4 if i<6 else 7;v=.42+.035*i if i<5 else .5-.05*(i-5)
        T.at('str',strings(b_,L*T.spb,v,.7,2.2,5,.3),b0-.15,0,None)
        for n in c:T.at('str',strings(n,L*T.spb,v,.8,2.4,5,.4),b0-.15,-1.5,None)
        if 2<=i:
            for n in c[1:]:T.at('ch',choir(n,L*T.spb,.5,'o',1.,2.5),b0-.3,0,None)
        for k in range(8 if i<6 else 1):T.at('pn',piano(c[[0,1,2,1,2,1,0,1][k]],.9*T.spb,.27+.05*(k==0),.85),b0+k*.5,-1,.25,.016)
        T.at('pn',piano(b_,3.8*T.spb,.5,.6),b0,0,-.3,.012)
    fin=[('F#4',34,1.5),('C#5',35.5,.5),('D#5',36,2),('A#4',38,1),('G#4',39,2.6),('F#4',42,1.5),('C#5',43.5,.5),('F#5',44,2),('F5',46,1),('C#5',47,2.6),('D5',50,1.5),('F#5',51.5,.5),('A5',52,1.8),('G#5',54,1.2),('E5',55.2,1.2),('G#4',56.5,1.6),('F#4',58.2,6.)]
    for n,b,d in fin:
        T.at('str',strings(n,d*T.spb,.62 if b<56 else .45,.3 if d>1 else .15,.9 if b<58 else 3.,7,.55),b-.1,2.5,None,.01)
        T.at('pn',piano(n,d*T.spb+.8,.5 if b<56 else .4,.55),b,0,.1,.012)
    T.at('fk',fork('F#5',7,.6,.4),59.5,3,.2);T.at('fk',fork('C#6',6,.35,.5),60.5,2,-.3);T.at('fk',fork('A#5',6,.35,.5),61.2,2,.3);T.at('pn',piano('F#1',7,.45,.8),58.2,1,-.2)
    for b in(0,2,6,10,14,18,22,26,30):T.at('hb',heart(.42),b,0,0)
    for b in(58.2,60.4,62.9):T.at('hb',heart(.4-.06*(b-58)/2.3),b,0,0)
    T.at('met',bowed('F#3',9,.4,(1,2.01,2.756),.3,4,4),0,0,-.3);T.at('met',bowed('C#4',8,.35,(1,2.01,2.756),.3,3.5,4),14,0,.4)
    x=T.mix();e=n_(63.);x=x[:e];x[-n_(4.5):]*=(np.cos(np.linspace(0,np.pi/2,n_(4.5)))**1.5)[:,None]
    x=master(x,-20,False,glue=1.6,air=.8);x=fade(x,.02,.3);write('m_end',x,.38);print('m_end',len(x)/SR,round(lufs(x),1))
ALL=dict(m_title=title,m_day=day,m_night_calm=night_calm,m_night_suspect=night_suspect,m_night_alert=night_alert,m_deep=deep,m_boss1=boss1,m_boss2=boss2,m_boss3=boss3,m_riot=riot,m_end=end)
if __name__=='__main__':
    for k in sys.argv[1:] or ALL:ALL[k]()
