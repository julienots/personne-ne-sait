"""moves2.py : combat, life in prison and in the valley"""
from moves import *
from anims import close
from handmade import _sl
G=dict(ground=True);S6=dict(arm=(5.5,.62),head=(5.5,.75));S5=dict(arm=(4.5,.65),head=(5.,.75),body=(6.,.8))
def tail(c,W1,p1,t0,t1):
    """blend the end of a clip into a library pose"""
    L=c.local();E=Clip(W1[None],p1[None]).local()[0]
    for i in range(len(L)):
        w=ss(t0,t1,i/c.fps)
        if w>0:
            for j in range(len(NAMES)):L[i,j]=_sl(L[i,j],E[j],w)
            c.pel[i]=c.pel[i]*(1-w)+p1*w
    c.W=from_local(L);return c
def combat(C):
    F=FIGHT;mk=lambda d,k,**m:make(d,k,False,m.pop('mod',None),fps=m.pop('fps',60),follow=m.pop('follow',S6),ground=True,**m)
    PV=dict(al=V(.05,AH,.10),tl=V(0,38,0),kl=V(.7,0,1))
    C['kick']=mk(.62,[(0,F),(.11,dict(PV,pel=V(.045,-.05,.05),prot=V(-8,10,-4),spine=V(16,-6,4),head=V(-6,-4,0),asr=1.,legr=V(104,4,128,-4,4),arml=V(44,20,112,24,0,6),armr=V(10,24,96,16,0,6),toer=0.)),
        (.205,dict(PV,pel=V(.05,-.02,.17),prot=V(-26,14,-6),spine=V(6,-10,4),head=V(8,-6,2),legr=V(112,2,6,-16,2),arml=V(26,40,92,14,0,6),armr=V(-34,44,60,4,0,4),toer=16.)),(.27,dict(prot=V(-27,14,-6),legr=V(110,2,9,-14,2))),
        (.38,dict(PV,pel=V(.04,-.06,.08),prot=V(-6,6,-4),spine=V(12,-8,2),head=V(-4,2,0),legr=V(84,4,112,4,4),toer=0.,arml=V(38,18,112,22,0,6),armr=V(18,16,112,20,0,6))),(.50,{**F,'pel':V(0,-.115,.02)}),(.62,F)],hit_time=.205,reach=1.05,hit_bone='foot_r')
    C['uppercut']=mk(.62,[(0,F),(.13,dict(pel=V(-.05,-.24,.0),prot=V(12,-44,-4),spine=V(20,-26,-10),head=V(-14,62,4),armr=V(-22,16,74,8,-40,0),arml=V(46,14,118,24,0,6),cr=V(-10,-6),tr=V(10,-44,0),toer=-10.)),
        (.225,dict(pel=V(.03,.0,.10),prot=V(-4,16,4),spine=V(-10,24,8),head=V(-8,-34,-4),armr=V(118,-4,74,0,-50,10),arml=V(12,26,104,18,0,6),cr=V(20,14),tr=V(38,-14,0),toer=-34.,ar=V(-.12,AH+.05,-.16),tl=V(6,8,0))),
        (.31,dict(pel=V(.035,.015,.11),prot=V(-8,24,4),spine=V(-14,30,8),armr=V(146,-2,62,0,-50,10),tl=V(14,8,0),toel=-14.)),(.44,{**F,'pel':V(0,-.12,.03),'armr':V(48,14,118,24,0,6)}),(.62,F)],hit_time=.225,hit_bone='hand_r')
    def spin(p,t,w):
        y=p['prot'][1];g=ss(.02,.10,t)*(1-ss(.54,.66,t));P0=V(.04,AH,.10);p['al']=p['al']*(1-g)+P0*g;f=y+24;b=p['tl']+V(0,360 if t>.4 else 0,0);p['tl']=b*(1-g)+V(b[0],f,0)*g;p['kl']=nz(Ry(f if g>0 else 0)@V(.25,0,1))*g+p['kl']*(1-g)
    LK=dict(asr=1.,legr=V(16,92,10,24,-10),pel=V(.05,.02,.06),spine=V(4,16,10),arml=V(20,62,70,10,0,0),armr=V(-30,66,50,0,0,0),toer=0.)
    C['spin_kick']=mk(.78,[(0,F),(.11,dict(pel=V(.03,-.16,.04),prot=V(8,-52,0),spine=V(16,-30,0),head=V(-8,66,0),arml=V(70,10,60,30,0,0),armr=V(-30,40,80,4,0,0),tl=V(10,0,0),toel=-10.)),(.21,dict(LK,prot=V(0,40,-14),legr=V(52,58,82,20,-6),head=V(0,4,8))),(.27,dict(LK,prot=V(-2,92,-24),head=V(0,-56,14))),
        (.38,dict(LK,prot=V(-2,196,-24),head=V(0,40,14))),(.48,dict(LK,prot=V(2,286,-16),legr=V(20,64,42,26,0),head=V(0,46,6))),(.60,{**F,'asr':1.,'legr':V(14,14,70,10,0),'prot':V(8,340,0),'pel':V(0,-.14,.0),'head':V(-6,30,0)}),(.68,{**F,'prot':V(5,337,0),'pel':V(0,-.13,-.01)}),(.78,{**F,'prot':V(5,336,0)})],mod=spin,hit_time=.27,hit_end=.44,hit_bone='foot_r',reach=1.)
    C['heavy_punch']=mk(.82,[(0,F),(.17,dict(pel=V(-.07,-.17,-.16),prot=V(4,-58,-4),spine=V(4,-44,-6),head=V(-4,92,4),armr=V(-54,44,112,0,0,10),arml=V(76,10,34,20,0,0),cr=V(6,-20),cl=V(4,14),al=V(.125,AH+.07,.12),tl=V(-14,0,0),fistl=.4,tr=V(0,-60,0),toer=0.)),(.25,dict(pel=V(-.075,-.18,-.17),spine=V(3,-48,-6),armr=V(-58,46,116,0,0,10))),
        (.345,dict(al=V(.14,AH,.52),tl=V(0,4,0),pel=V(.02,-.20,.27),prot=V(16,30,4),spine=V(16,42,6),head=V(-34,-58,-4),hsr=0.,hr=V(-.02,1.20,1.06),er=V(-1,-.35,0),fr=V(.05,-.02,1),nr=V(.25,-1,0),arml=V(-40,34,88,4,0,0),cr=V(6,30),cl=V(0,-14),fistl=.9,ar=V(-.13,AH+.06,-.26),tr=V(44,-22,0),toer=-40.)),
        (.44,dict(hr=V(.05,1.14,1.08),pel=V(.03,-.215,.29),spine=V(19,50,6),head=V(-36,-64,-4))),(.62,{**F,'al':V(.13,AH,.36),'hsr':1.,'pel':V(0,-.16,.12),'spine':V(16,0,0),'head':V(-12,22,0)}),(.82,F)],hit_time=.345,hit_bone='hand_r',reach=1.15,follow=dict(head=(6.,.8)))
    # dodges : the root travels
    def dg(D,ax,T=.42):
        def r(t):
            u=min(1,t/.33);s=D*(1-(1-u)**2.0);h=0.
            return(s if ax==0 else 0,h,s if ax==2 else 0,0)
        return r
    r=dg(1.7,0)
    C['dodge_l']=mk(.42,[(0,F),(.07,dict(pel=V(.10,-.26,.0),prot=V(10,-20,20),spine=V(20,-10,14),head=V(-16,28,-20),asl=1.,asr=1.,legl=V(24,40,56,10,10),legr=V(2,26,20,36,6),arml=V(30,30,104,16,0,6),armr=V(30,46,84,10,0,6),toer=0.)),
        (.19,dict(pel=V(.02,-.30,.0),prot=V(16,-22,8),spine=V(26,-12,-4),head=V(-24,32,0),legl=V(46,26,72,-6,10),legr=V(36,8,86,20,6),arml=V(34,26,112,20,0,6),armr=V(26,30,110,18,0,6))),(.30,{**F,'pel':V(-.05,-.23,.0),'prot':V(8,-24,-10),'spine':V(16,-12,-6),'al':V(.22,AH,.15),'ar':V(-.10,AH+.03,-.16)}),(.42,F)],root=r)
    C['dodge_r']=mk(.42,[(0,F),(.07,dict(pel=V(-.10,-.26,.0),prot=V(10,-24,-20),spine=V(20,-10,-14),head=V(-16,30,20),asl=1.,asr=1.,legl=V(4,26,20,36,6),legr=V(20,40,56,10,16),arml=V(34,40,92,12,0,6),armr=V(30,30,108,18,0,6),toer=0.)),
        (.19,dict(pel=V(-.02,-.30,.0),prot=V(16,-22,-8),spine=V(26,-12,4),head=V(-24,32,0),legl=V(50,8,88,20,6),legr=V(20,28,66,0,14),arml=V(34,26,112,20,0,6),armr=V(26,30,110,18,0,6))),(.30,{**F,'pel':V(.05,-.23,.0),'prot':V(8,-24,10),'spine':V(16,-12,6),'ar':V(-.24,AH,-.18)}),(.42,F)],root=lambda t:tuple(-x for x in r(t)))
    C['dodge_b']=mk(.44,[(0,F),(.08,dict(pel=V(0,-.24,-.10),prot=V(20,-20,0),spine=V(28,-10,0),head=V(-32,30,0),asl=1.,asr=1.,legl=V(72,6,40,20,4),legr=V(30,8,86,0,14),arml=V(62,28,60,12,0,0),armr=V(56,34,60,10,0,0),toer=0.)),
        (.20,dict(pel=V(0,-.12,-.03),prot=V(10,-20,0),spine=V(22,-10,0),head=V(-22,30,0),legl=V(58,6,62,20,4),legr=V(-4,8,40,30,14),arml=V(66,30,64,14,0,0),armr=V(50,36,70,10,0,0))),(.31,{**F,'pel':V(0,-.21,.05),'spine':V(22,-12,0),'head':V(-16,33,0)}),(.44,F)],root=dg(-1.5,2))
    B=dict(F,pel=V(0,-.15,-.05),prot=V(12,-16,0),spine=V(24,-6,0),head=V(2,18,0),arml=V(78,-6,112,30,0,8),armr=V(86,-10,100,34,0,8),cl=V(20,16),cr=V(20,16),fistl=1.,fistr=1.)
    def bb(p,t,w):p['pel']=p['pel']+V(0,.006*sin(w),0);p['spine']=p['spine']+V(1.4*sin(w),0,0);p['arml']=p['arml']+V(1.5*sin(w-.8),0,2*sin(w-1),0,0,0);p['armr']=p['armr']+V(1.5*sin(w-1.2),0,2*sin(w-1.4),0,0,0)
    C['block']=make(1.2,[(0,B)],True,bb,fps=30,ground=True)
    C['counter']=mk(.66,[(0,F),(.10,dict(pel=V(.02,-.12,-.05),prot=V(4,-34,0),spine=V(8,-30,-6),head=V(-6,62,0),arml=V(74,26,82,-24,0,-14),armr=V(-6,20,124,16,0,6),fistl=.0,cl=V(10,14))),(.19,dict(arml=V(66,66,70,-30,30,-10),pel=V(.02,-.13,.02),spine=V(8,-20,-4))),
        (.27,dict(al=V(.13,AH,.30),pel=V(.02,-.15,.17),prot=V(12,24,2),spine=V(12,36,4),head=V(-16,-46,0),hsr=0.,hr=V(-.01,1.33,.90),er=V(-1,-.5,0),fr=V(0,.04,1),nr=V(.2,-1,0),arml=V(-24,30,104,10,0,6),fistl=.8,cr=V(8,28),ar=V(-.13,AH+.04,-.22),tr=V(34,-20,0),toer=-30.)),
        (.35,dict(hr=V(.0,1.32,.92),pel=V(.02,-.155,.18))),(.50,{**F,'hsr':1.,'al':V(.13,AH,.24),'pel':V(0,-.12,.06)}),(.66,F)],hit_time=.27,parry_time=.10,hit_bone='hand_r',follow=dict(head=(6.,.8)))
    gr=lambda x,y,z:dict(hl=V(x+.17,y,z),hr=V(x-.17,y,z),hsl=0.,hsr=0.,fl=V(-.2,.45,.85),fr=V(.2,.45,.85),nl=V(-.55,-.4,.5),nr=V(.55,-.4,.5),el=V(.7,-1,-.2),er=V(-.7,-1,-.2),relax=.6)
    C['throw_grab']=mk(.95,[(0,F),(.14,dict(gr(0,1.30,.62),pel=V(0,-.14,.12),prot=V(12,0,0),spine=V(14,0,0),head=V(-18,0,0),fistl=.2,fistr=.2,al=V(.13,AH,.28),cl=V(4,16),cr=V(4,16))),(.22,dict(gr(0,1.30,.58),fistl=.85,fistr=.85)),
        (.42,dict(gr(-.30,.98,.32),pel=V(-.07,-.27,-.04),prot=V(12,-34,-6),spine=V(20,-42,-10),head=V(-10,30,10),tl=V(10,-16,0),toel=-8.,ar=V(-.22,AH,-.16),tr=V(0,-46,0),toer=0.)),
        (.56,dict(gr(.10,1.48,.60),pel=V(.05,-.05,.12),prot=V(-2,22,4),spine=V(-4,36,8),head=V(-4,-30,-4),tl=V(0,14,0),toel=0.,tr=V(34,-14,0),toer=-30.,ar=V(-.18,AH+.04,-.14))),(.62,dict(gr(.42,1.66,.52),fistl=.0,fistr=.0,spine=V(-2,52,10),prot=V(0,34,4),head=V(-6,-46,-6))),
        (.78,{**F,'pel':V(.01,-.13,.03),'arml':V(56,40,50,10,0,0),'armr':V(60,10,60,24,0,0),'fistl':.3,'fistr':.3,'spine':V(12,10,0),'head':V(-10,8,0)}),(.95,F)],grab_time=.18,hit_time=.58,follow=dict(head=(5.,.8)),victim='grab a partner 0.62 m ahead, release at hit_time towards +z +x')
    LA=dict(prot=V(-62,0,0),spine=V(26,0,0),head=V(20,0,0),asl=1.,asr=1.,legl=V(44,10,26,14,6),legr=V(26,12,44,20,6),arml=V(72,40,26,0,0,-10),armr=V(58,52,34,0,0,-10),fistl=0.,fistr=0.,relax=.3,cl=V(8,16),cr=V(8,16))
    def fla(p,t,w):
        p['prot']=p['prot']+V(4*sin(w),3*sin(w+1),6*sin(w));p['head']=p['head']+V(5*sin(w-1),6*sin(w),0)
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(13*sin(w+2*i),11*sin(w-1+2*i),12*sin(w-1.5+2*i),0,0,12*sin(w-2+2*i));p['leg'+s]=p['leg'+s]+V(11*sin(w+pi*i),0,14*sin(w-1+pi*i),8*sin(w-1.6),0)
    C['launched']=make(.8,[(0,LA)],True,fla,fps=30)
    gu=lib(l2,'LayToIdle');W0,p0=gu.W[0],gu.pel[0]
    c=make(.6,[(0,LA),(.08,dict(LA,pel=V(0,-.77,0),prot=V(-80,0,0),spine=V(14,0,0),head=V(30,0,0),legl=V(66,10,40,20,8),legr=V(52,12,56,20,8),arml=V(40,70,20,0,0,-10),armr=V(40,70,20,0,0,-10))),(.20,dict(pel=V(0,-.70,-.05),prot=V(-84,0,3),spine=V(4,0,0),head=V(6,0,0),legl=V(30,10,34,20,8),legr=V(24,12,44,20,8),arml=V(20,80,16,0,0,-4),armr=V(10,80,16,0,0,-4))),(.34,dict(pel=V(0,-.79,-.08),prot=V(-90,0,0),spine=V(0,0,0),head=V(0,0,0),legl=V(4,8,10,30,10),legr=V(6,8,18,30,10)))],False,None,fps=60,follow=dict(arm=(6.,.6),head=(6.,.5)))
    C['land_back']=tail(c,W0,p0,.22,.52);c.meta.update(ends_like='get_up')
    hd=lambda x,z:dict(hl=V(x,.035,z),hr=V(-x,.035,z),hsl=0.,hsr=0.,fl=V(-.1,0,1),fr=V(.1,0,1),nl=V(0,-1,0),nr=V(0,-1,0),el=V(.8,.6,-1),er=V(-.8,.6,-1))
    C['get_up_front']=mk(1.15,[(0,dict(hd(.30,.42),pel=V(0,-.805,-.05),prot=V(88,0,0),spine=V(-4,0,0),head=V(-6,38,0),asl=1.,asr=1.,legl=V(2,8,8,60,14),legr=V(-2,10,14,60,14),relax=.2,cl=V(12,0),cr=V(12,0))),(.16,dict(head=V(-22,10,0),spine=V(-10,0,0))),(.42,dict(pel=V(0,-.62,-.08),prot=V(62,0,0),spine=V(-4,0,0),head=V(-22,0,0),legl=V(4,8,16,40,10),legr=V(40,24,90,20,20))),
        (.66,dict(pel=V(0,-.40,-.02),prot=V(48,-8,0),spine=V(28,-6,0),head=V(-34,0,0),hl=V(.26,.035,.46),hr=V(-.24,.10,.50),ar=V(-.14,AH,.22),tr=V(0,-8,0),asr=0.,kr=V(-.4,0,1),asl=1.,legl=V(-6,6,34,14,8),toel=-46.)),
        (.86,dict(pel=V(0,-.24,.02),prot=V(24,-6,0),spine=V(28,-6,0),head=V(-26,4,0),hsl=1.,hsr=1.,arml=V(26,14,30,8,0,0),armr=V(20,16,60,20,0,0),asl=0.,al=V(.12,AH+.02,-.12),tl=V(20,8,0),toel=-20.)),(1.15,{**STAND,'toel':0.,'toer':0.})],follow=dict(head=(4.,.8),body=(5.,.85)))
    ST=dict(al=V(.17,AH,.05),ar=V(-.15,AH,-.08),pel=V(0,-.10,0),prot=V(6,0,0),spine=V(20,0,0),head=V(16,0,0),arml=V(6,10,16,4,0,8),armr=V(2,12,20,4,0,8),kl=V(.1,0,1),fistl=.1,fistr=.1,cl=V(-10,4),cr=V(-10,4))
    def dz(p,t,w):
        p['pel']=p['pel']+V(.055*sin(w),-.018*sin(2*w),.035*cos(w));p['prot']=p['prot']+V(3*cos(w),5*sin(w),-4*sin(w));p['spine']=p['spine']+V(6*cos(w-.7),8*sin(w-.5),9*sin(w-.7));p['head']=p['head']+V(16*cos(w-1.4),6*sin(w-1),18*sin(w-1.4))
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(12*cos(w-1.3),(7-14*i)*sin(w-1.2),6*sin(w-1.8),0,0,0)
    C['stun']=make(1.7,[(0,ST)],True,dz,fps=30,ground=True)
    TZ=dict(al=V(.13,AH+.045,.04),ar=V(-.13,AH+.04,-.04),tl=V(26,8,0),tr=V(24,-8,0),toel=-26.,toer=-24.,pel=V(0,.0,.04),prot=V(-8,0,0),spine=V(-20,0,4),head=V(-26,0,8),arml=V(24,24,118,20,0,30),armr=V(16,30,124,20,0,30),cl=V(18,-10),cr=V(18,-10),fistl=.9,fistr=.9)
    def zz(p,t,w):
        k=[sin(6*w)*.6+sin(9*w+1)*.6,sin(7*w+2)*.7+sin(4*w)*.5,sin(8*w+.5)*.6+sin(5*w+3)*.6];a=.8+.4*sin(w)
        p['pel']=p['pel']+a*V(.010*k[0],.008*k[1],.008*k[2]);p['prot']=p['prot']+a*V(2.5*k[1],3*k[0],2*k[2]);p['spine']=p['spine']+a*V(4*k[2],5*k[1],4*k[0]);p['head']=p['head']+a*V(7*k[0],6*k[2],7*k[1])
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+a*V(7*k[i],6*k[2-i],9*k[1],0,0,10*k[2]);p['k'+s]=p['k'+s]+V(.05*k[i],0,0)
        p['al'][1]+=.006*k[0];p['ar'][1]+=.006*k[1]
    C['taser_hit']=make(.8,[(0,TZ)],True,zz,fps=60,ground=True)
    AM=dict(al=V(.12,AH,.16),ar=V(-.13,AH,-.17),tl=V(0,10,0),tr=V(0,-40,0),kr=V(-.5,0,1),pel=V(0,-.055,-.01),prot=V(3,16,0),spine=V(5,14,0),head=V(-2,-28,-4),hsr=0.,hr=V(-.10,1.455,.60),er=V(-.7,-1,0),fr=V(.10,.02,1),nr=V(1,-.12,-.1),fistr=.72,cr=V(6,14),arml=V(12,26,72,26,0,4),fistl=.5,relax=.4)
    def am(p,t,w):p['pel']=p['pel']+V(0,.003*sin(w),0);p['spine']=p['spine']+V(-1.2*sin(w),0,0);p['hr']=p['hr']+V(.003*sin(2*w),.007*sin(w-.5),0)
    C['aim_taser']=make(2.,[(0,AM)],True,am,fps=30,ground=True)
    C['shoot_taser']=mk(.55,[(0,AM),(.07,dict(hr=V(-.10,1.46,.62))),(.12,dict(hr=V(-.115,1.56,.50),fr=V(.08,.55,1),spine=V(0,10,0),pel=V(0,-.06,-.03),cr=V(12,4),head=V(0,-24,-4))),(.30,AM),(.55,AM)],hit_time=.08,follow=dict(head=(6.,.7)))
    GA=dict(prot=V(-10,0,0),spine=V(-20,0,0),head=V(-22,0,0),asl=1.,asr=1.,legl=V(8,10,34,40,8),legr=V(-10,8,50,44,8),arml=V(-18,48,34,-6,0,-12),armr=V(-18,48,34,-6,0,-12),cl=V(20,-10),cr=V(20,-10),fistl=.1,fistr=.1,relax=.2)
    def stg(p,t,w):
        p['prot']=p['prot']+V(4*sin(w),8*sin(w+.6),5*sin(2*w));p['spine']=p['spine']+V(7*sin(2*w),10*sin(w-.4),6*sin(w-1));p['head']=p['head']+V(9*sin(2*w-.8),14*sin(w-1),6*sin(w));p['pel']=p['pel']+V(.012*sin(w),.02*sin(2*w-1),0)
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(14*sin(2*w+pi*i),10*sin(w+i),22*sin(2*w-.9+pi*i),0,0,14*sin(2*w-1.4));p['leg'+s]=p['leg'+s]+V(24*sin(2*w+pi*i),0,30*sin(2*w-1.1+pi*i),8*sin(2*w-2),0)
    C['grabbed_air']=make(1.6,[(0,GA)],True,stg,fps=30)
    TK=dict(STAND,al=V(.12,AH,.10),ar=V(-.13,AH,-.12),tr=V(0,-26,0),pel=V(0,-.04,0),prot=V(3,10,0),spine=V(3,16,0),head=V(-6,-24,0),hsr=0.,hr=V(-.16,1.50,.52),er=V(-1,-.6,.1),fr=V(.05,.86,.42),nr=V(0,-.4,1),fistr=.08,cr=V(8,14),arml=V(-4,20,46,14,0,0),fistl=.45,relax=.2)
    def tk(p,t,w):p['hr']=p['hr']+V(.014*sin(w),.018*sin(w-.6),.008*sin(2*w));p['fr']=p['fr']+V(.06*sin(w-1),0,.05*sin(2*w));p['spine']=p['spine']+V(-1.3*sin(w),1.5*sin(w),0);p['pel']=p['pel']+V(0,.004*sin(w),0);p['fistr']+=.08*sin(2*w-1);p['armr']=p['armr']
    C['carry_tk']=make(2.,[(0,TK)],True,tk,fps=30,ground=True,upper_body=True)
    C['tk_throw']=mk(.6,[(0,TK),(.13,dict(pel=V(-.03,-.09,-.08),prot=V(0,-14,0),spine=V(-4,-26,-4),head=V(-2,34,0),hr=V(-.40,1.60,.02),er=V(-1,-.4,-.6),fr=V(-.1,.9,-.1),nr=V(.2,-.1,1),cr=V(14,-14),fistr=.45)),(.215,dict(al=V(.12,AH,.22),pel=V(.02,-.10,.13),prot=V(9,22,0),spine=V(12,34,2),head=V(-14,-46,0),hr=V(-.04,1.42,.86),fr=V(.05,.75,.65),nr=V(0,-.6,1),cr=V(6,28),fistr=0.,relax=0.,arml=V(-34,30,60,6,0,0),tr=V(26,-24,0),toer=-24.,ar=V(-.13,AH+.03,-.12))),
        (.32,dict(hr=V(.0,1.38,.88),spine=V(14,40,2))),(.6,TK)],hit_time=.2,follow=dict(head=(6.,.8)))
def life(C):
    def a(n,l,src,**k):C[n]=lib(l,src,True,**k);C[n].fps=30
    a('swim',l1,'Swim_Fwd_Loop',swim_speed=2.0);a('swim_idle',l1,'Swim_Idle_Loop');a('drive',l1,'Driving_Loop')
    lp=lambda d,p,m,**k:make(d,p if isinstance(p,list) else [(0,p)],True,m,fps=30,ground=k.pop('ground',True),**k)
    def br(a=1.):
        def m(p,t,w):
            p['spine']=p['spine']+V(-1.6*a*sin(w),0,0);p['pel']=p['pel']+V(.003*sin(w),.003*a*cos(w),0)
            for s in 'lr':p['h'+s]=p['h'+s]+V(0,.006*a*sin(w-.4),0);p['arm'+s]=p['arm'+s]+a*V(1.*sin(w-.5),.8*sin(w-.3),0,0,0,0)
        return m
    both=lambda *f:(lambda p,t,w:[g(p,t,w) for g in f] and None)
    SG=dict(pel=V(0,-.795,-.10),prot=V(-16,0,0),spine=V(38,0,0),head=V(-10,0,0),al=V(.13,AH,.44),ar=V(-.13,AH,.40),kl=V(.25,1,.4),kr=V(-.25,1,.4),hsl=0.,hsr=0.,hl=V(.06,.50,.38),hr=V(-.05,.47,.40),fl=V(-.8,-.2,.5),fr=V(.8,-.2,.5),nl=V(-.3,-.8,-.5),nr=V(.3,-.8,-.5),el=V(1,-.4,-.2),er=V(-1,-.4,-.2),fistl=.35,fistr=.35,cl=V(4,12),cr=V(4,12))
    C['sit_ground']=lp(3.4,SG,both(br(1.),lambda p,t,w:p.update(head=p['head']+V(3*sin(w+1),9*sin(w),0))))
    WF=dict(pel=V(0,-.53,-.12),prot=V(14,0,0),spine=V(28,0,0),head=V(-18,0,0),al=V(.15,AH+.03,.10),ar=V(-.15,AH+.03,.02),tl=V(16,14,0),tr=V(20,-14,0),toel=-16.,toer=-20.,kl=V(.5,.2,1),kr=V(-.5,.2,1),hsl=0.,hsr=0.,hl=V(.13,.80,.46),hr=V(-.13,.80,.46),fl=V(-.05,.45,.9),fr=V(.05,.45,.9),nl=V(0,-.9,.5),nr=V(0,-.9,.5),el=V(.8,-.7,-.2),er=V(-.8,-.7,-.2),fistl=.05,fistr=.05,relax=.6)
    RB=dict(hl=V(.045,.86,.36),hr=V(-.045,.86,.36),fl=V(-.05,.55,.8),fr=V(.05,.55,.8),nl=V(-1,0,0),nr=V(1,0,0))
    def rub(p,t,w):
        g=ss(1.9,2.2,t)*(1-ss(3.3,3.6,t));z=.05*sin(t*2*pi*3.0)*g;p['hl']=p['hl']+V(0,.55*z,.8*z);p['hr']=p['hr']-V(0,.55*z,.8*z);br(1.)(p,t,2*w)
    C['warm_fire']=lp(4.,[(0,WF),(1.8,WF),(2.2,RB),(3.3,RB),(3.7,WF),(4.,WF)],rub)
    # broom : the stick goes from the right (upper) hand to the left (lower) hand
    def sw(p,t,w):
        u=sin(w);d=cos(w);T_=V(.30*u-.02,1.22,.18+.03*d);B_=V(.62*u,.0+.05*max(0,-d),.72-.10*abs(u));a=nz(B_-T_);p['hr']=T_-a*.02+V(-.03,0,-.05);p['hl']=T_+a*.42+V(.03,0,-.05);p['fr']=nz(np.cross(V(1,0,0),a)*.2+V(.9,-.1,.4));p['nr']=nz(V(0,-.3,1));p['fl']=V(-.9,-.1,.4);p['nl']=nz(V(0,.2,1));p['prot']=p['prot']+V(0,14*u,0);p['spine']=p['spine']+V(2*d,20*sin(w-.25),-5*u);p['pel']=p['pel']+V(.05*u,.012*d,0);p['head']=p['head']+V(0,-8*u,0)
    C['sweep']=lp(1.7,dict(al=V(.15,AH,.08),ar=V(-.15,AH,-.10),pel=V(0,-.06,0),prot=V(6,0,0),spine=V(16,0,0),head=V(12,0,0),hsl=0.,hsr=0.,fistl=.85,fistr=.85,el=V(.8,-.8,-.3),er=V(-1,-.3,-.3)),sw,broom='upper end near hand_r, passes through hand_l')
    H0=dict(al=V(.14,AH,.10),ar=V(-.15,AH,-.10),tr=V(0,-24,0),pel=V(0,-.07,0),prot=V(6,-6,0),spine=V(20,-10,0),head=V(10,6,0),hsl=0.,hl=V(.14,.97,.42),fl=V(-.6,-.2,.8),nl=V(-.1,-1,0),el=V(1,-.3,-.4),fistl=.5,hsr=0.,hr=V(-.17,1.02,.42),er=V(-1,-.6,-.3),fr=V(.25,-.25,.9),nr=V(1,0,-.2),fistr=.9)
    C['hammer']=lp(1.05,[(0,H0),(.30,dict(hr=V(-.27,1.50,.22),fr=V(.05,.95,.1),spine=V(8,-20,-4),prot=V(3,-10,0),er=V(-1,-.4,-.5),cr=V(10,-8))),(.42,dict(hr=V(-.27,1.52,.20))),(.53,dict(hr=V(-.15,.985,.45),fr=V(.25,-.35,.9),spine=V(24,-4,0),prot=V(7,-2,0),cr=V(0,10))),(.62,dict(hr=V(-.16,1.05,.43),fr=V(.25,-.1,.9),spine=V(21,-8,0))),(1.05,H0)],None,hit_time=.53,table=.93)
    W0=L_(al=V(.17,AH,.02),ar=V(-.17,AH,.0),tl=V(0,16,0),pel=V(0,-.04,-.01),prot=V(4,0,0),spine=V(2,0,0),head=V(-4,0,0),hsl=0.,hl=V(.27,.86,.17),fl=V(0,-1,.1),nl=V(0,0,-1),el=V(.5,.2,-1),fistl=1.)
    W1=L_(pel=V(0,-.09,-.01),prot=V(-4,0,0),spine=V(-6,0,0),head=V(-4,0,0),hl=V(.27,1.36,.22),fl=V(0,.3,-1),nl=V(0,1,.2),el=V(.35,-1,.35))
    W1b={**W1,**L_(hl=V(.27,1.40,.20),fl=V(0,1,-.2),nl=V(0,.2,1),pel=V(0,-.13,-.01),el=V(.4,-1,.25))};W2=L_(pel=V(0,.0,.0),prot=V(2,0,0),spine=V(-2,0,0),head=V(2,0,0),hl=V(.30,1.95,.03),fl=V(0,1,-.1),nl=V(0,.1,1),el=V(1,-.4,.2),cl=V(24,0))
    C['lift_weight']=lp(3.0,[(0,W0),(.25,{**W0,'pel':V(0,-.08,0)}),(.75,W1),(1.0,W1b),(1.45,W2),(1.75,W2),(2.15,W1b),(2.35,W1),(2.8,W0),(3.0,W0)],lambda p,t,w:p.update(hl=p['hl']+V(0,.004*sin(t*40)*ss(.9,1.4,t)*(1-ss(1.7,2.1,t)),0)),bar='axis x through both hands, 0.09 m further along the fingers')
    def pu(h,sp=0):return L_(pel=V(0,-.80+h*.62,-.02),prot=V(88-h*28,0,0),spine=V(-2,0,0),head=V(-14+sp,0,0),hsl=0.,hl=V(.27,.035,.44),fl=V(-.06,0,1),nl=V(0,-1,0),el=V(.75,.5,-1),relax=.15,al=V(.07,.19,-.88),tl=V(84,4,0),toel=-52.,kl=V(0,-1,.4),fistl=.05,cl=V(0,10))
    C['push_up']=lp(1.25,[(0,pu(.52)),(.50,pu(.12,-6)),(.60,pu(.12,-6)),(1.02,pu(.52)),(1.25,pu(.52))],None)
    BS=dict(gb:=dict(hsl=0.,hsr=0.),al=V(.13,AH,.05),ar=V(-.12,AH,.10),pel=V(0,-.03,0),prot=V(3,-6,0),spine=V(8,0,0),head=V(-8,4,0),hl=V(.12,1.12,.34),hr=V(-.12,1.12,.34),fl=V(-.1,.3,1),fr=V(.1,.3,1),nl=V(-1,-.1,0),nr=V(1,-.1,0),el=V(.8,-.8,-.3),er=V(-.8,-.8,-.3),fistl=.12,fistr=.12,relax=.7)
    C['basket_shoot']=make(1.15,[(0,BS),(.24,dict(pel=V(0,-.24,-.04),prot=V(14,-6,0),spine=V(18,0,0),head=V(-26,4,0),hl=V(.12,.96,.34),hr=V(-.12,.95,.33))),(.46,dict(pel=V(0,.04,0),prot=V(0,-8,0),spine=V(-4,-4,0),head=V(-18,10,0),hl=V(.06,1.83,.20),hr=V(-.12,1.80,.13),fl=V(-.4,1,.1),fr=V(.05,.6,-.8),nl=V(-1,-.1,.1),nr=V(0,.8,.6),er=V(-.6,-.6,.8),el=V(1,-.5,.3),al=V(.12,AH+.06,.04),ar=V(-.11,AH+.06,.08),tl=V(36,8,0),tr=V(36,-8,0),toel=-30.,toer=-30.)),
        (.58,dict(pel=V(0,.25,.03),asl=.9,asr=.9,legl=V(4,4,14,46,6),legr=V(6,4,18,46,6),toel=0.,toer=0.,hr=V(-.10,2.12,.30),fr=V(0,.8,.6),nr=V(0,-.5,.8),hl=V(.16,1.98,.18),cr=V(26,4),cl=V(14,0))),(.70,dict(pel=V(0,.26,.04),hr=V(-.09,2.13,.36),fr=V(0,-.35,1),nr=V(0,-1,-.3),hl=V(.26,1.86,.16))),(.88,dict(asl=0.,asr=0.,pel=V(0,-.10,.02),al=V(.13,AH,.07),ar=V(-.12,AH,.11),tl=V(4,8,0),tr=V(4,-8,0),prot=V(6,-4,0),spine=V(8,0,0),hr=V(-.12,1.92,.40),hl=V(.30,1.40,.24),fl=V(-.1,.2,1),cr=V(14,0),cl=V(0,0))),(1.15,{**STAND,'hsl':1.,'hsr':1.,'spine':V(4,0,0),'head':V(-12,0,0)})],False,None,fps=30,follow=dict(head=(4.,.8)),hit_time=.60)
    TB=.765;SIT=dict(pel=V(0,-.395,.0),prot=V(2,0,0),spine=V(12,0,0),al=V(.15,AH,.36),ar=V(-.16,AH,.28),tl=V(0,10,0),tr=V(6,-10,0),toer=-6.,kl=V(.2,.4,1),kr=V(-.2,.4,1))
    CD=dict(SIT,head=V(10,10,0),hsl=0.,hl=V(.10,TB+.20,.36),fl=V(-.45,.75,.35),nl=V(-.3,.2,-1),el=V(.9,-.8,0),fistl=.55,hsr=0.,hr=V(-.16,TB+.045,.40),fr=V(.5,-.05,.85),nr=V(0,-1,0),er=V(-1,-.4,-.3),fistr=.35)
    C['cards']=lp(4.4,[(0,CD),(1.0,CD),(1.45,dict(hr=V(.02,TB+.23,.40),fr=V(.4,.6,.5),nr=V(.5,-.3,-.7),fistr=.55,head=V(12,6,0))),(1.7,dict(hr=V(.0,TB+.24,.39))),(2.05,dict(hr=V(-.06,TB+.16,.58),fr=V(.2,-.1,1),nr=V(.1,-1,0),spine=V(18,4,0),head=V(2,0,0))),(2.2,dict(hr=V(-.06,TB+.045,.62),fistr=.1)),(2.45,dict(hr=V(-.06,TB+.05,.60),head=V(-10,-6,0))),(3.0,CD),(3.6,{**CD,'head':V(-8,-22,0)}),(4.4,CD)],br(1.),table=TB,seat=.47)
    AR=dict(al=V(.14,AH,.12),ar=V(-.14,AH,-.08),pel=V(0,-.03,.02),prot=V(4,0,0),spine=V(10,0,0),head=V(-6,0,0),arml=V(24,24,72,10,30,0),armr=V(20,24,80,10,30,0),fistl=.1,fistr=.1,relax=.7)
    C['argue']=lp(2.6,[(0,AR),(.22,dict(arml=V(40,42,58,-14,80,-14),armr=V(40,42,58,-14,80,-14),cl=V(18,0),cr=V(18,0),spine=V(4,8,0),head=V(-4,-4,8))),(.62,dict(arml=V(34,38,66,-12,80,-10),spine=V(6,6,0))),(.86,dict(armr=V(64,8,52,20,0,0),arml=V(8,18,54,10,0,0),fistr=.55,cl=V(0,0),cr=V(6,16),spine=V(18,14,0),pel=V(0,-.04,.07),head=V(-14,-12,0))),(1.0,dict(armr=V(56,8,74,20,0,0))),(1.14,dict(armr=V(68,8,46,20,0,0),spine=V(20,16,0))),(1.28,dict(armr=V(56,8,74,20,0,0))),(1.42,dict(armr=V(70,8,44,20,0,0),spine=V(20,16,0))),(1.8,dict(arml=V(66,30,60,0,20,-8),armr=V(10,20,60,10,0,0),fistr=.2,spine=V(8,-14,0),head=V(-6,18,-6),pel=V(0,-.03,.0),cl=V(10,8),cr=V(0,0))),(2.1,dict(arml=V(50,46,70,-10,40,-8))),(2.6,AR)],None,follow=dict(arm=(4.,.6),head=(5.,.7)))
    CE=dict(al=V(.14,AH,.03),ar=V(-.14,AH,-.03),pel=V(0,-.16,.0),spine=V(12,0,0),head=V(-14,0,0),arml=V(70,30,100,0,0,0),armr=V(78,30,96,0,0,0),fistl=1.,fistr=1.,cl=V(10,0),cr=V(10,0))
    C['cheer']=lp(.9,[(0,CE),(.20,dict(pel=V(0,.06,0),spine=V(-10,4,0),head=V(-14,0,0),arml=V(158,-22,22,0,0,0),armr=V(164,-20,16,0,0,0),al=V(.13,AH+.10,.02),ar=V(-.13,AH+.09,-.03),tl=V(40,8,0),tr=V(40,-8,0),toel=-10.,toer=-10.,cl=V(26,0),cr=V(26,0))),(.34,dict(pel=V(0,.13,0),arml=V(166,-22,10,0,0,0),armr=V(170,-20,8,0,0,0),al=V(.13,AH+.17,-.03),ar=V(-.13,AH+.16,-.07))),(.52,dict(pel=V(0,-.02,0),al=V(.14,AH,.03),ar=V(-.14,AH,-.03),tl=V(6,8,0),tr=V(6,-8,0),toel=0.,toer=0.,arml=V(140,-14,50,0,0,0),armr=V(146,-14,46,0,0,0),spine=V(0,0,0))),(.9,CE)],None,follow=dict(arm=(5.,.6)))
    PT=dict(STAND,hsr=0.,hr=V(-.22,1.44,.56),er=V(-.8,-1,0),fr=V(.02,.06,1),nr=V(.7,-.7,0),fistr=.9,spr=1.,cr=V(6,16),prot=V(2,10,0),spine=V(5,14,0),head=V(-4,-20,0),pel=V(0,-.02,.03))
    C['point']=make(1.2,[(0,STAND),(.12,dict(armr=V(30,22,100,16,0,0),spine=V(2,-8,0),cr=V(6,-8),fistr=.5)),(.30,PT),(.38,{**PT,'hr':V(-.215,1.45,.585)}),(.85,PT),(1.2,STAND)],False,None,fps=30,follow=dict(head=(4.,.8)),ground=True)
    WV=dict(STAND,hsr=0.,hr=V(-.36,1.70,.12),er=V(-.8,-1,-.1),fr=V(-.05,1,.02),nr=V(.1,0,1),cr=V(16,0),fistr=-.05,relax=.2,spine=V(-2,0,5),head=V(-4,-4,-6))
    def wv(p,t,w):s=sin(w);p['hr']=p['hr']+V(.085*s,-.02*abs(s),0);p['fr']=nz(V(.46*sin(w-.35),1,.02));p['spine']=p['spine']+V(0,2*s,-2*s);p['arml']=p['arml']+V(2*s,0,0,0,0,0);p['pel']=p['pel']+V(.006*s,0,0)
    C['wave']=lp(.6,WV,wv)
    def panic(q,f,w,st):
        for i,s in enumerate('lr'):q['arm'+s]=V(22,82,72,58,0,-10)+V(20*sin(w+pi*i),16*sin(w-1+pi*i),24*sin(w-.7+pi*i),16*sin(w-1.2+pi*i),0,14*sin(2*w+i))
        q['head']=q['head']+V(-8,26*sin(w*1.-.5)*.5+22,0);q['cl']=q['cl']+V(14,0);q['cr']=q['cr']+V(14,0);q['fistl']=q['fistr']=.05
    C['run_scared']=gclip(5.,.56,.30,[(.13,-14,58,70),(.36,18,104,74),(.60,56,96,26),(.82,46,48,-2)],lean=10,ppitch=5,y0=-.085,bob=.034,sway=.014,pyaw=10,proll=5,syaw=16,sroll=4,arm=(0,0,0,0,0),zoff=-.07,land=-8,off=50,wide=.085,extra=panic,follow=dict(arm=(5.,.6),head=(5.,.8)))
    def bat(q,f,w,st):q['armr']=V(6,24,98,14,0,0)+V(13*cos(w-.5),3*sin(w),9*cos(w-.9),0,0,0);q['fistr']=.95
    C['guard_run']=gclip(4.6,.68,.31,[(.13,-14,52,68),(.36,14,92,70),(.60,50,86,24),(.82,42,44,-4)],lean=12,ppitch=6,y0=-.062,bob=.030,sway=.014,pyaw=8,proll=4,syaw=13,sroll=3,arm=(0,36,7,80,20),zoff=-.06,land=-10,off=48,wide=.090,fist=.6,extra=bat,follow=dict(head=(5.,.8)))
    SL=dict(pel=V(0,-.785,-.02),prot=V(-90,0,0),spine=V(2,0,0),head=V(10,14,4),asl=1.,asr=1.,legl=V(2,7,4,24,14),legr=V(10,14,24,20,26),arml=V(14,14,22,8,0,4),hsr=0.,hr=V(-.02,.265,-.20),er=V(-1,.1,.1),fr=V(.8,.0,.45),nr=V(0,-1,0),fistl=.3,fistr=.15,cl=V(0,0),cr=V(0,6))
    def slp(p,t,w):
        b=max(-1,min(1,1.15*sin(w)));p['spine']=p['spine']+V(-1.6*b,0,0);p['hr']=p['hr']+V(0,.012*b,0);p['head']=p['head']+V(1.*b,0,0);p['cl']=p['cl']+V(1.5*b,0);p['cr']=p['cr']+V(1.5*b,0)
    C['sleep']=lp(4.2,SL,slp,ground=False,lying='on the back, root at mattress level, head towards -z')
    bh=.47
    def wr(t):u=ss(.75,1.25,t);return(.62*u,-bh*ss(.80,1.25,t),-.02*u,90*u)
    ED=dict(pel=V(0,-.395,-.06),prot=V(4,0,0),spine=V(26,0,0),head=V(8,0,0),asl=0.,asr=0.,al=V(.14,AH,.36),ar=V(-.14,AH,.30),tl=V(0,10,0),tr=V(0,-10,0),kl=V(.2,.4,1),kr=V(-.2,.4,1),hsl=0.,hsr=0.,hl=V(.27,.52,.10),hr=V(-.27,.52,.10),fl=V(.2,-.1,1),fr=V(-.2,-.1,1),nl=V(0,-1,0),nr=V(0,-1,0),el=V(.7,.2,-1),er=V(-.7,.2,-1),fistl=.3,fistr=.3)
    C['wake']=make(2.2,[(0,SL),(.18,dict(head=V(24,0,0))),(.58,dict(hsr=1.,armr=V(-30,22,26,0,0,0),arml=V(-34,22,26,0,0,0),pel=V(0,-.785,-.04),prot=V(-24,0,0),spine=V(34,0,0),head=V(6,0,0),legl=V(70,7,8,10,10),legr=V(76,8,26,10,14))),(.95,dict(prot=V(-10,0,0),spine=V(24,8,0),pel=V(0,-.62,-.10),legl=V(82,8,50,10,6),legr=V(80,8,60,10,6),arml=V(-14,20,30,0,0,0),armr=V(10,18,40,0,0,0))),(1.28,ED),(1.55,{**ED,'pel':V(0,-.36,.06),'prot':V(26,0,0),'spine':V(30,0,0),'head':V(-28,0,0)}),
        (1.85,dict(pel=V(0,-.10,.16),hsl=1.,hsr=1.,arml=V(20,14,30,8,0,0),armr=V(20,14,30,8,0,0),prot=V(16,0,0),spine=V(16,0,0),head=V(-14,0,0))),(2.2,{**STAND,'al':V(.115,AH,.24),'ar':V(-.115,AH,.18),'pel':V(0,-.012,.20)})],False,None,fps=30,follow=dict(head=(3.5,.8)),root=wr,bed_height=bh)
    hh=lambda x,y,z,f,n,e:dict(hl=V(x,y,z),fl=V(*f),nl=V(*n),el=V(*e))
    HU=lambda *a,**k:L_(hsl=0.,**hh(*a),**k)
    C['hood_up']=make(.95,[(0,STAND),(.11,HU(.40,1.24,.12,(.3,.4,.6),(-.9,.1,.3),(.9,-.5,-.6),cl=V(8,0))),(.24,{**HU(.13,1.55,-.10,(-.55,.35,-.75),(-.5,.2,.8),(.8,.5,.6)),**L_(fistl=.35,cl=V(20,-6)),'spine':V(-2,0,0),'head':V(14,0,0)}),(.34,L_(fistl=.85)),(.52,{**HU(.13,1.88,.04,(-.5,.35,-.75),(-.5,-.9,0),(1,.1,.5)),'head':V(20,0,0),'spine':V(6,0,0)}),(.64,{**HU(.13,1.77,.20,(-.35,.75,-.35),(-.7,0,-.8),(1,-.5,.3)),'head':V(24,0,0),'spine':V(8,0,0)}),(.74,L_(fistl=.4)),(.95,{**STAND,'head':V(8,0,0)})],False,None,fps=60,follow=dict(head=(5.,.75)),hood_time=.55,ground=True)
    SA=dict(STAND,prot=V(-1,0,0),spine=V(-5,0,0),head=V(2,0,0),hsr=0.,hr=V(-.21,1.655,.115),er=V(-1,.12,.0),fr=V(.72,.62,.10),nr=V(.35,-.45,-.80),fistr=-.05,relax=.0,cr=V(8,4),al=V(.07,AH,0),ar=V(-.07,AH,0),tl=V(0,16,0),tr=V(0,-16,0),pel=V(0,0,0),arml=V(0,4,6,4,0,0))
    C['salute']=make(1.3,[(0,STAND),(.12,dict(armr=V(30,40,80,20,0,0),spine=V(1,0,0),fistr=0.)),(.26,SA),(.32,{**SA,'hr':V(-.205,1.665,.12)}),(.92,SA),(1.02,{**SA,'hr':V(-.25,1.60,.24)}),(1.3,STAND)],False,None,fps=30,ground=True,follow=dict(head=(5.,.8)))
    RH=1.04;LR=dict(al=V(.12,AH,-.02),ar=V(-.17,AH+.02,-.20),tr=V(14,-20,0),toer=-14.,pel=V(.02,-.085,-.13),prot=V(16,0,-3),spine=V(34,0,2),head=V(-28,8,0),hsl=0.,hsr=0.,hl=V(-.03,RH+.07,.46),hr=V(.02,RH+.055,.50),fl=V(-.75,-.3,.6),fr=V(.7,-.35,.6),nl=V(-.2,-1,-.2),nr=V(.2,-1,-.2),el=V(1,-.6,-.2),er=V(-1,-.6,-.2),fistl=.35,fistr=.35,cl=V(12,12),cr=V(12,12))
    C['lean_rail']=lp(3.8,LR,both(br(.9),lambda p,t,w:p.update(head=p['head']+V(4*sin(w+2),20*sin(w),0),pel=p['pel']+V(.010*sin(w),0,0))),rail=[RH,.38])
    PR=dict(pel=V(0,-.42,.0),prot=V(4,0,0),spine=V(14,0,0),head=V(30,0,0),al=V(.10,.10,-.42),ar=V(-.10,.10,-.42),tl=V(72,4,0),tr=V(72,-4,0),toel=-46.,toer=-46.,kl=V(.05,-.3,1),kr=V(-.05,-.3,1),hsl=0.,hsr=0.,hl=V(.028,.93,.30),hr=V(-.028,.93,.30),fl=V(-.05,1,.35),fr=V(.05,1,.35),nl=V(-1,0,0),nr=V(1,0,0),el=V(.9,-.8,-.1),er=V(-.9,-.8,-.1),fistl=.0,fistr=.0,relax=.1)
    C['pray']=lp(4.,PR,br(.8))
    CO=dict(al=V(.10,AH,.02),ar=V(-.11,AH,-.05),pel=V(0,-.03,0),prot=V(3,0,0),spine=V(16,0,0),head=V(14,0,0),hsl=0.,hsr=0.,hl=V(.065,1.50,.27),hr=V(-.065,1.50,.27),fl=V(-.35,.85,-.35),fr=V(.35,.85,-.35),nl=V(-.75,.1,-.65),nr=V(.75,.1,-.65),el=V(.7,-1,0),er=V(-.7,-1,0),cl=V(20,16),cr=V(20,16),fistl=.35,fistr=.35)
    CR=dict(hl=V(.045,1.26,.31),hr=V(-.045,1.26,.31),fl=V(-.05,.7,.7),fr=V(.05,.7,.7),nl=V(-1,0,0),nr=V(1,0,0),fistl=.05,fistr=.05,spine=V(9,0,0),head=V(-2,16,0),cl=V(16,10),cr=V(16,10))
    def cold(p,t,w):
        g=ss(1.75,1.95,t)*(1-ss(3.0,3.2,t));z=.045*sin(t*2*pi*3.33)*g;p['hl']=p['hl']+V(0,.7*z,.7*z);p['hr']=p['hr']-V(0,.7*z,.7*z);s=.0025*sin(t*2*pi*10);p['spine']=p['spine']+V(-3*ss(.1,.6,t)*(1-ss(.65,.9,t))+3*ss(.7,1.0,t)*(1-ss(1.3,1.6,t)),0,0);p['pel']=p['pel']+V(s+.018*sin(w),0,0);l=max(0,sin(t*2*pi*1.6667))*g;p['tr']=p['tr']+V(-14*l,0,0)
    C['smoke_break']=lp(3.6,[(0,CO),(1.5,CO),(1.85,CR),(3.05,CR),(3.45,CO),(3.6,CO)],cold)
def add(C):
    combat(C);life(C)
