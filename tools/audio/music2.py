"""Musiques du monde ouvert (meme motif fa# do# re la sol#, memes instruments).  python3 music2.py [nom...]"""
import sys
from music import *
def harp(note,vel=.5,dur=3.2):
    f=hz(note);P=SR/f;L_=max(8,int(P));e=lp(RNG.standard_normal(L_),900+3200*vel);e=(e-e.mean())*np.hanning(L_)**.5;pk=max(1,int(P*.35));e=np.concatenate([e,np.zeros(pk)])-.8*np.concatenate([np.zeros(pk),e])
    y=ks(e,P,n_(dur),10**(-3/(f*(3.4*(220/f)**.5))),.45);y=y/np.abs(y).max();y=y+.35*bp(y,180,420,1);return fade(y*vel*.7,.0015,.3)
def flute(note,dur=1.5,vel=.5):
    f=hz(note);n=n_(dur+.18);t=np.arange(n)/SR;v=1+.0045*np.sin(TAU*5.1*t+RNG.uniform(0,6))*np.clip((t-.3)/.6,0,1)-.01*np.exp(-t/.03);ph=TAU*np.cumsum(f*v)/SR;e=env(n,[(0,0),(.05,.6),(.18,1),(dur*.7,.92),(dur,.6),(dur+.18,0)])*(1+.05*np.sin(TAU*5.1*t)*np.clip((t-.3)/.6,0,1))
    y=np.sin(ph)+.32*vel*np.sin(2*ph+.4)*e+.13*np.sin(3*ph+1)*e+.04*np.sin(4*ph)*e;b=bp(RNG.standard_normal(n),f*.8,min(f*5,9000),1);y+=b*(.05+.25*np.exp(-t/.05));return fade(y*e*vel*.6,.005,.03)
def accord(note,dur=.6,vel=.5):
    """accordeon musette : trois anches libres desaccordees, soufflet"""
    f=hz(note);n=n_(dur+.09);t=np.arange(n)/SR;y=np.zeros((n,2));e=env(n,[(0,0),(.025,.75),(.09,1),(dur*.8,.93),(dur,.75),(dur+.09,0)])*(1+.05*np.sin(TAU*.9*t+RNG.uniform(0,6)))
    for c,g,p in((0,1,0),(11,.75,.45),(-10,.6,-.45)):
        ph=TAU*(f*2**(c/1200)*t+RNG.random());s=sum(np.sin(k*ph+.3*k)*a for k,a in enumerate((1,.62,.55,.40,.34,.22,.18,.13,.10,.07,.05),1) if f*k<9000);y+=pan(s,p,False)*g
    y=peak(peak(y,1100,3,1.),2600,2.5,1.2);y=lp(y,5200+1500*vel,1);y+=bp(RNG.standard_normal((n,2)),1500,5000,1)*.02;return y*e[:,None]*vel*.22
def cello(note,dur,vel=.6,att=.12,rel=.5):return strings(note,dur,vel,att,rel,3,.55,1.3)
def low(T,g,note,beat,beats,a=.3):
    f=hz(note);f=f*2 if f<40 else f;t=t_(beats*T.spb+.5);T.at(g,np.sin(TAU*f*t)*env(len(t),[(0,0),(.5,a),(beats*T.spb-.3,a*.85),(beats*T.spb+.5,0)]),beat,0,0,0)
MAJ=[('A',0,0,1.5),('E',1,1.5,.5),('F#',1,2,2),('C#',1,4,1),('B',0,5,3)]
def mj(o,t0,k=1.):return [(n+str(o+u),t0+b*k,d*k) for n,u,b,d in MAJ]

def vallee_jour():
    seed(21);T=Track('m_vallee_jour',72,144)
    T.grp('hp',2.5,{'HALL':-8});T.grp('fl',-4,{'ROTONDE':-8});T.grp('str',5,{'HALL':-6});T.grp('mel',4,{'HALL':-6});T.grp('hn',-5,{'ROTONDE':-7});T.grp('ch',-2,{'ABYSS':-6});T.grp('pn',4,{'HALL':-7});T.grp('low',-7);T.grp('dr',0,{'ROTONDE':-7});T.grp('fk',-11,{'ABYSS':-3});T.grp('air',-13,{'HALL':-8})
    V={'F#':('F#2',['F#3','C#4','F#4','G#4','A4']),'D':('D2',['D3','A3','D4','F#4','A4']),'D+':('D2',['D3','A3','C#4','F#4','G#4']),'Bm':('B1',['B2','F#3','B3','D4','F#4']),'E':('E2',['E3','B3','E4','G#4','B4']),'A':('A1',['A2','E3','C#4','E4','A4']),'C#m':('C#2',['C#3','G#3','C#4','E4','G#4']),'E/':('G#1',['E3','B3','E4','G#4','B4']),'A/':('C#2',['E3','A3','C#4','E4','A4']),'G':('G1',['D3','G3','B3','D4','F#4']),'C#s':('C#2',['C#3','G#3','C#4','F#4','G#4']),'C#':('C#2',['C#3','G#3','B3','C#4','F4'])}
    H=['F#','F#','D+','D+']+['F#','F#','D','D+','Bm','E','A','C#m']*2+['A','E/','F#','D','A/','D','Bm','E']+['F#','F#','D+','D+','G','G','C#s','C#']
    for i,h in enumerate(H):
        r,c=V[h];b0=i*4;s=0 if i<4 else 1 if i<12 else 2 if i<20 else 3 if i<28 else 4
        pat=[0,1,2,3,4,3,2,1] if i%2==0 else [0,1,2,4,3,2,3,1]
        if True:
            for k,q in enumerate(pat):T.at('hp',harp(c[q],[.45,.40,.44,.52,.30][s]+.12*(k==0)-.05*(k%2)),b0+k*.5,-3 if s==4 and i%2 else 0,-.35+.12*q,.014)
        T.at('hp',harp(r if hz(r)>50 else r,.5,4.),b0,-1,-.25,.01);low(T,'low',r,b0-.1,4.1,[.2,.24,.3,.4,.2][s])
        if s:
            g=[0,.30,.42,.58,.32][s]
            for n in(c[1:4] if s<3 else c[:5]):T.at('str',strings(n,4.1*T.spb,g,.9,1.5,4,.32+.12*(s==3)),b0-.2,-1,None)
            T.at('str',strings(r[:-1]+str(int(r[-1])+(1 if hz(r)<60 else 0)),4.1*T.spb,g+.05,.6,1.3,4,.3),b0-.12,0,None)
    A=motif(4,16,2)+[('B4',32,3),('D5',35,1),('E5',36,4),('C#5',40,2),('E5',42,2),('G#4',44,3.8)]
    for n,b,d in A:T.at('fl',flute(n,d*T.spb*.97,.6),b,0,.15,.012)
    for n,b,d in[('F#5',62,1),('E5',63,1)]:T.at('fl',flute(n,d*T.spb,.45),b-16,-3,.15)
    A2=[(n,b+32,d) for n,b,d in A]
    for n,b,d in A2:
        T.at('mel',strings(n,d*T.spb,.66,.28,.7,7,.6),b-.08,1,None,.01);T.at('mel',strings(n[:-1]+str(int(n[-1])-1),d*T.spb,.5,.3,.7,4,.45),b-.08,-2,None,.01)
    for n,b,d in[('A3',52,3.6),('F#3',56,3.6),('E3',60,3.6),('D3',64,3.6),('G#3',68,3.6),('A3',72,3.6),('G#3',76,3.8)]:T.at('hn',brass(n,d*T.spb,.42,.35,.8,4,0),b,0,-.0,.01)
    C=mj(4,80,1)+mj(4,88,1)[:2]+[('A5',90,2),('G#5',92,1),('E5',93,3),('C#5',96,1.5),('A5',97.5,.5),('B5',98,2),('A5',100,1),('F#5',101,3),('D5',104,1.5),('F#5',105.5,.5),('B5',106,2),('A5',108,1),('G#5',109,1),('E5',110,2)]
    for n,b,d in C:
        T.at('mel',strings(n,d*T.spb,.85,.16 if d>1 else .08,.6,8,.75),b-.06,2.5,None,.008);T.at('mel',strings(n[:-1]+str(int(n[-1])-1),d*T.spb,.7,.18,.6,5,.55),b-.06,0,None,.008);T.at('hn',brass(n[:-1]+str(int(n[-1])-1),d*T.spb*.98,.55,.12,.5,5,0),b,1,None,.008)
    for i in range(20,28):
        for n in V[H[i]][1][1:4]:T.at('ch',choir(n,4*T.spb,.5,'o' if i<24 else 'a',.8,1.4),i*4-.2,0,None)
        T.at('dr',drum(46,2.,.8,.1,1.5,.3),i*4,-3 if i%2 else 0,0,.004)
        if i%4==3:
            for k in range(4):T.at('dr',drum(62,1.,.45+.1*k,.1,1.4,.3),i*4+2+k*.5,-5+k,-.2+.1*k)
    for q in(78.,79.):T.at('dr',drum(58,1.2,.4+.2*(q-78),.1,1.4,.3),q,-4,0)
    for n,b,d in motif(4,112,2)[:5]+[('D4',128,3),('B3',131,1),('F#4',132,4),('G#4',136,4),('F4',140,3.6)]:T.at('pn',piano(n,d*T.spb+1.2,.46,.6),b,2,.05,.015);T.at('pn',piano(n[:-1]+str(int(n[-1])-1),d*T.spb+1.,.34,.7),b,0,-.1,.015)
    for b,n,p in((3,'F#5',.6),(11,'C#6',-.6),(14,'F#6',.4),(47,'C#6',.5),(115,'F#6',-.5),(123,'C#6',.5),(134,'F#6',.4)):T.at('fk',fork(n,6,.4,.6),b,0,p,.02)
    T.at('air',breath(3.,True,.6,.7),13.5,0,-.2);T.at('air',breath(3.4,False,.5,.7),112,0,.2)
    return T.out(-20.5,q=.33,glue=1.6,air=1.)
def vallee_nuit():
    seed(22);T=Track('m_vallee_nuit',60,96)
    T.grp('hp',4,{'HALL':-6});T.grp('pad',5,{'ABYSS':-5});T.grp('ch',-1,{'ABYSS':-4});T.grp('vc',4,{'HALL':-6});T.grp('fk',-9,{'ABYSS':-2});T.grp('vb',-7,{'ROTONDE':-5});T.grp('cl',-7,{'ROTONDE':-7});T.grp('hb',-1);T.grp('low',-7);T.grp('air',-12,{'ROTONDE':-6})
    H=[('F#1',('F#2','C#3','G#3','A3')),('D2',('D3','F#3','A3','C#4')),('B1',('B2','F#3','A3','D4')),('G1',('G2','D3','F#3','B3')),('A1',('A2','E3','B3','C#4')),('C#2',('C#3','F#3','G#3','B3'))]
    for i,(r,c) in enumerate(H):
        b0=i*16;low(T,'low',r,b0,16,.26)
        for k,n in enumerate(c):T.at('pad',strings(n,15.5,.34,3.,3.6,5,.16,.5),b0-1,-1.2*k,None)
        for n in c[1:3]:T.at('ch',choir(n,7.4,.42,'m',2.2,3.),b0+(0 if i%2 else 8),0,None)
        for k in range(16):
            if k%8 in(0,1,2,3,5) or (i>=3 and k%8==6):T.at('hp',harp((c+tuple(x[:-1]+str(int(x[-1])+1) for x in c))[[0,2,4,6,3,5,7,1][(k*3+i)%8]],.40+.1*(k%8==0)),b0+k,0,.5*np.sin(k*1.7),.02)
    for n,b,d in motif(3,16,2)+[('F#3',32,3),('A3',35,1),('B3',36,4),('A3',40,2),('F#3',42,5)]+[('E3',64,3),('B3',67,1),('C#4',68,4),('A3',72,2),('E3',74,5)]+[('G#3',80,3),('C#4',83,1),('D4',84,3),('B3',87,1),('G#3',88,7)]:T.at('vc',cello(n,d*T.spb*.97,.62,.25,.8),b-.08,0,None,.015)
    for n,b,d in motif(4,48,2):T.at('cl',clar(n,d*T.spb*.95,.5),b,0,.25,.015)
    for n,b,p in(('F#5',4,-.4),('C#5',5.5,.3),('D5',6,.1),('G#5',29,.5),('F#5',45,-.5),('C#6',62,.4),('A5',63,-.2),('F#5',78,.5),('D5',93,-.3),('C#5',94.5,.2)):T.at('vb',vibes(n,3.,.42,.05,.5),b,0,p,.02)
    for n,b,p in(('F#6',11,.6),('C#6',26,-.6),('F#5',41,.5),('G#5',57,-.5),('F#6',75,.4),('C#6',90,-.4)):T.at('fk',fork(n,7,.4,.5),b,0,p,.02)
    for b in range(0,96,8):T.at('hb',heart(.36,43),b,0,0)
    for b in(12,44,76):T.at('air',breath(4.,True,.4,.65),b,0,-.3);T.at('air',breath(4.4,False,.36,.6),b+4.3,0,.3)
    return T.out(-22,q=.3,glue=1.5)
PC=['F#','F#','A','E','D','D','G','C#'];PR={'F#':'F#1','A':'A1','E':'E2','D':'D2','G':'G1','C#':'C#2'}
def poursuite_1():
    seed(23);T=Track('m_poursuite_1',135,128);K=[b*4+k for b in range(32) for k in(0,2)]
    T.grp('sq',2,{'ROOM':-15},duck(K,T.spb,.4,.18));T.grp('os',7,{'HALL':-12});T.grp('pz',4,{'CELL':-9});T.grp('hh',8,{'ROOM':-11});T.grp('dr',0,{'CELL':-12});T.grp('tk',12,{'CELL':-9});T.grp('hb',0);T.grp('pn',-4,{'HALL':-10});T.grp('air',-8,{'HALL':-9})
    O={'F#':['F#3','C#4','F#3','D4','F#3','C#4','A3','G#3'],'A':['A3','E4','A3','F#4','A3','E4','C#4','B3'],'E':['E3','B3','E3','C#4','E3','B3','G#3','F#3'],'D':['D3','A3','D3','B3','D3','A3','F#3','E3'],'G':['G3','D4','G3','E4','G3','D4','B3','A3'],'C#':['C#3','G#3','C#3','A3','C#3','G#3','F3','G#3']}
    for i in range(32):
        c=PC[i%8];b0=i*4;s=i//8;R=69+12*np.log2(hz(PR[c])/440);R=R+12 if R<33 else R
        for k in range(16):
            u=[0,0,12,0,0,7,0,12,0,0,10 if c in('F#','E') else 11 if c!='C#' else 10,0,12,0,7,0][k];T.at('sq',seqn(R+u,.17,(600+500*np.sin(TAU*(i+k/16)/8-1)**2+250*s)*(1.4 if k%4==0 else .9),1.7,.6+.2*(k%4==0)),b0+k*.25,-1,.2*np.sin(k*2.3),.002)
        for k,n in enumerate(O[c]):
            T.at('os',T.rr('o'+n,lambda n=n:strings(n,.12,.75,.015,.10,5,.6,0),3),b0+k*.5,-1+2*(k in(0,3,6)),None,.004)
            if s%2:T.at('pz',pizz(n[:-1]+str(int(n[-1])+1),.5,.35),b0+k*.5+.25,-1,.45*(-1)**k,.004)
        for k in range(8):T.at('hh',T.rr('hh',lambda:hat(.055,.55,7000),6),b0+k*.5+(.25 if k in(3,7) else 0),-2-3*(k%2==0),.4,.003)
        for h in(0,2):T.at('dr',T.rr('k',lambda:drum(56,.4,.75,.3,1.7,.4),4),b0+h,-1,0,.002)
        for h in(1.5,3.25):T.at('tk',T.rr('t',lambda:metal(980,.12,.5,.6,.7,.06,8),5),b0+h,-5,-.5,.004)
        if i%4==0:T.at('hb',heart(.8),b0,0,0,0);T.at('hb',heart(.7),b0+2,0,0,0)
    for n,b,d in motif(3,32,2)+motif(3,96,2):T.at('pn',piano(n,d*T.spb+.4,.62,.3),b,1,-.1);T.at('pn',piano(n[:-1]+str(int(n[-1])-1),d*T.spb+.4,.6,.35),b,1,-.2)
    for b in(14.5,46.5,78.5,110.5):T.at('air',breath(.6,True,1.,1.1),b,0,0)
    return T.out(-20.5,q=.3,glue=2.2)
def poursuite_2():
    """couche superposable a la 1 : tambours, cuivres, cordes aigues"""
    seed(24);T=Track('m_poursuite_2',135,128)
    T.grp('dr',-2,{'CELL':-11,'ROTONDE':-13});T.grp('br',-5,{'ROTONDE':-9});T.grp('str',6.5,{'HALL':-8});T.grp('mt',10,{'ROTONDE':-8});T.grp('fx',-6,{'ROTONDE':-7});T.grp('ch',-1,{'ROTONDE':-7})
    TH={'F#':('A3','C#4','F#4'),'A':('A3','C#4','E4'),'E':('G#3','B3','E4'),'D':('A3','D4','F#4'),'G':('G3','B3','D4'),'C#':('G#3','C#4','F4')}
    for i in range(32):
        c=PC[i%8];b0=i*4;s=i//8
        for h,v in((0,0),(.75,-4),(1.5,-2),(2.75,-3)):T.at('dr',T.rr('B',lambda:drum(50,.8,1.,.6,1.9,.7),5),b0+h,v,0,.003)
        for h in(1,3):T.at('dr',T.rr('S',lambda:drum(126,.42,.85,.9,1.4,1.9),5),b0+h,-1,.08,.003);T.at('mt',T.rr('M',lambda:metal(285,.9,.8,.5,.8),4),b0+h,-5,-.5,.004)
        for h in(.5,1.75,2.25,3.5,3.75):
            if s%2 or h>3:T.at('dr',T.rr('T',lambda:drum(92,.4,.7,.5,1.4,.9),5),b0+h,-6,.4*(-1)**int(h),.004)
        if i%4==3:
            for k in range(6):T.at('dr',drum(115-9*k,.45,.6+.06*k,.5,1.5),b0+2.5+k*.25,-4+k*.4,-.5+.2*k,.003)
        for h,d in((0,.22),(1.5,.22),(2.75,.5)) if s in(0,2) else((0,1.6),):T.at('br',brass(PR[c] if hz(PR[c])>50 else PR[c],d if d<1 else 1.5,.85,.02,.18,4,.4),b0+h,-1,None,.004)
        if s in(1,3):
            for n in TH[c]:T.at('ch',choir(n,4*T.spb*.95,.5,'a',.12,.4,5),b0,-2,None)
        if i%4==0:T.at('fx',hp(noise(2.),2500,1)*np.exp(-t_(2.)/.5)*.32,b0,0,0,0)
        for k in range(16) if s>=2 else():n=TH[c][[0,1,2,1][k%4]];T.at('str',T.rr('x'+n,lambda n=n:strings(n[:-1]+str(int(n[-1])+1),.07,.7,.012,.08,4,.8,0),3),b0+k*.25,-6+3*(k%4==0),None,.003)
    M=motif(3,32)+[('F#3',40,1.5),('C#4',41.5,.5),('E4',42,2),('C#4',44,1),('B3',45,3),('A3',48,1.5),('D4',49.5,.5),('F#4',50,2),('E4',52,1),('D4',53,3),('B3',56,1.5),('D4',57.5,.5),('G4',58,2),('F4',60,2),('G#4',62,1.8)]
    for t0 in(0,64):
        for n,b,d in M:T.at('br',brass(n,d*T.spb*.92,.8,.03,.2,5,0),b+t0,1,None,.005);T.at('str',strings(n[:-1]+str(int(n[-1])+1),d*T.spb,.85,.05,.25,7,.8),b+t0,0,None,.005)
    for b,n in((0,'C#5'),(8,'E5'),(16,'D5'),(24,'G5'),(28,'F5'),(64,'F#5'),(72,'E5'),(80,'F#5'),(88,'G5'),(92,'G#5')):T.at('str',strings(n,(4 if b%32>=24 else 8)*T.spb*.95,.62,.4,.4,6,.7,1,.55),b,-2,None)
    for b in(30,62,94,126):T.at('fx',rev(metal(230,2*T.spb+.02,1,0,.8)),b,0,0,0)
    return T.out(-20,q=.3,glue=2.6)
def hauteur():
    seed(25);T=Track('m_hauteur',72,32)
    T.grp('pad',4,{'HALL':-5});T.grp('ch',0,{'ABYSS':-5});T.grp('gl',-4,{'ABYSS':-4});T.grp('hp',2,{'HALL':-6});T.grp('low',-10);T.grp('fl',-3,{'ABYSS':-5})
    H=[('F#2',('C#4','F#4','G#4','A4','C#5')),('D2',('D4','F#4','A4','C#5','E5')),('A1',('C#4','E4','A4','B4','E5')),('E2',('B3','E4','G#4','B4','F#5'))]
    for i,(r,c) in enumerate(H):
        b0=i*8;low(T,'low',r,b0,8,.25)
        for k,n in enumerate(c):T.at('pad',strings(n,8*T.spb,.42,1.8,2.6,5,.5,.8),b0-.5,-.8*k,None);
        for n in c[:3]:T.at('ch',choir(n,7.6*T.spb,.45,'a',1.8,2.6),b0-.4,-2,None)
        for k in range(16):n=c[k%5];o=int(n[-1])+(k//5)%2;T.at('gl' if k%2 else 'hp',(glass(n[:-1]+str(o+1),2.4,.32) if k%2 else harp(n[:-1]+str(o),.42)),b0+k*.5,0,.7*np.sin(k*1.3+i),.012)
    for n,b,d in[('C#5',2,4),('E5',10,3),('F#5',13,3),('E5',18,4),('B4',26,5)]:T.at('fl',flute(n,d*T.spb,.4),b,0,.2,.015)
    return T.out(-21,q=.33,glue=1.4,air=1.)
def hameau():
    seed(26);T=Track('m_hameau',104,108)
    T.grp('ac',-2,{'ROOM':-11,'HALL':-15});T.grp('ac2',-3,{'ROOM':-11,'HALL':-15});T.grp('bs',2,{'ROOM':-14});T.grp('pz',4,{'ROOM':-9});T.grp('cl',-7,{'HALL':-10});T.grp('br',8,{'ROOM':-10});T.grp('vb',-10,{'HALL':-9});T.grp('str',3,{'HALL':-8});T.grp('fx',-4,{'ROTONDE':-6})
    C={'F#':('F#2','C#2',('A3','C#4','F#4')),'D':('D2','A1',('A3','D4','F#4')),'B':('B1','F#2',('B3','D4','F#4')),'C#':('C#2','G#1',('B3','F4','G#4')),'A':('A1','E2',('A3','C#4','E4')),'E':('E2','B1',('G#3','B3','D4')),'G':('G1','D2',('G3','B3','D4'))}
    a=['F#','F#','D','C#','B','F#','C#','F#'];b=['A','A','E','E','D','A','G','C#'];F=a+a[:6]+['C#','F#']+b+a+['B','G','C#','C#']
    for i,c in enumerate(F):
        r,q,ch=C[c];b0=i*3;T.at('bs',bass(r if i%2==0 or c!=F[i-1] else q,.9*T.spb,.72,.4),b0,0,-.1,.008)
        for k in(1,2):
            for n in ch[:3]:T.at('pz',pizz(n,.36+.05*(k==1),.4),b0+k+.02,0,.35,.009)
            T.at('br',T.rr('t',lambda:brush('tap',.22,.4),5),b0+k,-2,-.3,.006)
        T.at('br',T.rr('s',lambda:brush('swirl',.5,.4),4),b0,-5,-.3)
        if 16<=i<24:
            for n in ch:T.at('str',strings(n,3*T.spb*.95,.4,.35,.6,4,.35),b0,-2,None)
        if i>=8 and not 16<=i<24 and i%2==0:
            for n in ch[:2]:T.at('ac2',accord(n,2.7*T.spb,.4),b0,0,None,.006)
    A=[('F#4',0,2),('C#5',2,1),('D5',3,2.6),('A4',6,1),('B4',7,.5),('A4',7.5,1.4),('G#4',9,2.7),('F#4',12,1),('B4',13,1),('D5',14,1),('C#5',15,2),('A4',17,1),('G#4',18,1),('F4',19,1),('G#4',20,1),('F#4',21,2.6)]
    A2=A[:10]+[('F#4',36-24,1)][:0]+[('F#4',12,.5),('G#4',12.5,.5),('B4',13,1),('E5',14,1),('D5',15,.5),('C#5',15.5,1.5),('A4',17,1),('B4',18,.5),('A4',18.5,.5),('G#4',19,1),('F4',20,1),('F#4',21,2.6)]
    A2=A2[:7]+A2[10:]
    B=[('E5',0,2),('C#5',2,1),('A4',3,1.5),('B4',4.5,.5),('C#5',5,1),('D5',6,2),('B4',8,1),('G#4',9,2.6),('F#4',12,1),('A4',13,1),('D5',14,1),('C#5',15,2),('A4',17,1),('B4',18,1.5),('D5',19.5,.5),('G5',20,1),('F5',21,1),('G#5',22,1),('C#5',23,.9)]
    for t0,L_,v in((0,A,.55),(24,A2,.62),(48,B,.66),(72,A2,.62)):
        for n,bt,d in L_:
            T.at('ac',accord(n,d*T.spb*.93,v+.08*(bt%3==0)),t0+bt,0,None,.012)
            if t0==48:T.at('ac2',accord({'E5':'C#5','C#5':'A4','A4':'E4','B4':'G#4','D5':'B4','G#4':'E4','F#4':'D4','G5':'D5','F5':'C#5','G#5':'F5'}[n],d*T.spb*.93,v),t0+bt,-1,None,.012)
            if t0==72 and d<=1.5:T.at('ac',accord(n[:-1]+str(int(n[-1])+1),.09,.35),t0+bt-.13,-5,None,0)
    for n,bt,d in[('F#3',24,3),('A3',27,3),('F#3',30,3),('F3',33,3),('B3',36,3),('A3',39,3),('G#3',42,3),('F#3',45,2.6),('F#3',72,2),('E3',74,1),('D3',75,3),('F#3',78,3),('G#3',81,3),('D3',84,3),('C#3',87,3),('F3',90,3),('F#3',93,2.6)]:T.at('cl',clar(n,d*T.spb*.95,.6),bt,0,-.3,.012)
    for n,bt,d in motif(4,96,1)[:0]+[('D5',96,2),('F#5',98,1),('G5',99,2.7),('C#5',102,1),('B4',103,1),('G#4',104,1),('F4',105,2.4)]:T.at('ac',accord(n,d*T.spb*.95,.5),bt,-1,None,.014);T.at('vb',vibes(n,1.6,.5,.3),bt,0,.3)
    for bt in(0,48):T.at('fx',partials(hz('F#4')*np.array([.5,1,1.19,1.5,2,2.66,4.1]),np.array([.5,.8,.7,.35,1,.3,.2]),np.array([1.8,1.1,.8,.5,.45,.2,.1]),5.)*.12,bt,-4,-.5,0)
    return T.out(-20.5,q=.32,glue=1.9,air=.5)
ALL=dict(m_vallee_jour=vallee_jour,m_vallee_nuit=vallee_nuit,m_poursuite_1=poursuite_1,m_poursuite_2=poursuite_2,m_hauteur=hauteur,m_hameau=hameau)
if __name__=='__main__':
    for k in sys.argv[1:] or ALL:ALL[k]()
