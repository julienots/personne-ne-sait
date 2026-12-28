"""moves.py : open-world move set (gait generator + keyed poses, see rig.py). Everything is authored on Ilan's proportions."""
from rig import *
from anims import lib,l1,l2,FPS,contact
pi=np.pi
def L_(**o):
    """mirror entries ..l to ..r when missing"""
    for a in('hl','el','fl','nl','al','kl'):
        if a in o and a[0]+'r' not in o:o[a[0]+'r']=np.asarray(o[a],float)*V(-1,1,1)
    for a in('cl','fistl','toel','arml','legl','hsl','asl'):
        b=a[:-1]+'r'
        if a in o and b not in o:o[b]=o[a]
    if 'tl' in o and 'tr' not in o:o['tr']=np.asarray(o['tl'],float)*V(1,-1,-1)
    return o
def at(c,ph):return unflat(c.Y[int(round(ph*(len(c.Y)-1)))])
def flip(q):
    """left/right mirrored pose"""
    o=dict(q)
    for a in('h','e','f','n','a','k'):o[a+'l'],o[a+'r']=q[a+'r']*V(-1,1,1),q[a+'l']*V(-1,1,1)
    for a in('c','fist','toe','arm','leg','hs','as'):o[a+'l'],o[a+'r']=q[a+'r'],q[a+'l']
    o['tl'],o['tr']=q['tr']*V(1,-1,-1),q['tl']*V(1,-1,-1)
    for a in('prot','spine','head'):o[a]=q[a]*V(1,-1,-1)
    o['pel']=q['pel']*V(-1,1,1);return o
def mirror(c,**meta):
    """mirrored clip (through the world rotations)"""
    M=np.diag([-1.,1,1]);sw=[IX[n[:-2]+('_r' if n.endswith('_l') else '_l')] if n[-2:] in('_l','_r') else i for i,n in enumerate(NAMES)]
    D=np.einsum('tnij,nkj->tnik',c.W,RQ);D=M@D[:,sw]@M;W=np.einsum('tnij,njk->tnik',D,RQ);o=Clip(W,c.pel*V(-1,1,1),c.loop,**{**c.meta,**meta});o.fps=getattr(c,'fps',30);return o
STAND={**DEF,**L_(al=V(.115,.104,.02),ar=V(-.115,.104,-.05),pel=V(0,-.012,0),spine=V(2,0,0))}
GL=(38,14,122,22,0,6);GR=(30,10,130,26,0,6)          # guard, left hand leads
FIGHT=dict(DEF,al=V(.125,.104,.17),ar=V(-.13,.112,-.21),tl=V(0,4,0),tr=V(8,-34,0),toer=-8.,kl=V(.05,0,1),kr=V(-.45,0,1),pel=V(-.005,-.085,-.01),prot=V(5,-24,0),spine=V(12,-12,0),head=V(-9,33,0),arml=V(*GL),armr=V(*GR),cl=V(6,8),cr=V(6,4),fistl=.95,fistr=.95,relax=.4)
def locomotion(C):
    hd=dict(head=(5.,.8))
    C['run']=gclip(6.,.65,.27,[(.13,-16,60,78),(.36,16,112,84),(.60,60,104,30),(.82,54,54,-2)],lean=18,ppitch=9,y0=-.068,bob=.036,sway=.010,pyaw=9,proll=4,syaw=17,sroll=3,arm=(-4,48,7,86,24),zoff=-.09,land=-9,off=52,wide=.070,fist=.62,clav=(2,10),nod=2.5,follow=hd)
    C['dash_run']=gclip(11.,.45,.215,[(.12,-24,56,86),(.34,16,120,92),(.60,72,112,34),(.82,66,56,6)],lean=56,ppitch=30,y0=-.125,bob=.036,sway=.006,pyaw=11,proll=4,syaw=13,sroll=3,arm=(-70,13,5,22,14),ab=16,zoff=-.16,land=6,off=58,wide=.060,fist=.25,clav=(0,6),nod=2.,head=.80,follow=dict(head=(6.,.8)))
    C['walk_fast']=gclip(1.7,.95,.58,[(.16,-6,44,48),(.42,16,62,34),(.70,30,36,-4),(.88,27,12,-16)],lean=3,ppitch=2,y0=-.022,bob=.018,inwalk=True,sway=.020,pyaw=6,proll=4,syaw=11,sroll=2.5,arm=(0,22,3,26,12),zoff=-.02,land=-20,off=46,wide=.082,fist=.35,nod=1.2,flatp=(.2,.52),clav=(1,5),follow=dict(head=(4.,.8)))
    C['walk_back']=gclip(-1.4,.95,.60,[(.20,24,34,-10),(.45,14,58,10),(.75,-10,50,30)],lean=-2,ppitch=0,y0=-.035,bob=.014,inwalk=True,sway=.024,pyaw=-5,proll=3,syaw=-7,sroll=2,arm=(4,-14,2,30,-8),zoff=-.04,land=22,off=-14,wide=.095,fist=.35,nod=1.,flatp=(.25,.7),head=.5,follow=dict(head=(4.,.8)),m_dir=[0,1])
    def side(d):
        def ex(q,f,w,st):
            q['prot']=q['prot']+V(0,d*16,-d*4);q['spine']=q['spine']+V(4,-d*10,-d*3);q['head']=q['head']+V(-3,-d*6,d*5);q['al'][2]+=.07 if d>0 else -.05;q['ar'][2]+=-.07 if d>0 else .05
            if d<0:q['al'][2],q['ar'][2]=q['al'][2],q['ar'][2]
        return ex
    for n,d in(('strafe_l',1),('strafe_r',-1)):
        C[n]=gclip(2.4,.44,.48,.095,dirv=(d,0),lean=7,ppitch=4,y0=-.075,bob=.022,sway=.0,pyaw=0,proll=0,syaw=3,sroll=0,arm=(6,12,8,62,10),ab=16,land=6,off=30,wide=.165,fist=.45,nod=1.5,extra=side(d),follow=dict(head=(5.,.8)),m_dir=[d,0])
        C[n].meta['foot_speed_mps']=2.4
    def bounce(p,t,w):
        b=sin(2*w);p['pel']=p['pel']+V(.014*sin(w),.017*b,.010*cos(w));p['spine']=p['spine']+V(-1.5*b,2*sin(w),1.2*sin(w));p['head']=p['head']+V(1.*b,-2*sin(w),0)
        for s,g in(('l',0),('r',.7)):p['arm'+s]=p['arm'+s]+V(3.5*sin(2*w-1.1-g),1.5*sin(w-g),-5*sin(2*w-1.3-g),0,0,0)
        up=max(0,b);p['tl']=p['tl']+V(5*up,0,0);p['al']=p['al']+V(0,.010*up,0);p['toel']=-5*up;p['tr']=p['tr']+V(7*up,0,0);p['ar']=p['ar']+V(0,.016*up,0);p['toer']-=7*up
    C['fight_idle']=make(1.1,[(0,FIGHT)],True,bounce,fps=30,ground=True)
    def guard(q,f,w,st):
        q['arml']=V(*GL)+V(4*sin(2*w-.8),0,-5*sin(2*w-1),0,0,0);q['armr']=V(*GR)+V(4*sin(2*w-1.4),0,-5*sin(2*w-1.6),0,0,0);q['prot']=q['prot']+V(0,-20,0);q['spine']=V(12,-12,0)+q['spine']*V(.3,.3,.5);q['head']=V(-9,31,0);q['fistl']=q['fistr']=.95
        q['al'][2]+=.10;q['ar'][2]-=.10;q['tr'][1]=-26;q['cl']=V(6,8);q['cr']=V(6,4)
    C['fight_walk']=gclip(1.7,.70,.60,[(.22,2,62,34),(.52,32,82,14),(.82,36,52,-2)],lean=8,ppitch=5,y0=-.085,bob=.014,sway=.014,pyaw=3,proll=2,syaw=2,sroll=1,arm=(0,0,0,0,0),zoff=0,land=-4,off=30,wide=.115,extra=guard,follow=dict(arm=(4.,.7),head=(5.,.8)))
    run=C['run'];r0=at(run,0.);r5=at(run,.5)
    # start : fall forward, right leg pushes, left knee drives, lands on the left foot of `run` (phase 0)
    rz=lambda t:(0,0,1.05*(t/.35)**2,0)
    def st(p,t,w):lock(p,'r',V(-.09,.104,-.10),-6,rz(t),1-ss(.20,.26,t),pitch=58*ss(.09,.21,t))
    C['run_start']=make(.35,[(0,{**STAND,'spine':V(6,0,0),'pel':V(0,-.03,.01)}),(.07,dict(pel=V(0,-.13,.06),prot=V(16,8,0),spine=V(16,10,0),head=V(-14,-14,0),arml=V(34,14,70,20,0,4),armr=V(-46,16,50,8,0,4),al=V(.09,.13,-.06),fistl=.6,fistr=.6)),
        (.19,dict(pel=V(0,-.085,.02),prot=V(20,12,4),spine=V(20,16,-6),head=V(-26,-26,2),arml=V(-46,16,64,8,0,4),armr=V(46,8,98,28,0,4),asl=1.,legl=V(84,3,98,-4,2),legr=V(-20,3,12,40,2),asr=.0)),(.35,{**r0,'legl':V(40,3,34,0,2)})],False,st,fps=60,root=rz,ends_phase=0.,ground=True)
    # brake : heels dig in, trunk swings back then forward
    sz=lambda t:(0,0,1.05*(1-(1-min(1,t/.36))**2.2),0)
    C['run_stop']=make(.45,[(0,r0),(.09,dict(pel=V(0,-.17,-.13),prot=V(-10,-10,0),spine=V(2,-16,0),head=V(4,22,0),al=ankle(.12,.44,-22),tl=V(-22,8,0),toel=0.,ar=V(-.13,.15,.08),tr=V(18,-16,0),toer=-16.,arml=V(30,44,46,6,0,0),armr=V(-10,56,48,0,0,0),fistl=.1,fistr=.1,cl=V(10,0),cr=V(10,0))),
        (.21,dict(pel=V(0,-.20,-.07),prot=V(2,-14,0),spine=V(14,-14,0),head=V(-8,24,0),al=ankle(.12,.33,-8),tl=V(-8,8,0),ar=V(-.13,.112,-.08),tr=V(8,-18,0),toer=-8.,arml=V(38,30,40,12,0,0),armr=V(24,34,46,8,0,0))),
        (.34,dict(pel=V(0,-.075,.02),prot=V(3,-6,0),spine=V(8,-6,0),head=V(-4,10,0),al=ankle(.12,.21,0),tl=V(0,8,0),ar=V(-.115,.104,-.06),tr=V(0,-12,0),toer=0.,arml=V(12,14,28,8,0,0),armr=V(8,16,30,8,0,0))),(.45,{**STAND,'al':V(.115,.104,.04)})],False,None,fps=60,follow=dict(arm=(4.5,.6),head=(5.,.8)),root=sz,ground=True)
    # half turn over the right foot, to the left
    def tr(t):
        a=180*ss(.07,.34,t);z=.50*(1-(1-min(1,t/.17))**2)-(0 if t<.17 else 6.*(t-.17)**2*1.5);return(0,0,z,a)
    RP=V(-.12,.104,.62)
    def tm(p,t,w):lock(p,'r',RP,-28+208*ss(.12,.34,t),tr(t),ss(.0,.05,t)*(1-ss(.34,.41,t)),pitch=52*ss(.27,.37,t))
    C['turn_180']=make(.45,[(0,r5),(.08,dict(pel=V(-.03,-.15,-.08),prot=V(-6,6,6),spine=V(6,10,4),head=V(0,16,0),al=V(.16,.20,-.16),tl=V(30,10,0),arml=V(30,40,50,0,0,0),armr=V(20,50,40,0,0,0),fistl=.2,fistr=.3)),
        (.20,dict(pel=V(-.02,-.22,.0),prot=V(14,10,-12),spine=V(22,28,-8),head=V(-20,30,6),asl=1.,legl=V(44,12,82,0,10),arml=V(-30,40,60,8,0,0),armr=V(44,20,80,30,0,0))),
        (.33,dict(pel=V(0,-.13,.06),prot=V(22,4,-3),spine=V(20,10,-6),head=V(-26,-6,2),legl=V(76,4,84,-4,2),arml=V(-44,14,66,8,0,0),armr=V(46,8,96,28,0,0),fistl=.6,fistr=.6)),(.45,{**r0,'legl':V(40,3,34,0,2)})],False,tm,fps=60,follow=dict(head=(6.,.8)),root=tr,ends_phase=0.,ground=True)
def air(C):
    UP=dict(pel=V(0,0,0),prot=V(2,4,0),spine=V(-8,4,0),head=V(-6,-8,0),asl=1.,asr=1.,legl=V(62,5,78,24,6),legr=V(-10,5,30,46,4),arml=V(-26,58,40,4,0,-6),armr=V(40,40,62,10,0,-6),cl=V(12,-4),cr=V(14,-6),fistl=.15,fistr=.15,relax=.6)
    C['jump_up']=make(.35,[(0,L_(al=V(.11,.104,.0),pel=V(0,-.24,-.05),prot=V(18,0,0),spine=V(24,0,0),head=V(-22,0,0),arml=V(-52,16,24,6,0,0),fistl=.4,asl=0.,legl=V(46,4,80,-6,4),toel=0.)),
        (.065,L_(pel=V(0,.0,.02),prot=V(6,0,0),spine=V(-6,0,0),head=V(-10,0,0),al=V(.10,.20,-.05),tl=V(52,6,0),toel=-30.,arml=V(70,18,40,10,0,0),legl=V(-6,3,6,52,4),asl=.6)),
        (.19,{**UP,'spine':V(-15,6,0),'arml':V(36,66,34,6,0,-8),'armr':V(92,24,44,6,0,-8),'legl':V(74,5,92,20,6),'legr':V(-20,4,16,54,4),'toel':-10.,'toer':-20.}),(.35,{**UP,'toel':0.,'toer':0.})],False,None,fps=60,follow=dict(arm=(5.,.65)))
    def flo(a=1.,b=1.):
        def m(p,t,w):
            p['spine']=p['spine']+V(2*b*sin(w),1.5*b*sin(w+.6),0);p['head']=p['head']+V(-1.5*b*sin(w-.6),0,0);p['pel']=p['pel']+V(0,.006*b*sin(w),0)
            for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+a*V(5*sin(w+.9*i),7*sin(w-.5+.9*i),6*sin(w-1.3+.9*i),0,0,6*sin(w-1.9+.9*i));p['leg'+s]=p['leg'+s]+a*V(3.5*sin(w-.8+2*i),0,6*sin(w-1.5+2*i),3*sin(w-2),0)
        return m
    C['air_up']=make(1.,[(0,UP)],True,flo(.6,.7))
    DN=dict(prot=V(7,-4,0),spine=V(10,-3,0),head=V(6,6,0),asl=1.,asr=1.,legl=V(34,8,44,8,8),legr=V(8,9,38,20,8),arml=V(8,82,34,-6,0,-10),armr=V(-4,88,30,-6,0,-10),cl=V(16,-6),cr=V(16,-6),fistl=.0,fistr=.0,relax=.4)
    C['air_down']=make(.7,[(0,DN)],True,flo(1.9,1.))
    a0={**UP};TK=dict(asl=1.,asr=1.,legl=V(108,4,128,18,6),legr=V(100,4,128,18,6),arml=V(48,16,104,36,0,10),armr=V(48,16,104,36,0,10),fistl=.7,fistr=.7)
    C['double_jump']=make(.5,[(0,{**UP,'legl':V(20,5,40,20,6),'legr':V(10,5,40,20,6),'arml':V(10,80,20,0,0,0),'armr':V(-20,80,30,0,0,0),'prot':V(4,-14,0),'spine':V(4,-22,0)}),(.12,{**TK,'prot':V(26,70,-10),'spine':V(30,22,0),'head':V(4,26,0)}),
        (.32,{**TK,'legl':V(92,4,112,22,6),'legr':V(66,4,104,30,6),'prot':V(14,292,-8),'spine':V(14,16,0),'head':V(-4,18,0)}),(.5,{**UP,'prot':V(2,364,0)})],False,None,fps=60,follow=dict(arm=(6.,.6),head=(6.,.7)))
    CH=L_(al=V(.17,.104,.03),ar=V(-.16,.104,-.10),kl=V(.45,0,1),tl=V(0,20,0),pel=V(0,-.40,-.07),prot=V(26,0,0),spine=V(26,0,0),head=V(-40,0,0),arml=V(-38,24,40,4,0,0),fistl=1.,cl=V(4,-10),relax=.3)
    def trem(p,t,w):
        z=.0035*sin(9*w)+.0025*sin(16*w+1);g=.010*sin(w);p['pel']=p['pel']+V(z,g-.004+.002*sin(13*w),0);p['spine']=p['spine']+V(1.4*sin(w+.6)+.5*sin(12*w),.5*sin(9*w),0);p['head']=p['head']+V(.6*sin(11*w),0,0)
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(1.2*sin(10*w+i*2)+2*sin(w-.5),1.1*sin(14*w+i),1.5*sin(12*w+i),0,0,0)
    C['charge']=make(1.,[(0,CH)],True,trem,fps=60,ground=True)
    SU=dict(prot=V(6,-10,0),spine=V(-10,-12,4),head=V(-24,14,0),asl=1.,asr=1.,legl=V(20,2,46,44,4),legr=V(-5,2,6,58,3),armr=V(172,-9,6,0,0,0),arml=V(-16,15,16,6,0,4),cr=V(26,0),cl=V(-4,-8),fistr=1.,fistl=.85,relax=.2)
    def fl2(p,t,w):
        p['spine']=p['spine']+V(1.5*sin(w),1.5*sin(w+1),1.2*sin(2*w));p['legl']=p['legl']+V(4*sin(w-.7),0,7*sin(w-1.3),4*sin(w-2),0);p['legr']=p['legr']+V(3*sin(w+2),0,5*sin(w+1.4),4*sin(w+.7),0);p['arml']=p['arml']+V(4*sin(2*w-1),3*sin(w),4*sin(2*w-1.6),0,0,0);p['armr']=p['armr']+V(1.5*sin(2*w),1.5*sin(w),1,0,0,0);p['prot']=p['prot']+V(0,2*sin(w),1.2*sin(w))
    C['super_up']=make(.8,[(0,SU)],True,fl2)
    GLI=L_(prot=V(74,0,0),spine=V(-10,0,0),head=V(-50,0,0),asl=1.,legl=V(-10,9,14,52,6),legr=V(-4,9,20,50,6),arml=V(-6,94,6,-4,0,-8),cl=V(10,-10),fistl=-.05,relax=.1)
    def gl(p,t,w):
        r=5*sin(w);p['prot']=p['prot']+V(2.5*sin(2*w),1.5*sin(w-.6),r);p['spine']=p['spine']+V(2.5*sin(2*w-.8),0,2.5*sin(w-.7));p['head']=p['head']+V(-2*sin(2*w),0,-.6*r);p['pel']=p['pel']+V(.012*sin(w),.018*sin(2*w-.5),0)
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(5*sin(2*w-1.1)+3*sin(5*w+i),5*sin(w+pi*i),4*sin(2*w-1.8),0,0,7*sin(3*w+i));p['leg'+s]=p['leg'+s]+V(5*sin(2*w-1.8+i*1.4),1.5*sin(w),7*sin(2*w-2.4+i*1.4),0,0)
    C['glide']=make(2.4,[(0,GLI)],True,gl)
    DI=L_(prot=V(154,0,0),spine=V(-8,0,0),head=V(-30,0,0),asl=1.,legl=V(-4,2,8,58,3),legr=V(4,2,14,56,3),arml=V(-22,14,10,10,0,0),cl=V(-6,-14),fistl=.1,relax=.4)
    def dv(p,t,w):
        p['prot']=p['prot']+V(1.5*sin(2*w),0,2*sin(w))
        for i,s in enumerate('lr'):p['arm'+s]=p['arm'+s]+V(2.5*sin(3*w+i),2.5*sin(2*w+i*2),3*sin(3*w-.8+i),0,0,4*sin(4*w+i));p['leg'+s]=p['leg'+s]+V(3*sin(2*w+i*2.4),0,5*sin(2*w-.7+i*2.4),0,0)
    C['dive']=make(1.,[(0,DI)],True,dv)
    # landings : frame 0 = the feet touch the ground
    T0=L_(al=V(.125,.13,.03),ar=V(-.125,.12,-.06),tl=V(22,8,0),toel=-18.,pel=V(0,-.03,0),prot=V(4,0,0),spine=V(4,0,0),head=V(8,0,0),arml=V(14,62,34,0,0,-6),cl=V(12,0),fistl=.1)
    def T1(d,sp=14):return L_(al=V(.125,.104,.03),ar=V(-.125,.104,-.06),tl=V(0,10,0),toel=0.,kl=V(.22,0,1),pel=V(0,-d,-.03),prot=V(sp*.6,0,0),spine=V(sp,0,0),head=V(-sp*.7,0,0),arml=V(20,30,52,10,0,4),cl=V(-4,0),fistl=.25)
    C['land_soft']=make(.3,[(0,T0),(.075,T1(.20,20)),(.14,T1(.17,16)),(.3,STAND)],False,None,fps=60,follow=dict(arm=(5.,.6),head=(6.,.7)),ground=True)
    r5=at(C['run'],.5);r3=at(C['run'],.30)
    C['land_run']=make(.3,[(0,{**T0,'al':V(.09,.12,.16),'tl':V(10,6,0),'toel':-8.,'legr':V(-4,4,60,20,4),'asr':1.,'prot':V(8,0,0)}),(.07,dict(al=V(.09,.104,-.04),tl=V(0,6,0),toel=0.,pel=V(0,-.24,-.04),prot=V(18,6,0),spine=V(20,6,0),head=V(-22,-8,0),legr=V(18,4,96,20,4),arml=V(30,26,74,16,0,0),armr=V(-30,30,60,10,0,0),fistl=.5,fistr=.5)),
        (.18,dict(al=ankle(.08,-.42,40),tl=V(40,6,0),toel=-30.,pel=V(0,-.09,.02),prot=V(14,-4,-3),spine=V(18,-10,2),head=V(-22,10,0),legr=V(70,3,96,4,2),arml=V(42,8,96,28,0,0),armr=V(-46,14,64,10,0,0))),(.3,{**r5,'legr':V(40,3,34,0,2)})],False,None,fps=60,follow=dict(head=(6.,.7)),ends_phase=.5,ground=True)
    HERO=dict(al=V(.21,.104,.16),tl=V(0,18,0),kl=V(.5,.1,1),ar=V(-.15,.21,-.30),tr=V(62,-10,0),toer=-52.,kr=V(-.35,-.3,1),pel=V(.01,-.545,-.05),prot=V(26,-6,-3),spine=V(34,-10,-4),head=V(4,6,2),
        hsr=0.,hr=V(-.15,.115,.40),er=V(-1,.2,-.35),fr=V(.05,-1,.10),nr=V(1,0,.1),fistr=1.,cr=V(-4,14),arml=V(-46,58,26,0,0,0),fistl=.5,cl=V(8,-10),relax=.3)
    HR={**HERO,'head':V(-34,10,0),'spine':V(30,-8,-3)}
    MID=L_(al=V(.17,.104,.12),ar=V(-.14,.104,-.12),tl=V(0,14,0),tr=V(0,-14,0),kl=V(.3,0,1),pel=V(0,-.22,-.02),prot=V(12,-4,0),spine=V(18,-4,0),head=V(-18,6,0),arml=V(4,24,34,6,0,0),hsr=1.,toer=0.)
    C['land_hard']=make(.8,[(0,{**T0,'armr':V(60,40,60,0,0,0),'hsr':.4,'hr':V(-.2,.9,.4)}),(.075,HERO),(.13,{**HERO,'pel':V(.01,-.565,-.045)}),(.40,HR),(.62,MID),(.8,STAND)],False,None,fps=60,follow=dict(head=(4.,.7),body=(6.,.8)),hit_time=.075,ground=True)
    SF=dict(prot=V(22,-20,0),spine=V(-6,-30,4),head=V(18,40,0),asl=1.,asr=1.,legl=V(74,8,96,16,10),legr=V(26,8,104,30,8),armr=V(158,14,78,-10,0,0),arml=V(58,26,30,10,0,-10),cr=V(24,-14),cl=V(6,6),fistr=1.,fistl=.2,relax=.3)
    C['slam_fall']=make(.6,[(0,SF)],True,flo(.7,.6))
    HB={**HERO,'pel':V(.02,-.575,.0),'prot':V(34,8,-4),'spine':V(40,18,-6),'head':V(-10,-16,0),'hr':V(-.10,.105,.46),'arml':V(-58,48,30,0,0,0),'al':V(.23,.104,.20)}
    C['slam_hit']=make(.9,[(0,{**HB,'pel':V(.01,-.48,-.02),'hr':V(-.13,.20,.42),'spine':V(20,-4,0)}),(.05,HB),(.12,{**HB,'pel':V(.02,-.590,.0),'spine':V(42,18,-6)}),(.46,{**HR,'hr':V(-.12,.115,.42),'pel':V(.01,-.555,-.02)}),(.70,MID),(.9,STAND)],False,None,fps=60,follow=dict(head=(4.,.7),body=(7.,.75)),hit_time=.05,ground=True)
WZ=.38
def walls(C):
    TB=.182;palm=dict(relax=.25)
    def climb(dx,dy,v,T,duty=.62,look=-24,hy=1.52,fy=.40,hw=.235,fw=.17,fps=30):
        n=int(round(T*fps));L=v*T*duty;Y=[]
        def tr(f,c,base,lift,out):
            """contact travels against the motion ; returns offset along the motion, distance from the wall, contact flag"""
            f=(f-c)%1.
            if f<duty:return L*(.5-f/duty),0.,0.
            u=(f-duty)/(1-duty);e=ss(.08,.94,u);return L*(e-.5),out*sin(pi*u)**1.2,u
        for i in range(n+1):
            f=i/n;w=2*pi*f;q=dict(DEF);q['relax']=.25
            for s,sg,ch,cf in(('l',1,0.,.56),('r',-1,.5,.06)):
                a,o,u=tr(f,ch,0,0,.13);q['h'+s]=V(sg*hw+dx*a,hy+dy*a+(.05*sg*(1 if dx else 0)),WZ-.045-o);q['hs'+s]=0.;q['e'+s]=V(sg*1.,-.75,-.35);pu=sin(pi*u)
                q['f'+s]=V(-sg*.10,1,-.10+.30*pu*0-.35*pu);q['n'+s]=V(0,.12+.2*pu,1);q['fist'+s]=.18+.25*pu
                b,o,u=tr(f,cf,0,0,.10);pt=-28+46*sin(pi*u);q['a'+s]=V(sg*fw+dx*b,fy+dy*b,WZ-TB-.01-o);q['t'+s]=V(pt,sg*24,0);q['toe'+s]=18.*(1-sin(pi*u));q['k'+s]=V(sg*.85,.35,.55)
            m=sin(w+.5);q['pel']=V(-.030*m*(1 if dy else .3)+dx*.02*cos(2*w),-.13+.022*cos(2*w-.6),-.075);q['prot']=V(15,-9*m,10*m);q['spine']=V(-8,-10*sin(w+.9),6*sin(w+.9));q['head']=V(look,-dx*0+dx*26+8*sin(w+1.4),-5*m)
            q['cl']=V(12+14*cos(w-.1),4);q['cr']=V(12-14*cos(w-.1),4);Y.append(flat(q))
        Y=np.array(Y);Y[-1]=Y[0];c=bake(Y.copy(),fps,True,None,K,None,None,wall=WZ,foot_speed_mps=v,contact_l=.56,wall_z=WZ,dir=[dx,dy]);c.Y=Y;return c
    C['climb_up']=climb(0,1,1.6,.8);C['climb_down']=climb(0,-1,1.4,.8,look=22);C['climb_l']=climb(1,0,1.1,.8,look=-8);C['climb_r']=climb(-1,0,1.1,.8,look=-8)
    I=at(C['climb_up'],.30);HOLD={**I,'hl':V(.23,1.72,WZ-.045),'hr':V(-.27,1.50,WZ-.045),'al':V(.20,.24,WZ-TB-.01),'ar':V(-.17,.46,WZ-TB-.01),'tl':V(-24,26,0),'tr':V(-30,-24,0),'toel':18.,'toer':18.,'pel':V(.01,-.10,-.07),'prot':V(9,0,2),'spine':V(-4,0,-3),'head':V(-14,0,0),'fl':V(-.08,1,-.06),'fr':V(.1,1,-.06),'nl':V(0,.1,1),'nr':V(0,.1,1),'fistl':.2,'fistr':.2,'cl':V(16,4),'cr':V(8,4)}
    def hb(p,t,w):p['pel']=p['pel']+V(.016*sin(w),.007*sin(2*w),-.008*cos(2*w));p['spine']=p['spine']+V(-2*sin(2*w-.5),2*sin(w),1.5*sin(w));p['head']=p['head']+V(-6*sin(w-.4),24*sin(w),3*sin(w))
    C['climb_idle']=make(3.2,[(0,HOLD)],True,hb,wall=WZ,wall_z=WZ)
    # leap : root goes up 2.2 m, free of the wall between .13 and .40 s
    H=2.2;jy=lambda t:H*(ss(.12,.62,t)*.0+(0 if t<.12 else 1-(1-min(1,(t-.12)/.36))**2.4))
    LP=dict(asl=1.,asr=1.,hsl=1.,hsr=1.,legl=V(14,8,22,48,10),legr=V(-6,6,8,56,6),arml=V(166,-10,14,0,0,-10),armr=V(150,-14,24,0,0,-10),pel=V(0,.02,-.14),prot=V(-4,0,0),spine=V(-12,0,0),head=V(-22,0,0),cl=V(26,0),cr=V(22,0),fistl=0.,fistr=0.)
    C['climb_jump']=make(.55,[(0,HOLD),(.11,{**HOLD,'pel':V(0,-.27,-.10),'prot':V(16,0,0),'spine':V(8,0,0),'head':V(-34,0,0)}),(.19,{**HOLD,'pel':V(0,.07,-.10),'prot':V(2,0,0),'spine':V(-8,0,0),'head':V(-28,0,0),'arml':LP['arml'],'armr':LP['armr'],'hsl':.8,'hsr':.8,'legl':LP['legl'],'legr':LP['legr'],'asl':.7,'asr':.7,'tl':V(40,10,0),'tr':V(40,-10,0)}),(.32,LP),
        (.44,{**HOLD,'pel':V(0,-.03,-.10),'hl':V(.23,1.90,WZ-.045),'hr':V(-.25,1.86,WZ-.045),'al':V(.17,.20,WZ-TB-.10),'ar':V(-.17,.30,WZ-TB-.10)}),(.55,HOLD)],False,None,fps=60,follow=dict(head=(6.,.8)),root=lambda t:(0,jy(t),0,0),wall=WZ,wall_z=WZ,free=[.13,.42])
    LY=1.98
    LE=L_(hsl=0.,hl=V(.25,LY+.012,WZ-.035),fl=V(-.05,.10,1),nl=V(0,-1,.15),el=V(.6,-1,-.2),fistl=.12,cl=V(24,0),pel=V(0,.03,.02),prot=V(6,0,0),spine=V(-6,0,0),head=V(-16,0,0),al=V(.12,.30,WZ-TB-.01),ar=V(-.12,.16,WZ-TB-.01),tl=V(-30,8,0),toel=20.,kl=V(.35,.1,1),relax=.2)
    def lg(p,t,w):d=V(.018*sin(w),.006*sin(2*w),.004*sin(w));p['pel']=p['pel']+d;p['prot']=p['prot']+V(1.5*sin(2*w),0,2.2*sin(w));p['spine']=p['spine']+V(1.5*sin(2*w-.7),0,-2.5*sin(w-.4));p['head']=p['head']+V(3*sin(w+.5),14*sin(w-.3),0)
    BX=lambda y,d=.9:[-.9,0,WZ,.9,y,WZ+d]
    C['ledge_idle']=make(2.8,[(0,LE)],True,lg,wall=WZ,wall_z=WZ,ledge_y=LY,ledge=BX(LY))
    MY=1.35;MD=.74
    def mr(t):return(0,MY*(.80*ss(.03,.30,t)+.20*ss(.22,.46,t)),MD*(.30*ss(.10,.34,t)+.70*ss(.26,.56,t)),0)
    def mm(p,t,w):
        r=np.array(mr(t));a=1-ss(.34,.44,t);b=1-ss(.24,.32,t)
        for s,sg,g in(('l',1,a),('r',-1,b)):
            wp=V(sg*.27,MY+.035,WZ+.10)-r[:3];p['h'+s]=wp;p['hs'+s]=1-g;p['f'+s]=V(-sg*.35,-.05,1);p['n'+s]=V(0,-1,-.05);p['e'+s]=V(sg*.8,.35,-1)
        lock(p,'r',V(-.13,MY+.104,WZ+.30),-8,mr(t),ss(.17,.27,t));lock(p,'l',V(.11,MY+.104,WZ+.40),8,mr(t),ss(.36,.46,t))
    C['mantle']=make(.65,[(0,dict(pel=V(0,-.12,.02),prot=V(14,0,0),spine=V(16,0,0),head=V(-20,0,0),asl=1.,asr=1.,legl=V(24,6,52,10,6),legr=V(4,6,30,30,6),cl=V(18,0),cr=V(18,0),fistl=0.,fistr=0.,relax=.1,arml=V(20,24,30,10,0,0),armr=V(20,24,30,10,0,0))),
        (.12,dict(pel=V(0,-.02,.02),prot=V(20,0,0),spine=V(14,0,0),legl=V(-6,5,14,50,4),legr=V(30,8,70,20,8),cl=V(6,0),cr=V(6,0))),(.25,dict(pel=V(.02,-.02,.05),prot=V(34,8,6),spine=V(26,8,4),head=V(-30,-8,0),legl=V(-14,6,18,54,4),legr=V(92,10,110,0,10),cl=V(-10,0),cr=V(-10,0))),
        (.38,dict(pel=V(.0,-.30,.02),prot=V(26,4,2),spine=V(26,4,0),head=V(-28,-4,0),legl=V(60,6,104,20,6),legr=V(80,10,100,0,10),armr=V(-14,30,50,6,0,0),cl=V(0,0),cr=V(0,0))),(.50,dict(pel=V(0,-.15,.01),prot=V(12,0,0),spine=V(16,0,0),head=V(-14,0,0),arml=V(-6,22,40,8,0,0),armr=V(10,22,40,8,0,0),fistl=.2,fistr=.2)),(.65,{**STAND})],False,mm,fps=60,follow=dict(head=(6.,.8)),root=mr,ledge_y=MY,wall_z=WZ,ledge=BX(MY,1.4),hands_off=.40)
    # wall runs = gaits whose ground plane is turned
    def turned(v,T,duty,sw,M,org,post,metaw,**k):
        Y=gait(v,T,duty,sw,fps=60,**k);c=bake(Y.copy(),60,True,post,K,dict(head=(6.,.8)));X=c.pel*K.ls;P=np.einsum("ij,tj->ti",M,X)+org;W=np.einsum('ij,tnjk->tnik',M,c.W);W[:,0]=RQ[0];o=Clip(W,P/K.ls,True,foot_speed_mps=v,contact_l=0.,**metaw);o.fps=60;return o
    def lookup(p,t,w):p['head']=p['head']+V(-8,0,0)
    C['wall_run_up']=turned(7.,.50,.26,[(.13,-10,62,74),(.36,22,112,78),(.60,72,108,26),(.82,66,60,0)],Rx(-90),V(0,.92,WZ-.035),lookup,dict(wall_z=WZ,dir=[0,1]),lean=66,ppitch=42,y0=-.21,bob=.034,sway=.012,pyaw=9,proll=4,syaw=16,sroll=3,arm=(12,48,8,78,22),zoff=-.05,land=4,off=54,wide=.075,fist=.3,clav=(4,10),head=.15)
    def tilt(sg):
        def m(p,t,w):p['prot']=p['prot']+V(0,0,-sg*16);p['spine']=p['spine']+V(0,0,-sg*14);p['head']=p['head']+V(0,0,-sg*18);p['tl']=p['tl']+V(0,0,sg*32);p['tr']=p['tr']+V(0,0,sg*32);p['pel']=p['pel']+V(sg*.0,0,0);a='l' if sg>0 else 'r';p['arm'+a]=p['arm'+a]*.45+V(20,72,30,0,0,-10)*.55;b='r' if sg>0 else 'l';p['arm'+b]=p['arm'+b]+V(0,16,0,0,0,0)
        return m
    # wall on the left (+x) : the surface normal is -x ; gait plane turned 62 degrees, trunk brought back upright
    def wrl():
        a=46;return turned(8.,.50,.25,[(.13,-14,60,76),(.36,16,112,82),(.60,62,104,28),(.82,56,56,0)],Rz(a),V(0,0,0),tilt(1),dict(dir=[0,1],wall_side='l'),lean=22,ppitch=12,y0=-.12,bob=.030,sway=.004,pyaw=9,proll=3,syaw=15,sroll=3,arm=(-2,42,7,74,22),ab=14,zoff=-.08,land=0,off=52,wide=.07,fist=.3,clav=(4,8))
    C['wall_run_l']=wrl()
    C['_wl']=C['wall_run_l']
    c=C.pop('_wl');X,o=__import__('chk').soles(c);wx=max(p[:,0].max() for s in 'lr' for p in o[s]);c.pel=c.pel+V((.46-wx)/K.ls,.80-c.pel[:,1].mean(),0);c.meta['wall_x']=.46
    C['wall_run_r']=mirror(c,wall_side='r',wall_x=-.46)
    # speed vault, 1 m high obstacle, left hand
    vz=lambda t:(0,.0,5.6*t,0);OB=[-.9,0,1.0,.9,1.,1.34]
    r0=at(C['run'],0.);r5=at(C['run'],.5)
    def vm(p,t,w):
        r=np.array(vz(t));g=ss(.10,.15,t)*(1-ss(.27,.34,t));wp=V(.34,1.035,1.14)-r[:3];p['hl']=wp;p['hsl']=1-g;p['fl']=V(.35,0,1);p['nl']=V(0,-1,0);p['el']=V(1,.2,-.6)
        lock(p,'r',V(-.07,.104,.30),-6,vz(t),1-ss(.09,.13,t),pitch=50*ss(.02,.12,t))
    C['vault']=make(.5,[(0,{**r5,'pel':V(0,-.12,0)}),(.11,dict(pel=V(-.03,.10,0),prot=V(18,-10,8),spine=V(18,-8,4),head=V(-24,14,0),asl=1.,asr=1.,legl=V(70,4,80,10,6),legr=V(-14,6,20,46,4),arml=V(70,24,20,10,0,0),armr=V(-20,40,50,0,0,0),fistl=0.,fistr=.3)),
        (.23,dict(pel=V(-.10,.36,.0),prot=V(26,-14,30),spine=V(14,-6,10),head=V(-26,16,-22),legl=V(92,2,70,30,2),legr=V(84,16,96,30,6),arml=V(10,30,10,0,0,0),armr=V(20,74,50,0,0,0))),
        (.37,dict(pel=V(-.03,.10,.0),prot=V(16,0,6),spine=V(16,-6,2),head=V(-18,6,-4),legl=V(38,3,30,16,2),legr=V(36,6,92,24,4),arml=V(-46,20,50,4,0,0),armr=V(40,14,86,20,0,0),fistl=.4,fistr=.5)),(.5,{**r0,'asl':0.,'asr':0.})],False,vm,fps=60,follow=dict(head=(6.,.8)),root=vz,ledge=OB,obstacle=1.0,ends_phase=0.)
def add(C):
    locomotion(C);air(C);walls(C)
    import moves2;moves2.add(C)
