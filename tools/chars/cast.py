"""the cast: every character = sculpt + paint (see cast_base for the shared blocks)"""
from cast_base import *
class Ilan(Suited):
    id='ilan'
    skelp=dict(shoulder=1.38,neck=.62,arm=.97,leg=.95,hand=1.26,foot=1.20,hip=1.16);footp=1.20;zext=(.34,.34)
    BD=dict(cw=.218,cd=.144,ww=.130,wd=.098,hw=.150,hd=.110,sh=.074,pec=.040)
    HEAD=dict(skin='#D79B72',hair='#33221B',iris='#4E8A62',stubble=.35,full=.2,jaw=.038,chiny=-.097,chin=.0185,ew=.0192)
    ARM=dict(dl=.126,bi=.109,tr=.108,el=.056,fa=.084,wr=.042);LEG=[.122,.118,.086,.092,.084]
    def sculpt(s):
        m,J=s.m,s.J;s.head();neck(m,J,.072)
        m.part('skin',.003,.014)
        torso(m,J,s.B);torso_xl(m,J,s.B)
        n=J('neck_01')
        for i in(1,-1):
            arm_xl(m,J,i,s.ARM);hand(m,J,i,1.26,wr=s.ARM['wr'])
            m.cone((i*.016,n[1]-.040,.062),(i*.170,n[1]-.014,.020),.0085,.0075,k=.018)   # clavicle
        s.brows();s.hair()
        # tank top
        s3=J('spine_03')[1];ua=J('upperarm_l');p=J('pelvis')[1]
        m.part('tank',.0025,.03);m.ref('skin',.0065);m.box((0,p+.30,0),(ua[0]*.90,.32,.3),r=.02,op=INTER,k=.004)
        m.ell((0,n[1]+.004,.120),(.098,.142,.13),op=SUB,k=.006);m.ell((0,n[1]+.030,-.12),(.105,.105,.13),op=SUB,k=.006)
        for i in(1,-1):
            m.ell((i*(ua[0]+.004),ua[1]-.004,-.01),(.098,.172,.26),op=SUB,k=.006)
        m.cone((0,n[1]-.02,-.030),(0,n[1]+.3,-.012),.096,.15,op=SUB,k=.006)
        m.noise(.0018,(.10,.030,.12),(0,J('spine_01')[1]+.02,0),(.2,.10,.2),rot(0,0,14),True,3)
        m.noise(.0014,(.09,.034,.12),(0,s3-.03,0),(.2,.12,.2),rot(0,0,-22),True,5)
        # trousers
        m.part('suit',.003,.03)
        p=J('pelvis')[1]
        m.ell((0,p+.022,-.006),(.156,.105,.121),k=0);seat(m,J,s.B,.012)
        for i in(1,-1): trousers(m,J,i,s.LEG,end=.125,seed=1)
        slab(m,J)
        m.plane((0,p+.070,0),(0,1,0),k=.01)
        # rolled top + knotted sleeves
        m.part('roll',.003,.02)
        y=p+.050
        for q,(rr,yy) in enumerate(((.030,0),(.026,.020),(.023,-.024))):
            m.torus((0,y+yy,-.002),1.0,.21,scale=(.139 if q!=2 else .144,.128,.109 if q!=2 else .114),k=.010,R=rot(3*q-3,0,2*q-2))
        m.noise(.006,(.05,.10,.05),(0,y,0),(.3,.09,.3),rot(0,0,35),True,4)
        m.ell((0,y-.045,-.118),(.110,.070,.024),k=.03)                        # hanging back of the suit
        # knot
        m.part('knot',.002,.012)
        kz=.118;ky=y-.002
        m.ell((0,ky,kz+.013),(.031,.027,.023),R=rot(0,0,-14),k=0)
        m.cone((-.060,ky+.012,kz-.008),(-.012,ky+.004,kz+.006),.022,.020,k=.012);m.cone((.060,ky+.010,kz-.008),(.012,ky,kz+.006),.022,.020,k=.012)
        m.torus((0,ky,kz+.012),.021,.0095,R=rot(80,18,20),scale=(1.1,1.35,1.0),k=.004)
        m.chain([(-.012,ky-.012,kz+.010),(-.034,ky-.070,kz+.018),(-.046,ky-.150,kz+.006),(-.056,ky-.232,kz-.004)],[.018,.027,.031,.033],n=9,flat=(1,.50),up=(0,0,1),k=.006)
        m.chain([(.012,ky-.012,kz+.012),(.040,ky-.064,kz+.020),(.048,ky-.128,kz+.010),(.064,ky-.190,kz-.002)],[.018,.026,.030,.032],n=9,flat=(1,.50),up=(0,0,1),k=.006)
        m.noise(.0055,(.05,.032,.05),(0,ky-.10,kz),(.12,.17,.08),rot(0,0,20),True,8)
        s.boots(top=.17,w=1.04,r=.062)
        s.ky=ky;s.kz=kz
    def hair(s):
        m=s.m;m.part('hair',.002,.008);m.xf=s.L()
        m.ell((0,.044,-.016),(.0815,.086,.090),k=0)
        for i in(1,-1): m.ell((i*.066,.006,-.022),(.0165,.038,.034),k=.018)
        m.ell((0,-.022,-.066),(.052,.046,.032),k=.03)
        m.box((0,-.002,.112),(.09,.080,.062),r=.035,op=SUB,k=.012)
        m.ell((0,-.140,-.03),(.16,.082,.16),op=SUB,k=.012)
        for i in(1,-1): m.ell((i*.090,-.014,-.008),(.030,.036,.022),op=SUB,k=.008)
        # swept volume: back rows first, then a lifted front row falling to one side
        for q,az in enumerate((-150,-105,-60,60,105,150)):lock(m,[(az,62),(az*.98,40,.012),(az*1.02,22,.012)],[.012,.019,.003],n=8,k=.005,flat=(1.4,.7))
        for q,(az,e) in enumerate(((-70,70),(-25,74),(25,74),(70,70),(180,72),(140,66),(-140,66))):lock(m,[(az+180,80,.004),(az,86,.016),(az,e,.020),(az+8,e-24,.012)],[.012,.022,.020,.004],n=9,k=.005,flat=(1.35,.75))
        for az0,az1,e1,o in((-54,-40,34,.012),(-34,-12,40,.022),(-12,20,36,.026),(12,46,24,.022),(34,70,18,.012)):lock(m,[(az0*.6,80,.006),(az0,62,.022),(az0*.7+az1*.3,46,.028),(az1,e1,o)],[.013,.0215,.0195,.0035],n=10,k=.004,flat=(1.3,.75))
        m.xf=None
    def p_tank(s,P,N,aa):
        C=s.cloth(P,N,CREAM);n=s.J('neck_01')[1]
        # printed number on the back
        t=decal('417',-P[:,0],P[:,1]-(s.J('spine_03')[1]-.01),.062)*(N[:,2]<-.2)
        C=mix(C,PET*1.2,t*.9)
        return C
    def suitc(s,P,N): return s.cloth(P,N,OCRE)
    def p_suit(s,P,N,aa):
        C=s.suitc(P,N);th=s.J('thigh_l');a=np.arctan2(abs(P[:,0])-th[0],P[:,2])
        out=(abs(P[:,0])-th[0])>0
        d=(P[:,2]+.004)
        low=P[:,1]<th[1]+.03
        C=mix(C,CREAM,s.line(d,.0095,aa)*out*low)
        for q in(-.0135,.0135): C=mix(C,OCRE*.72,s.line(d-q,.0009,aa)*out*low)
        # knee patch stitching
        k=s.J('calf_l');u=abs(P[:,0])-k[0];v=P[:,1]-k[1]
        q=np.stack([abs(u)-.040,abs(v+.005)-.062],1);r=np.hypot(*np.maximum(q,0).T)+np.minimum(q.max(1),0)-.018;fr=P[:,2]>0
        C=mix(C,OCRE*.88,ss(aa,-aa,r)*fr);C=s.stitch(C,(r+.004)*1.0+(~fr)*1,u+v,aa,hexc('#F2C48E'))
        # hem
        h=P[:,1]-.150;C=mix(C,OCRE*.74,s.line(h,.0010,aa))
        return C
    def p_roll(s,P,N,aa):return s.cloth(P,N,OCRE*1.03)
    def p_knot(s,P,N,aa):
        C=s.cloth(P,N,OCRE*1.05);kx=P[:,0]
        for i,yy in((-1,-.205),(1,-.165)):
            k=np.sign(kx)==i;d=P[:,1]-(s.ky+yy)-(kx*i-.05)*(-.25)
            C=mix(C,CREAM,s.line(d,.0085,aa)*k)
        return C

class DetenuA(Inmate):
    id='detenu_a';num='108'
    skelp=dict(shoulder=1.03,neck=.62,leg=.93,hand=1.18,foot=1.16);footp=1.16
    BD=dict(cw=.166,cd=.116,ww=.152,wd=.112,hw=.146,hd=.110,sh=.060)
    HEAD=dict(skin='#8A5A3C',lip='#7A4238',blush='#84402F',hair='#17110F',iris='#5A3A22',nosew=.0155,noser=.0128,lipu=.0052,lipl=.0070,jaw=.041,eu=.0112,browt=.0058,browtilt=3,stubble=.5,stubc='#1a1412')
    def hair(s):
        s.cap_hair(front=.040,r=(.0808,.0858,.0895));s.m.xf=None
class DetenuB(Inmate):
    id='detenu_b';num='233'
    skelp=dict(shoulder=1.10,neck=.55,leg=.97,arm=1.02,hand=1.24,foot=1.2);footp=1.2
    BD=dict(cw=.182,cd=.128,ww=.166,wd=.120,hw=.152,hd=.116,sh=.068);ARMR=[.080,.070,.060];HANDR=1.22;WR=.034;neckr=.060
    HEAD=dict(skin='#D8A07C',lip='#A5604E',hair='#7A4A2A',iris='#4F7FA0',jaw=.047,jawr=.024,chin=.022,nosew=.0145,noser=.0125,nosehook=.003,browt=.0068,browtilt=2,browy=.0195,lid=.34,browbulge=.012,scar=1)
    def hair(s):
        s.cap_hair(front=.036);s.m.xf=s.L()
        for a,w in((-40,.015),(-20,.018),(0,.019),(20,.018),(40,.015)):lock(s.m,[(a,36,.002),(a,54,.013),(a,76,.014),(a*.5+180,78,.007),(180+a*-.6,52,.002)],[.008,w,w,.015,.005],n=13,k=.006,flat=(1.4,.65))
        s.m.xf=None
        s.beard(.35,.004)
class DetenuC(Inmate):
    id='detenu_c';num='296'
    skelp=dict(shoulder=1.0,neck=.60,leg=.91,hand=1.16,foot=1.14);footp=1.14
    BD=dict(cw=.160,cd=.114,ww=.160,wd=.114,hw=.150,hd=.112,sh=.058,belly=.034)
    HEAD=dict(skin='#C08A62',lip='#94563F',hair='#6E6A68',brow='#4E4A48',iris='#4A3A28',age=.8,bags=.8,nosel=.038,nosez=.026,noser=.0128,nosehook=.004,jaw=.040,browt=.0066,browtilt=1,lid=.36,stubble=.8,stubc='#6a6666')
    def hair(s):
        s.cap_hair(front=.052,low=-.150)
        for x in np.linspace(-.9,.9,7):   # slicked back strands
            a=x*.95;m=s.m;m.chain([(np.sin(a)*.060,.040+np.cos(a)*.064,.052),(np.sin(a)*.074,.046+np.cos(a)*.082,.010),(np.sin(a)*.078,.040+np.cos(a)*.076,-.050),(np.sin(a)*.060,.010+np.cos(a)*.050,-.100),(np.sin(a)*.044,-.050+np.cos(a)*.02,-.104)],[.006,.0135,.0145,.0140,.005],n=12,flat=(1.25,.7),up=(np.sin(a),np.cos(a),0),k=.004)
        s.m.xf=None;s.moustache(.0088,.031,.020)
class Louis(Inmate):
    id='louis';num='051'
    skelp=dict(shoulder=1.46,neck=.42,leg=.98,torso=1.16,arm=1.10,hip=1.32,hand=1.52,foot=1.42);footp=1.42;bw=1.02;topm=.34;zext=(.32,.36)
    BD=dict(cw=.250,cd=.186,ww=.246,wd=.178,hw=.214,hd=.170,sh=.098,belly=.070);LEGR=[.132,.118,.100,.096,.102];neckr=.088;infl=.012;HANDR=1.55;WR=.050;legend=.15;girth=dict(upperarm=1.6,lowerarm=1.6,hand=1.4,thigh=1.45,calf=1.4,pelvis=1.5,spine=1.6,neck=1.6)
    ARM=dict(dl=.118,bi=.100,tr=.096,el=.074,fa=.084,wr=.054)
    HEAD=dict(skin='#E0A382',lip='#A8614F',blush='#CC6A4E',hair='#8A4A24',iris='#5A7A8A',jaw=.054,jawr=.030,chin=.026,cran=(.080,.080,.089),face=(.068,.080,.066),cheek=.028,nosew=.0165,noser=.0145,nosez=.022,ew=.0165,eu=.0104,el=.0070,browt=.0080,browtilt=-1,browy=.0195,browbulge=.014,neckr=.09,scale=1.42,scar=1)
    def sculpt(s):
        m,J=s.m,s.J;s.head();neck(m,J,s.neckr,k=.05);m.part('skin',.003,.014);torso(m,J,s.B,-.004,k=.07)
        for i in(1,-1):arm(m,J,i,s.ARM);hand(m,J,i,s.HANDR,wr=s.WR)
        s.brows();s.beard(1.0,.026,1.25,lumps=.006,wid=1.02)
        s.topbottom(sleeves=False);m.part('suit');ua=J('upperarm_l');n=J('neck_01')
        for i in(1,-1):
            u=J('upperarm',i);m.cone(u+V3(-i*.05,-.004,0),u+V3(i*.045,-.006,0),.128,.126,k=.05)     # torn cap sleeves
            m.noise(.012,(.016,.05,.05),u+V3(i*.05,0,0),(.045,.2,.2),None,False,4+i);m.plane((i*(ua[0]+.052),0,0),(i,0,0),k=.006)
            m.cyl(u+V3(i*.055,-.005,0),.112,.03,.01,R=rot(0,0,90),op=SUB,k=.006)
        m.ell((0,n[1]+.012,.012),(s.neckr+.024,.064,.104),op=SUB,k=.008);m.cone((0,n[1]-.01,.15),(0,n[1]-.13,.225),.052,.016,op=SUB,k=.012)
        s.creases('suit');s.cuffs(arm=False);s.collar(open_=46,h=.006)
        s.boots(top=.20,w=1.05,r=.086)
    def x_skin(s,C,P,N,aa):      # tattoo ring on the left arm, scar on the brow
        J=s.J;t=P[:,0]-lerp(J('upperarm_l'),J('lowerarm_l'),.62)[0]
        k=np.maximum(s.line(t,.006,aa),s.line(abs(t)-.016-.004*np.sin(np.arctan2(P[:,1]-J('upperarm_l')[1],P[:,2]-J('upperarm_l')[2])*8),.0028,aa));C=mix(C,hexc('#2c4650'),.72*k*(P[:,0]>.2))
        return C
class Basile(Suited):
    id='basile';num='012'
    skelp=dict(shoulder=.93,neck=.72,leg=.93,arm=.98,hand=1.14,foot=1.12);footp=1.12
    BD=dict(cw=.146,cd=.104,ww=.130,wd=.104,hw=.140,hd=.104,sh=.050);ARMR=[.068,.062,.056];LEGR=[.090,.080,.068,.070,.076];HANDR=1.02;WR=.026;neckr=.045;KNIT=hexc('#2F5A58')
    HEAD=dict(skin='#DDAE8C',lip='#A8685A',blush='#CE7F66',hair='#E9E4DA',brow='#E4DED2',iris='#5C86A0',age=1.,bags=.7,nosel=.037,nosez=.027,noser=.0130,nosehook=.003,jaw=.037,cheek=.022,browt=.0074,browtilt=-3,browy=.0235,lid=.30,ear=1.12)
    def sculpt(s):
        m,J=s.m,s.J;s.bodyskin(.6);s.brows()
        m.part('hair',.002,.008);m.xf=s.L()                     # white crown of hair, bald top
        m.ref('skin',.0075);m.box((0,-.004,-.056),(.12,.044,.072),r=.018,op=INTER,k=.008);m.ell((0,.104,.0),(.090,.072,.13),op=SUB,k=.010)
        for i in(1,-1):m.ell((i*.090,-.016,-.004),(.030,.032,.020),op=SUB,k=.006)
        m.noise(.0030,(.012,.04,.012),(0,0,-.04),.13,None,True,2)
        m.xf=None
        s.beard(.75,.030,1.25,lumps=.0055);s.glasses(.0225,.0025)
        s.topbottom('suit');s.collarcut();s.creases('suit');s.cuffs(arm=False);s.collar()
        # cardigan
        w=s.waist;p=J('pelvis')[1];n=J('neck_01');m.part('card',.003,.03);torso(m,J,s.B,.021);m.ell((0,p+.030,-.006),(s.B['hw']+.044,.13,s.B['hd']+.036),k=.04);seat(m,J,s.B,.034)
        for i in(1,-1):sleeve(m,J,i,0,1.90,[.078,.071,.062],folds=1.,seed=5+i)
        m.plane((0,p-.030,0),(0,-1,0),k=.014);m.chain([(0,n[1]+.03,.06),(0,n[1]-.10,.10),(0,w+.0,.14),(0,p-.05,.15)],[.070,.056,.040,.052],op=SUB,k=.016,n=10,flat=(1,1.6),up=(0,0,1))
        m.ell((0,n[1]+.02,.0),(s.neckr+.028,.05,.09),op=SUB,k=.010);m.noise(.005,(.11,.035,.11),(0,w,0),(.24,.13,.22),rot(0,0,16),True,9)
        m.part('knit',.003,.01);g=0
        for i in(1,-1):
            m.chain([(i*.050,n[1]+.024,-.050),(i*.072,n[1]+.006,.010),(i*.060,n[1]-.085,.098),(i*.047,w,.127),(i*.058,p-.022,.134)],[.010,.012,.0125,.012,.012],n=16,k=g,flat=(1.25,.8),up=(0,0,1));g=.004
            e,h=J('lowerarm',i),J('hand',i);m.cyl(lerp(e,h,.88),.063,.022,.010,R=rot(0,0,90),k=.001)
        m.chain([(-.05,n[1]+.024,-.05),(0,n[1]+.028,-.075),(.05,n[1]+.024,-.05)],.011,n=8,k=.004)
        m.torus((0,p-.020,-.006),1,.075,scale=(s.B['hw']+.036,.20,s.B['hd']+.030),k=.003);m.box((0,p-.02,.165),(.052,.07,.05),op=SUB,k=.008)
        s.boots(top=.16,r=.058)
    rigid={**Suited.rigid}
    def p_suit(s,P,N,aa):return s.dirt(s.seams(s.cloth(P,N,s.SUIT*.96),P,N,aa,s.SUIT*.96,num=s.num),P,(.75,.7,.66))
    def knitp(s,P,N,c):
        a=np.arctan2(P[:,0],P[:,2]);t=np.where(abs(P[:,0])>s.J('upperarm_l')[0],np.arctan2(P[:,1]-s.J('hand_l')[1],P[:,2]-s.J('hand_l')[2])*.055,a*.15)
        return s.cloth(P,N,c)*(1+.07*np.sin(t*2*np.pi/.011)+.03*np.sin((P[:,1]+P[:,0])*2*np.pi/.008))[:,None]
    def p_card(s,P,N,aa):
        C=s.knitp(P,N,s.KNIT);w=s.J('pelvis')[1]
        for i in(1,-1):
            d=rbox(P[:,0]-i*.098,P[:,1]-w-.040,.036,.034,.008);f=P[:,2]>0;C=mix(C,s.KNIT*.55,s.line(d,.0016,aa)*f);C=mix(C,s.KNIT*1.25,s.line(P[:,1]-w-.066,.006,aa)*(d<0)*f)
        k=J=s.J('lowerarm_l');d=np.hypot((abs(P[:,0])-k[0])/1.3,P[:,1]-k[1]);C=mix(C,hexc('#7A5236'),ss(.036+aa,.036-aa,d)*(P[:,2]<k[2]))
        return C
    def p_knit(s,P,N,aa):
        C=s.knitp(P,N,s.KNIT*.80)
        for q in range(4):
            y=s.waist+.075-.052*q;d=np.hypot(P[:,0]-.052,P[:,1]-y);C=mix(C,hexc('#8A5A34'),ss(.0068+aa,.0068-aa,d)*(P[:,2]>.05))
        return C
class Nour(Suited):
    id='nour';num='199'
    skelp=dict(shoulder=.90,neck=.70,leg=.95,torso=.95,arm=.92,hand=1.06,foot=1.06);footp=1.06
    BD=dict(cw=.136,cd=.098,ww=.108,wd=.086,hw=.146,hd=.108,sh=.045,bust=.026);ARMR=[.064,.058,.056];LEGR=[.094,.082,.068,.068,.073];HANDR=1.0;WR=.025;neckr=.041;cuffL=1.16;zipopen=.06
    ARM=dict(dl=.05,bi=.043,tr=.04,el=.033,fa=.037,wr=.025)
    HEAD=dict(skin='#A87048',lip='#A24E42',blush='#A8503A',hair='#1E1412',iris='#6B4422',fem=1,lash=.9,full=1.,jaw=.032,jawr=.018,chin=.0155,chiny=-.089,cheek=.0225,ew=.0210,eu=.0138,el=.0088,lid=.18,tilt=8,nosel=.0275,nosew=.0118,noser=.0102,nosez=.0195,bridge=.0060,lipu=.0052,lipl=.0068,mouthw=.0215,browt=.0040,browy=.0235,browtilt=11,browbulge=.007,cran=(.077,.085,.090),face=(.058,.076,.062),smile=.0038)
    def sculpt(s):
        m,J=s.m,s.J;s.head();neck(m,J,s.neckr);m.part('skin',.003,.014);n=J('neck_01')
        m.ell((0,n[1]-.055,-.012),(s.B['cw']*.62,.055,s.B['cd']*.72),k=.03)
        for i in(1,-1):arm(m,J,i,s.ARM);hand(m,J,i,s.HANDR,wr=s.WR)
        s.brows();s.curls();s.topbottom();s.collarcut();s.creases('suit');s.cuffs();s.collar()
        m.part('cuff')
        for i in(1,-1):
            e,h=J('lowerarm',i),J('hand',i)
            m.torus(lerp(e,h,.13),.050,.0155,R=rot(0,0,90+4*i),k=.006);m.torus(lerp(e,h,.05),.052,.0150,R=rot(0,0,90-3*i),k=.006)
        # tool belt
        p=J('pelvis')[1];y=p+.058;m.part('belt',.002,.006);m.torus((0,y,-.004),1,.12,scale=(s.B['hw']+.020,.17,s.B['hd']+.022),R=rot(0,0,-3),k=0)
        m.part('pouch.1',.002,.006);x=s.B['hw']+.022
        m.box((x*.90,y-.066,.040),(.030,.056,.040),r=.012,R=rot(0,38,0));m.box((x*.90,y-.030,.043),(.034,.022,.045),r=.010,R=rot(0,38,0),k=.003);m.cone((x*1.0,y+.050,.018),(x*.98,y-.05,.022),.0095,.0075,k=.001);m.cone((x*.86,y+.036,.056),(x*.86,y-.05,.056),.0080,.0070,k=.001)
        m.part('pouch.-1',.002,.006);m.box((-x*.98,y-.058,.006),(.026,.050,.044),r=.012,R=rot(0,-6,0));m.torus((-x*1.14,y-.055,.006),.030,.010,R=rot(0,0,90),k=.002)
        m.part('buckle',.001,.003);m.box((0,y,s.B['hd']+.030),(.024,.018,.007),r=.005)
        s.boots(top=.165,w=1.,r=.056)
    def curls(s):
        m=s.m;s.cap_hair(front=.044,r=(.0825,.088,.092));m.xf=s.L();rng=np.random.default_rng(3)
        m.noise(.0055,(.020,.020,.020),(0,.05,-.02),.15,None,False,7)
        # hair band
        # bun made of curls
        c=V3(0,.138,-.050);m.ell(c,(.050,.044,.048),k=.012)
        for q in fibs(26):
            if q[1]>-.65:m.ell(c+q*V3(.050,.044,.048),.0165*rng.uniform(.85,1.15),k=.005)
        for x,y,z,r in((-.034,.092,.066,.014),(-.052,.076,.060,.0135),(-.066,.050,.050,.012),(-.014,.100,.070,.013),(.036,.092,.064,.0125),(.054,.074,.058,.0125),(.068,.046,.048,.0115),(-.073,.024,.040,.010),(.075,.020,.038,.010),(.012,.102,.068,.0125),(-.079,.0,.030,.008),(.080,-.004,.030,.008)):m.ell((x,y,z),r,k=.006)
        m.part('band',.002,.004);m.torus((0,.060,-.012),1,.055,scale=(.0865,.20,.0935),R=rot(-24,0,0),k=0);m.xf=None
    def p_hair(s,P,N,aa):
        c=hexc(s.H['hair']);p=s.loc(P);n=np.sin(p[:,0]*420+np.sin(p[:,1]*300)*2)*np.sin(p[:,1]*380+p[:,2]*300);gl=np.exp(-((N[:,1]-.6)/.25)**2)
        return c*(1+.25*n)[:,None]+gl[:,None]*np.array([.13,.085,.065])*(1+.7*n)[:,None]
    def p_band(s,P,N,aa):return s.cloth(P,N,hexc('#2F7C78'))
    def p_belt(s,P,N,aa):return s.stitch(s.cloth(P,N,hexc('#5A3A24')),abs(P[:,1]-s.J('pelvis')[1]-.058-P[:,0]*-.052)-.013,P[:,0]+P[:,2],aa,hexc('#C99A62'))
    def p_pouch(s,P,N,aa):
        y=s.J('pelvis')[1]+.058;C=s.cloth(P,N,hexc('#6E4A2E'));top=P[:,1]>y-.006
        C=mix(C,hexc('#E0A03A'),top*(P[:,0]>s.B['hw']+.018)*1.);C=mix(C,hexc('#C23A32'),top*(P[:,0]>0)*(P[:,0]<=s.B['hw']+.018)*1.)
        C=mix(C,hexc('#E8C24A'),(P[:,0]<-(s.B['hw']+.036))*1.);C=mix(C,hexc('#4A2F1C'),s.line(P[:,1]-y+.052,.0012,aa)*(P[:,0]>0));return C
    def p_buckle(s,P,N,aa):return np.repeat(hexc('#B9B3A2')[None],len(P),0)
    def p_suit(s,P,N,aa):return s.dirt(s.seams(s.cloth(P,N,s.SUIT),P,N,aa,s.SUIT,num=s.num),P,(.75,.7,.66))
    rigid={**Suited.rigid,'band':'Head','belt':{'pelvis':.8,'spine_01':.2}}
def fibs(n):
    i=np.arange(n)+.5;p=np.arccos(1-2*i/n);t=np.pi*(1+5**.5)*i;return np.stack([np.cos(t)*np.sin(p),np.cos(p),np.sin(t)*np.sin(p)],1)
class Milo(Inmate):
    id='milo';num='305'
    skelp=dict(shoulder=.86,neck=.70,leg=.88,torso=.90,arm=.88,hand=1.10,foot=1.14);footp=1.14
    BD=dict(cw=.140,cd=.106,ww=.150,wd=.112,hw=.146,hd=.112,sh=.050);ARMR=[.068,.068,.066];LEGR=[.098,.090,.079,.078,.081];HANDR=1.0;WR=.024;neckr=.039;cuffL=1.97;folds=1.7;legend=.105;infl=.014
    HEAD=dict(skin='#EBBB98',lip='#BE7462',blush='#DE8264',hair='#B8501E',brow='#9A4218',iris='#4F8A6A',freckle=1,full=1.1,mouthy=-.0615,jaw=.033,jawr=.018,chin=.016,chiny=-.087,cheek=.024,ew=.0212,eu=.0142,el=.0090,lid=.12,nosel=.028,nosew=.0118,noser=.0108,nosez=.0200,bridge=.0060,browt=.0048,browy=.0255,browtilt=4,browbulge=.007,cran=(.078,.086,.090),face=(.060,.074,.063),ear=1.18,smile=.0040,scale=1.32)
    def hair(s):
        m=s.m;s.cap_hair(front=.040);m.xf=s.L()
        for i in(1,-1):
            for q in range(3):m.chain([(i*.070,.030-.012*q,.026-.030*q),(i*.088,.016-.014*q,.036-.034*q),(i*.092,-.006-.012*q,.040-.040*q)],[.010,.0125,.002],n=6,k=.004,flat=(1.2,.7),up=(i,0,0))
        for x,d in((-.040,.3),(-.012,-.2),(.016,.25),(.042,-.1)):m.chain([(x,.062,.066),(x+.008*d,.050,.0815),(x+.022*d,.024,.0835)],[.009,.0120,.002],n=7,k=.004,flat=(1.2,.7),up=(0,0,1))
        for x in(-.040,-.014,.014,.040):m.chain([(x,-.010,-.088),(x*1.2,-.034,-.100),(x*1.35,-.056,-.106)],[.011,.013,.002],n=6,k=.004,flat=(1.2,.7),up=(0,0,-1))
        # cap worn backwards
        m.part('cap',.002,.006);m.ell((0,.052,-.014),(.0905,.090,.0985),k=0);m.plane((0,.049,0),(0,-1,.18),k=.006);m.torus((0,.050,-.014),1,.045,scale=(.0890,.17,.0970),R=rot(-10,0,0),k=.004)
        m.ell((0,.140,-.012),.0075,k=.004);m.xf=None
        m.part('visor',.001,.004);m.xf=s.L();m.ell((0,.034,-.118),(.064,.0062,.056),R=rot(12,0,0),k=0);m.xf=None
    rigid={**Suited.rigid,'visor':'Head'}
    def p_cap(s,P,N,aa):
        p=s.loc(P);C=s.cloth(P,N,hexc('#2C5E66'));a=np.arctan2(p[:,0],p[:,2]+.014)
        for q in range(6):C=mix(C,hexc('#1b3f46'),s.line((a-np.radians(30+60*q)+np.pi)%(2*np.pi)-np.pi,.012,.004)*(p[:,1]>.062))
        d=np.hypot(p[:,0],(p[:,1]-.066)*1.0);C=mix(C,s.SUIT*.0+hexc('#E8D8B4'),ss(.0165,.0160,abs(p[:,0]))*ss(.0075,.0070,abs(p[:,1]-.057))*(p[:,2]>0)*0);return C
    def p_visor(s,P,N,aa):return s.cloth(P,N,hexc('#214A52'))
class Soline(Suited):
    id='soline';num=''
    skelp=dict(shoulder=.86,neck=.72,leg=.93,torso=.93,arm=.90,hand=1.02,foot=1.0);footp=1.0
    BD=dict(cw=.130,cd=.094,ww=.114,wd=.088,hw=.136,hd=.102,sh=.043,bust=.010);ARMR=[.062,.060,.062];LEGR=[.091,.082,.072,.073,.078];HANDR=.92;WR=.023;neckr=.038;zipopen=0;SUIT=hexc('#C9DDDC');cuffL=1.92;legend=.095
    HEAD=dict(skin='#EFC8AE',lip='#C27A70',blush='#E09A88',hair='#241A20',iris='#3F9C86',fem=1,lash=.7,full=1.1,jaw=.030,jawr=.0175,chin=.0148,chiny=-.085,mouthy=-.0590,cheek=.0225,ew=.0208,eu=.0146,el=.0092,lid=.15,tilt=5,nosel=.0245,nosew=.0098,noser=.0086,nosez=.0165,bridge=.0052,lipu=.0044,lipl=.0060,mouthw=.0195,browt=.0036,browy=.0255,browtilt=6,browbulge=.006,cran=(.077,.085,.090),face=(.0575,.075,.062),bags=.35)
    def sculpt(s):
        m,J=s.m,s.J;s.bodyskin(.6);s.brows();s.longhair()
        n=J('neck_01');p=J('pelvis')[1];s.topbottom('top','suit')
        # hospital tunic
        m.part('top');m.ell((0,s.waist-.01,-.002),(.142,.16,.112),k=.05);m.ell((0,p+.005,-.006),(.166,.13,.126),k=.05);m.plane((0,p-.058,0),(0,-1,0),k=.012);m.noise(.0055,(.05,.30,.05),(0,p,0),(.3,.14,.3),None,False,3)
        m.ell((0,n[1]+.016,.018),(s.neckr+.024,.046,.070),op=SUB,k=.008);m.noise(.0045,(.10,.036,.12),(0,s.waist+.03,0),(.22,.12,.2),rot(0,0,14),True,5)
        m.part('cuff',.002,.01);m.xf=None
        for i in(1,-1):
            e,h=J('lowerarm',i),J('hand',i);m.cyl(lerp(e,h,s.cuffL-1),.066,.014,.010,R=rot(0,0,90),k=0 if i>0 else .001)
        m.part('col',.002,.008);r=s.neckr+.020;a=np.radians(np.linspace(0,360,17));m.chain([(r*1.12*np.sin(q),n[1]+.000-.016*np.cos(q),-.008+r*1.12*np.cos(q)) for q in a],.0085,k=0)
        # soft slippers
        for i in(1,-1):
            m.part('sock.%d'%i,.002,.01);boot(m,J,i,foot=s.footp,w=.90,top=.13,r=.044);m.part('sole.%d'%i,.0015,.006);sole(m,J,i,foot=s.footp,w=.90)
    def longhair(s):
        m=s.m;s.cap_hair(front=.064,r=(.0825,.0875,.092),low=-.150);m.xf=s.L()
        for i in(1,-1):     # centre parting, locks swept back to the nape
            for q,(a0,e0,a1,e1,a2,e2,w) in enumerate(((2,62,42,34,86,4,.0175),(4,70,58,46,104,8,.0185),(6,78,78,56,122,6,.0195),(10,88,112,60,146,10,.0195),(30,96,150,58,166,14,.018))):
                lock(m,[(i*a0,e0,.002),(i*a1,e1,.007),(i*a2,e2,.007),(i*(150+q*5),-22,.006)],[.007,w,w,.011],k=.004,flat=(1.55,.5),n=14)
            m.chain([(i*.060,.052,.052),(i*.0735,.018,.050),(i*.0725,-.030,.044),(i*.064,-.078,.050)],[.0050,.0078,.0062,.0012],n=10,k=.003,flat=(1.4,.6),up=(i,0,.4))
        # low tail falling in the back / over the left shoulder
        m.part('tail',.002,.006);m.chain([(.0,-.030,-.094),(.010,-.052,-.118),(.022,-.110,-.122),(.030,-.180,-.112),(.028,-.250,-.112),(.020,-.310,-.116)],[.020,.024,.030,.030,.024,.004],n=18,k=0,flat=(1.25,.8),up=(0,0,1));m.noise(.004,(.012,.12,.02),(.02,-.2,-.11),(.08,.2,.08),None,True,4)
        m.part('band',.002,.004);m.torus((.006,-.044,-.110),.022,.0065,R=rot(50,0,0),k=0);m.xf=None
    rigid={**Suited.rigid,'band':'Head','tail':{'Head':.45,'neck_01':.25,'spine_03':.30}}
    def x_weights(s,V,I,W,names):
        k=I==names.index('tail');y=(V[k,1]-s.O[1])/s.H['scale'];t=ss(-.05,-.20,y);W[k]=0;W[k,IX['Head']]=1-t;W[k,IX['spine_03']]=t;return W
    def p_tail(s,P,N,aa):return s.hairpaint(P,N,hexc(s.H['hair']))
    def p_band(s,P,N,aa):return s.cloth(P,N,hexc('#7FC9BC'))
    def dots(s,P,C,aa):
        u=np.where(abs(P[:,0])>s.J('upperarm_l')[0],P[:,2],P[:,0]);v=np.where(abs(P[:,0])>s.J('upperarm_l')[0],P[:,0],P[:,1]);g=.030
        r=np.floor(v/g);a=(u/g+.5*(r%2))%1-.5;b=(v/g)%1-.5;return mix(C,s.SUIT*.80,.8*ss(.11,.07,np.hypot(a,b)))
    def p_top(s,P,N,aa):
        C=s.dots(P,s.cloth(P,N,s.SUIT),aa);p=s.J('pelvis')[1];C=s.stitch(C,P[:,1]-p+.045,P[:,0]+P[:,2],aa,s.SUIT*.7)
        d=rbox(P[:,0]-.070,P[:,1]-s.J('spine_03')[1]+.01,.030,.034,.006);f=P[:,2]>0;C=mix(C,s.SUIT*.72,s.line(d,.0010,aa)*f)
        w=s.J('hand_l');return C
    def p_suit(s,P,N,aa):return s.dots(P,s.cloth(P,N,s.SUIT*.97),aa)
    def p_cuff(s,P,N,aa):return s.cloth(P,N,hexc('#86B9B4'))
    p_col=p_cuff
    def p_sock(s,P,N,aa):return s.cloth(P,N,hexc('#EDE6D6'))
    def p_sole(s,P,N,aa):return np.repeat(hexc('#8FA9A6')[None],len(P),0)
    def x_skin(s,C,P,N,aa):           # medical bracelet
        h=s.J('hand_l');return mix(C,hexc('#EDEDE8'),ss(.0085,.0080,abs(P[:,0]-h[0]+.004))*(P[:,0]>0))
class Coat(Suited):
    """long coat worn over trousers"""
    COAT=hexc('#1F4650');hem=.36;skirtr=(.150,.215);collarh=.0;coati=.022;SARM=[.076,.066,.058];swing=.85;notch=1;blt=False
    def coat(s,part='coat'):
        m,J,B=s.m,s.J,s.B;n=J('neck_01');p=J('pelvis')[1];m.part(part,.003,.03);torso(m,J,B,s.coati);seat(m,J,B,s.coati)
        skirt(m,J,s.waist+.02,s.hem,B['ww']+s.coati+.004,s.skirtr[1],flat=.80,z=.000,z1=-.012,notch=s.notch,vent=1,seed=3)
        for i in(1,-1):t=J('thigh',i);m.ell((t[0]*.92,p-.030,-.004),(s.LEGR[0]+.014,.17,s.LEGR[0]+.026),k=.05)
        for i in(1,-1):sleeve(m,J,i,0,1.88,s.SARM,folds=.8,seed=4+i)
        m.part('trou');m.plane((0,s.hem+.13,0),(0,1,0),k=.01);m.part(part)
        m.torus((0,s.waist,.002),1,.10,scale=(B['ww']+s.coati,.10,B['wd']+s.coati),op=EMB,k=.014,h=-.007)
        m.part('ccuff',.002,.01);g=0
        for i in(1,-1):
            e,h=J('lowerarm',i),J('hand',i);m.cyl(lerp(e,h,.80),s.SARM[2]+.008,.030,.010,R=rot(0,0,90),k=g);g=.001
    def x_weights(s,V,I,W,names):
        """coat tails follow the thighs softly"""
        k=np.isin(I,[names.index(q) for q in('coat','trim') if q in names])&(V[:,1]<s.waist)&(abs(V[:,0])<.30)
        p=s.J('pelvis')[1];kn=s.J('calf_l')[1];y=V[k,1];t=ss(p+.02,p-.26,y)*s.swing;b=ss(kn+.10,s.hem-.1,y)*.45*t;lr=ss(-.085,.085,V[k,0])
        up=ss(p+.03,s.waist,y);Q=np.zeros((k.sum(),W.shape[1]));Q[:,IX['pelvis']]=(1-t)*(1-up*.6);Q[:,IX['spine_01']]=(1-t)*up*.6
        for sd,w in(('l',lr),('r',1-lr)):Q[:,IX['thigh_'+sd]]+=(t-b)*w;Q[:,IX['calf_'+sd]]+=b*w
        W[k]=Q;return s.xx_weights(V,I,W,names)
    def xx_weights(s,V,I,W,names):return W
    def p_coat(s,P,N,aa):return s.coatpaint(s.cloth(P,N,s.COAT),P,N,aa,s.COAT)
    def coatpaint(s,C,P,N,aa,c,dbl=0):
        J=s.J;f=(P[:,2]>0)&(abs(P[:,0])<J('upperarm_l')[0]);x=P[:,0]-dbl;top=J('neck_01')[1]
        C=mix(C,c*.45,s.line(x,.0016,aa)*f*(P[:,1]>s.hem+.02));C=s.stitch(C,(x+.010)+(~f)*1,P[:,1],aa,bright(c,1.35))
        C=mix(C,c*.55,.8*s.line(abs(P[:,0])-J('upperarm_l')[0]+.008,.0011,aa)*(P[:,1]>top-.3));C=mix(C,c*.55,.8*s.line(P[:,0],.0012,aa)*(P[:,2]<0)*(N[:,1]<.7))
        C=mix(C,c*.55,(P[:,1]<s.hem+.004)*(N[:,1]<-.5)*1.);C=s.stitch(C,P[:,1]-s.hem-.018,P[:,0]+P[:,2],aa,bright(c,1.35))
        return C
    def p_ccuff(s,P,N,aa):return s.cloth(P,N,s.COAT*.80)
    def p_trou(s,P,N,aa):return s.cloth(P,N,s.TROU)
    TROU=hexc('#22262B')
class Carrel(Coat):
    id='carrel'
    skelp=dict(shoulder=.92,neck=.82,leg=1.02,torso=.96,arm=.95,hand=1.02,foot=1.0);footp=1.0
    BD=dict(cw=.134,cd=.096,ww=.104,wd=.084,hw=.136,hd=.100,sh=.046,bust=.024);LEGR=[.088,.074,.056,.052,.050];HANDR=.92;WR=.022;neckr=.036;hem=.42;skirtr=(.13,.200);SARM=[.066,.056,.050];legend=.10
    HEAD=dict(skin='#EBC6AC',lip='#A8323A',blush='#D8907C',hair='#B9BCC0',brow='#6E6C70',iris='#5E8EA6',fem=1,lash=.9,age=.45,bags=.25,jaw=.033,jawr=.017,chin=.0160,chiny=-.098,cheek=.0215,cheekx=.041,full=.0,ew=.0195,eu=.0118,el=.0078,lid=.26,tilt=9,nosel=.0315,nosew=.0105,noser=.0088,nosez=.0205,bridge=.0060,lipu=.0040,lipl=.0052,mouthw=.0215,smile=.0008,browt=.0034,browy=.0240,browtilt=14,browbulge=.007,cran=(.077,.085,.090),face=(.058,.079,.062))
    def sculpt(s):
        m,J=s.m,s.J;s.bodyskin(.6);s.brows();s.bob();s.topbottom('shirt','trou',sleeves=False);s.coat();n=J('neck_01');w=s.waist
        m.part('coat');m.ell((0,n[1]+.02,.02),(s.neckr+.030,.085,.085),op=SUB,k=.010);m.cone((0,n[1],.10),(0,s.J('spine_03')[1]-.02,.150),.046,.010,op=SUB,k=.010)
        # lapels
        m.part('lapel',.002,.008);g=0
        for i in(1,-1):
            m.chain([(i*.030,n[1]+.034,-.062),(i*.068,n[1]+.022,-.012),(i*.070,n[1]-.030,.060),(i*.046,n[1]-.110,.106),(i*.012,n[1]-.215,.118)],[.012,.016,.020,.022,.005],n=15,k=g,flat=(1.5,.50),up=(i*.35,.25,1));g=.003
        m.chain([(-.030,n[1]+.034,-.062),(0,n[1]+.040,-.076),(.030,n[1]+.034,-.062)],.013,n=6,k=.004,flat=(1.4,.6),up=(0,0,-1))
        # high cream collar
        m.part('poll',.002,.006)
        for q,(y,r) in enumerate(((.052,.050),(.070,.0485),(.032,.053))):m.torus((0,n[1]+y,-.010+(y-.02)*.35),1,.20,scale=(r*.97,.080,r*1.04),R=rot(-8,0,0),k=.006 if q else 0)
        m.cone((0,n[1]-.02,-.010),(0,n[1]+.055,.004),.056,.047,k=.02);m.cone((0,J('spine_03')[1]-.03,.050),(0,n[1]-.01,.022),.058,.052,k=.03)
        # belt and brooch
        m.part('belt',.002,.006);m.torus((0,w,.002),1,.09,scale=(s.B['ww']+.024,.20,s.B['wd']+.025),k=0);m.part('buckle',.001,.003);m.torus((0,w,s.B['wd']+.034),.018,.0042,R=rot(90,0,0),k=0)
        m.ell((.058,J('spine_03')[1]+.055,.118),(.012,.012,.006),k=0)
        s.shoes()
    def shoes(s):
        for i in(1,-1):
            s.m.part('boot.%d'%i,.002,.01);boot(s.m,s.J,i,foot=s.footp,w=.86,top=.24,r=.050);s.m.part('sole.%d'%i,.0015,.006);sole(s.m,s.J,i,foot=s.footp,w=.86)
    def bob(s):
        s.cap_hair(front=.064,r=(.0830,.0875,.092),low=-.170);m=s.m
        m.ell((0,-.020,-.040),(.078,.070,.056),k=.03);m.box((0,-.022,.122),(.0650,.086,.075),r=.035,op=SUB,k=.012)
        y=-.076
        for i in(1,-1):
            for az,w in((42,.0140),(62,.0160),(86,.0170),(112,.0180),(138,.0180),(164,.0180)):
                b=skull(i*az,-6,.012);b[1]=y+.040;e=b*V3(.96,0,.96)+V3(0,y,0);lock(m,[(10+i*az*.16,78,.004),(i*az*.94,44,.005),(i*az,8,.010)],[.008,w,w*1.04,w*1.06,.0065],tail=[b,e],n=16,k=.005,flat=(1.5,.52))
        # side swept fringe from a left parting
        for a0,a1,e1,a2,e2,w in((30,4,56,-40,24,.0165),(28,-16,62,-52,30,.0165),(30,38,50,46,20,.0140)):lock(m,[(a0,74,.004),(a1,e1,.009),(a2,e2,.010)],[.008,w,.006],n=10,k=.004,flat=(1.5,.55))
        m.xf=None
    def p_lapel(s,P,N,aa):return s.cloth(P,N,s.COAT*1.22)
    def p_poll(s,P,N,aa):return s.cloth(P,N,CREAM)*(1+.04*np.sin(np.arctan2(P[:,0],P[:,2])*70))[:,None]
    p_shirt=p_poll
    def p_belt(s,P,N,aa):return s.cloth(P,N,hexc('#14282E'))
    def p_buckle(s,P,N,aa):return np.repeat(hexc('#D8B067')[None],len(P),0)
    def p_boot(s,P,N,aa):return mix(np.repeat(hexc('#191A1E')[None],len(P),0),hexc('#4a4d55'),ss(.3,1,N[:,1])*.6)
    rigid={**Suited.rigid,'lapel':{'spine_03':.9,'neck_01':.1},'poll':{'neck_01':.7,'spine_03':.3},'belt':{'spine_01':.8,'pelvis':.2}}
    def xx_weights(s,V,I,W,names):
        k=(I==names.index('buckle'));W[k]=0;W[k,np.where(V[k,1]>s.waist+.08,IX['spine_03'],IX['spine_01'])]=1;return W
class Emeri(Coat):
    id='emeri';COAT=hexc('#E9EAE4');TROU=hexc('#3A4A52')
    skelp=dict(shoulder=.96,neck=.75,leg=.97,arm=.98,hand=1.10,foot=1.06);footp=1.06
    BD=dict(cw=.148,cd=.104,ww=.126,wd=.100,hw=.138,hd=.102,sh=.051);LEGR=[.092,.078,.064,.062,.066];HANDR=.98;WR=.025;neckr=.043;hem=.47;skirtr=(.14,.196);SARM=[.072,.062,.055];legend=.09
    HEAD=dict(skin='#E3B596',lip='#A86A5C',blush='#CE8268',hair='#4A3A30',iris='#7A8A5A',age=.7,bags=.9,jaw=.034,jawr=.018,chin=.0165,chiny=-.103,nosel=.040,nosew=.0118,noser=.0100,nosez=.0275,bridge=.0066,nosehook=.004,ew=.0180,eu=.0120,el=.0082,lid=.14,browt=.0046,browy=.0265,browtilt=-6,cran=(.079,.089,.092),face=(.057,.080,.062),smile=-.001,ear=1.08,stubble=.4)
    def sculpt(s):
        m,J=s.m,s.J;s.bodyskin(.6);s.brows();n=J('neck_01');w=s.waist
        m.part('hair',.002,.008);m.xf=s.L();m.ref('skin',.0075);m.box((0,-.004,-.056),(.12,.044,.072),r=.018,op=INTER,k=.008);m.ell((0,.104,.0),(.090,.072,.13),op=SUB,k=.010)
        for i in(1,-1):m.ell((i*.090,-.016,-.004),(.030,.032,.020),op=SUB,k=.006)
        m.noise(.0030,(.012,.04,.012),(0,0,-.04),.13,None,True,2)
        for q,(a0,a1) in enumerate(((-70,40),(-60,58),(-80,24))):lock(m,[(a0,62-4*q,.0005),(a0*.2,84-5*q,.0022),(a1,66-6*q,.0008)],[.0012,.0030,.0010],n=9,k=.001,flat=(1.6,.8))
        m.xf=None;s.glasses(.0185,.0026,sq=1.16)
        s.moustache(.0042,.020,.004,y=.0135)
        s.topbottom('shirt','trou',sleeves=False);s.coat();m.part('coat');m.ell((0,n[1]+.02,.02),(s.neckr+.028,.075,.080),op=SUB,k=.010);m.cone((0,n[1]-.01,.10),(0,J('spine_03')[1]-.05,.155),.052,.012,op=SUB,k=.010)
        m.part('lapel',.002,.008);g=0
        for i in(1,-1):
            m.chain([(i*.030,n[1]+.030,-.060),(i*.072,n[1]+.014,-.012),(i*.074,n[1]-.034,.060),(i*.052,n[1]-.130,.112),(i*.014,n[1]-.250,.128)],[.012,.015,.018,.019,.005],n=15,k=g,flat=(1.5,.45),up=(i*.35,.25,1));g=.003
        m.chain([(-.030,n[1]+.030,-.060),(0,n[1]+.036,-.074),(.030,n[1]+.030,-.060)],.012,n=6,k=.004,flat=(1.4,.6),up=(0,0,-1))
        s.collar('scol',h=.010,open_=24)
        m.part('tie',.002,.004);m.chain([(0,n[1]-.012,.066),(0,n[1]-.10,.106),(0,n[1]-.20,.114)],[.011,.013,.018],n=8,k=0,flat=(1,.5),up=(0,0,1));m.ell((0,n[1]-.006,.068),(.013,.012,.009),k=.004)
        m.part('pens',.001,.002);x=-.075;y=J('spine_03')[1]+.045
        for q in(0,1):m.cone((x-.012*q,y-.03,.116),(x-.012*q,y+.018,.118),.0045,k=0 if q==0 else .001)
        s.boots(top=.14,w=.92,r=.050)
    def p_shirt(s,P,N,aa):return s.cloth(P,N,hexc('#9FBFC4'))
    p_scol=p_shirt
    def p_tie(s,P,N,aa):return mix(s.cloth(P,N,hexc('#8A2F33')),CREAM,.7*s.line((P[:,1]+P[:,0]*.8)%.030-.015,.0025,aa))
    def p_pens(s,P,N,aa):return np.where((P[:,0]<-.081)[:,None],hexc('#C23A32'),hexc('#1F5F8A'))
    def p_lapel(s,P,N,aa):return s.cloth(P,N,s.COAT*.96)
    def p_coat(s,P,N,aa):
        C=super().p_coat(P,N,aa);f=P[:,2]>0;y=s.J('spine_03')[1];g=s.COAT*.62
        d=rbox(P[:,0]+.080,P[:,1]-y-.012,.034,.036,.005);C=mix(C,g,s.line(d,.0011,aa)*f)
        for i in(1,-1):d=rbox(P[:,0]-i*.095,P[:,1]-s.waist+.125,.046,.050,.007);C=mix(C,g,s.line(d,.0012,aa)*f);C=mix(C,g,.6*s.line(P[:,1]-s.waist+.090,.0010,aa)*(d<0)*f)
        d=rbox(P[:,0]-.080,P[:,1]-y-.030,.027,.018,.004);C=mix(C,PET*1.4,ss(aa,-aa,d)*f);C=mix(C,CREAM,ss(aa,-aa,rbox(P[:,0]-.088,P[:,1]-y-.030,.013,.010,.002))*f)
        for q in range(4):d=np.hypot(P[:,0]-.020,P[:,1]-s.waist-.03+.075*q);C=mix(C,hexc('#9AA5A2'),ss(.0070+aa,.0070-aa,d)*f)
        return C
    rigid={**Suited.rigid,'lapel':{'spine_03':.9,'neck_01':.1},'scol':{'spine_03':.6,'neck_01':.4},'tie':{'spine_03':.7,'spine_02':.3},'pens':'spine_03'}
class Garde(Suited):
    id='garde';armband=True;SUIT=hexc('#2B5260');VEST=hexc('#1A2E35')
    skelp=dict(shoulder=1.08,neck=.60,leg=.96,hand=1.18,foot=1.20);footp=1.20
    BD=dict(cw=.166,cd=.116,ww=.146,wd=.108,hw=.144,hd=.110,sh=.060);ARMR=[.074,.064,.056];LEGR=[.094,.086,.074,.075,.077];HANDR=1.14;WR=.031;zipopen=.03;legend=.17;bt=.235
    HEAD=dict(skin='#CF966F',lip='#9C5B48',hair='#2A211E',iris='#4B5F6A',jaw=.044,jawr=.023,chin=.0205,nosew=.0135,noser=.0116,browt=.0064,browy=.0195,browtilt=0,lid=.34,stubble=.7,browbulge=.012)
    def bootsg(s):s.boots(top=s.bt,w=1.05,r=.068)
    def sculpt(s):
        s.bodyskin();s.brows();s.hair();s.topbottom('suit');s.collarcut();s.creases('suit');s.cuffs(leg=False);s.collar();s.vest();s.beltkit();s.extra();s.bootsg()
    def extra(s):pass
    def hair(s):
        s.cap_hair(front=.036);s.m.plane((0,.070,0),(0,1,0),k=.01);s.m.xf=None;s.hat()
    def hat(s):
        m=s.m;m.part('cap',.002,.006);m.xf=s.L()
        m.ell((0,.094,-.012),(.1080,.046,.1150),R=rot(-7,0,0),k=0);m.cyl((0,.060,-.012),1,.24,.05,R=rot(-7,0,0),scale=(.0885,.085,.0965),k=.018)
        m.part('hband',.0015,.004);m.cyl((0,.052,-.012),1,.17,.05,R=rot(-7,0,0),scale=(.0910,.080,.0990),k=0)
        m.part('visor',.0015,.004);m.ell((0,.036,.072),(.076,.0066,.058),R=rot(16,0,0),k=0);m.box((0,.05,-.012),(.2,.1,.062),r=.01,op=SUB,k=.006);m.xf=None
    def vest(s,t=.030):
        m,J,B=s.m,s.J,s.B;n=J('neck_01');w=s.waist;s3=J('spine_03')[1];ua=J('upperarm_l');m.part('vest',.003,.03);torso(m,J,B,t)
        m.box((0,(w+n[1])/2-.002,0),(ua[0]*.86,(n[1]-w)/2+.030,.3),r=.05,op=INTER,k=.012);m.ell((0,n[1]+.03,.02),(s.neckr+.045,.085,.12),op=SUB,k=.012)
        for i in(1,-1):m.ell((i*(ua[0]+.010),ua[1]-.01,-.03),(.072,.105,.25),op=SUB,k=.012)
        z=B['cd']+t
        m.part('pock',.003,.008);g=0
        for x in(-.082,.0,.082):
            m.box((x,w+.060,z-.004-abs(x)*.25),(.034,.044,.021),r=.012,R=rot(0,x*260,0),k=g);g=.002;m.box((x*1.01,w+.092,z-.001-abs(x)*.25),(.036,.016,.024),r=.009,R=rot(0,x*260,0),k=.002)
        m.part('radio',.002,.005);m.box((.098,s3+.092,.084),(.019,.034,.015),r=.007,R=rot(-14,14,0),k=0);m.cone((.108,s3+.12,.078),(.110,s3+.175,.066),.0052,.0040,k=.002)
        s.vz=z
    def beltkit(s):
        m,J,B=s.m,s.J,s.B;p=J('pelvis')[1];y=p+.066;m.part('belt',.002,.006);m.torus((0,y,-.004),1,.12,scale=(B['hw']+.016,.19,B['hd']+.018),k=0);x=B['hw']+.024
        m.part('pouch.1',.002,.006);m.box((x,y-.030,.010),(.020,.050,.030),r=.010,R=rot(0,4,0));m.part('pouch.-1',.002,.006);m.box((-x,y-.050,.004),(.017,.066,.034),r=.011);m.box((-x*.72,y-.010,-B['hd']*.86),(.028,.030,.018),r=.008,R=rot(0,32,0),k=.001)
        m.part('buckle',.001,.003);m.box((0,y,B['hd']+.026),(.026,.019,.007),r=.005);s.by=y
    def p_suit(s,P,N,aa):
        C=s.seams(s.cloth(P,N,s.SUIT),P,N,aa,s.SUIT,stripes=False,mark=False);J=s.J;u,e=J('upperarm_l'),J('lowerarm_l')
        d=abs(P[:,0])-(lerp(u,e,.52)[0] if s.armband else 9);C=mix(C,CREAM,ss(.026+aa,.026-aa,abs(d)));C=mix(C,s.SUIT*.5,s.line(abs(d)-.0265,.0012,aa))                            # cream armbands
        q=np.hypot(d,(P[:,2]-u[2])*1.0);t=ss(aa,-aa,abs(q-.0145)-.0026)*(N[:,1]>0);C=mix(C,PET,t);C=mix(C,PET,ss(aa,-aa,q-.005)*(N[:,1]>0));C=mix(C,PET,s.line(P[:,2]-u[2],.0014,aa)*(q<.0145)*(N[:,1]>0))       # closed-iris emblem
        C=mix(C,s.SUIT*.7,s.line(P[:,2]+.004,.006,aa)*(abs(P[:,0])>J('thigh_l')[0])*(P[:,1]<J('thigh_l')[1]));return s.dirt(C,P,(.8,.76,.72),.4)
    def p_vest(s,P,N,aa):
        C=s.cloth(P,N,s.VEST);s3=s.J('spine_03')[1]
        for q in range(5):C=mix(C,s.VEST*.55,.8*s.line(P[:,1]-s.waist-.13-.030*q,.0012,aa)*(P[:,1]<s3+.10))
        f=P[:,2]>0;d=rbox(P[:,0]+.078,P[:,1]-s3-.050,.036,.013,.003);C=mix(C,CREAM,ss(aa,-aa,d)*f);C=mix(C,PET*.7,decal('GARDE',P[:,0]+.078,P[:,1]-s3-.050,.012)*f)
        d=rbox(P[:,0],P[:,1]-s3-.030,.105,.026,.006);C=mix(C,CREAM,ss(aa,-aa,d)*(~f));C=mix(C,PET*.7,decal('IRIS',-P[:,0],P[:,1]-s3-.030,.034)*(~f));C=mix(C,s.VEST*.5,s.line(P[:,0],.0014,aa)*f*(P[:,1]>s3-.02));return C
    def p_pock(s,P,N,aa):
        C=s.cloth(P,N,s.VEST*1.25);return mix(C,s.VEST*.5,s.line(P[:,1]-s.waist-.078,.0014,aa))
    def p_radio(s,P,N,aa):
        C=np.repeat(hexc('#15181B')[None],len(P),0);y=s.J('spine_03')[1]+.092;d=np.hypot(P[:,0]-.098,P[:,1]-y-.016);C=mix(C,hexc('#58F5C6'),ss(.0046,.0036,d)*(P[:,2]>.08));return mix(C,hexc('#3a4044'),s.line((P[:,1]-y+.02)%.007-.0035,.0012,aa)*(P[:,1]<y+.002)*(P[:,2]>.09))
    def p_belt(s,P,N,aa):return s.cloth(P,N,hexc('#17181B'))
    p_pouch=p_belt
    def p_buckle(s,P,N,aa):return np.repeat(hexc('#B7B09A')[None],len(P),0)
    def p_cap(s,P,N,aa):return s.cloth(P,N,s.SUIT*.86)
    def p_hband(s,P,N,aa):
        p=s.loc(P);C=s.cloth(P,N,hexc('#14242A'));q=np.hypot(p[:,0],p[:,1]-.062);f=p[:,2]>0
        C=mix(C,hexc('#E3B25C'),ss(aa,-aa,abs(q-.0105)-.0024)*f);C=mix(C,hexc('#E3B25C'),ss(aa,-aa,q-.0040)*f);return mix(C,hexc('#E3B25C'),s.line(p[:,1]-.062,.0014,aa)*(q<.0105)*f)
    def p_visor(s,P,N,aa):return mix(np.repeat(hexc('#101417')[None],len(P),0),hexc('#5b6c74'),ss(.5,1,N[:,1])*.55)
    def p_boot(s,P,N,aa):return mix(np.repeat(hexc('#1E1F22')[None],len(P),0),hexc('#4a4e54'),ss(.2,1,N[:,1])*.6)
    rigid={**Suited.rigid,'hband':'Head','visor':'Head','radio':'spine_03','belt':{'pelvis':.85,'spine_01':.15},'pock':{'spine_01':.35,'spine_02':.65}}
class Brack(Garde):
    id='brack';ARM=dict(dl=.104,bi=.086,tr=.082,el=.066,fa=.077,wr=.047)
    skelp=dict(shoulder=1.36,neck=.45,leg=1.0,torso=1.12,arm=1.06,hip=1.22,hand=1.42,foot=1.36);footp=1.36;zext=(.30,.32);topm=.36
    BD=dict(cw=.226,cd=.160,ww=.190,wd=.144,hw=.190,hd=.144,sh=.088,belly=.020);ARMR=[.112,.098,.092];LEGR=[.118,.106,.092,.092,.094];HANDR=1.44;WR=.045;neckr=.078;cuffL=1.14;girth=dict(upperarm=1.45,lowerarm=1.45,hand=1.35,thigh=1.3,calf=1.3,pelvis=1.3,spine=1.35,neck=1.45);bt=.27
    HEAD=dict(skin='#D69A78',lip='#9A5546',blush='#C8684E',hair='#4A3428',iris='#6A7A80',jaw=.053,jawr=.028,chin=.0255,chiny=-.104,face=(.066,.082,.066),cran=(.080,.080,.089),nosew=.0160,noser=.0138,nosez=.024,nosehook=.004,browt=.0084,browy=.0180,browtilt=-8,browbulge=.015,lid=.40,ew=.0172,eu=.0112,el=.0072,age=.7,stubble=.6,smile=-.002,scale=1.40)
    def bootsg(s):s.boots(top=s.bt,w=1.06,r=.088)
    def bodyskin(s):
        m,J=s.m,s.J;s.head();neck(m,J,s.neckr,k=.045);m.part('skin',.003,.014);n=J('neck_01');m.ell((0,n[1]-.055,-.012),(s.B['cw']*.62,.055,s.B['cd']*.72),k=.03)
        for i in(1,-1):arm(m,J,i,s.ARM);hand(m,J,i,s.HANDR,wr=s.WR)
    def hair(s):
        s.cap_hair(front=.034,r=(.0828,.0835,.0905));m=s.m
        for x in np.linspace(-.8,.8,6):m.chain([(np.sin(x)*.058,.034+np.cos(x)*.066,.050),(np.sin(x)*.066,.040+np.cos(x)*.082,.020),(np.sin(x)*.068,.036+np.cos(x)*.082,-.030)],[.0125,.0145,.010],n=7,k=.006)
        m.xf=None;s.moustache(.0125,.038,.026)
    def extra(s):
        m,J=s.m,s.J;ua=J('upperarm_l');g=0
        m.part('cuff')
        for i in(1,-1):
            e,h=J('lowerarm',i),J('hand',i);m.torus(lerp(e,h,.12),.082,.021,R=rot(0,0,90+4*i),k=.006);m.torus(lerp(e,h,.03),.086,.020,R=rot(0,0,90-3*i),k=.006)
        for i in(1,-1):m.part('pad.%d'%i,.002,.006);u=J('upperarm',i);m.box(u+V3(-i*.040,.098,.006),(.060,.010,.036),r=.009,R=rot(0,0,-i*9),k=0)          # epaulettes
        m.part('baton',.002,.004)
        m.cone((s.B['hw']+.036,s.by+.03,-.055),(s.B['hw']+.050,s.by-.36,-.075),.0165,.0165,k=0);m.torus((s.B['hw']+.036,s.by+.0,-.057),.0175,.006,k=.002)
    def p_baton(s,P,N,aa):return np.repeat(hexc('#17191c')[None],len(P),0)
    def p_pad(s,P,N,aa):
        u=s.J('upperarm_l')[0];C=s.cloth(P,N,hexc('#14242A'));d=abs(P[:,0])-u+.040
        for q in(-.026,-.008,.010):C=mix(C,hexc('#E3B25C'),s.line(d-q-abs(P[:,2]-.006)*.5,.0042,aa)*(N[:,1]>.3))
        return C
    rigid={**Garde.rigid,'pad':{'clavicle_$':.8,'upperarm_$':.2},'baton':{'pelvis':.55,'thigh_l':.45}}
class GardeLourd(Garde):
    armband=False
    id='garde_lourd'
    skelp=dict(shoulder=1.28,neck=.50,leg=.98,torso=1.06,arm=1.03,hip=1.18,hand=1.36,foot=1.34);footp=1.34;zext=(.30,.32);topm=.36
    BD=dict(cw=.200,cd=.146,ww=.168,wd=.132,hw=.176,hd=.134,sh=.076);ARMR=[.096,.084,.074];LEGR=[.112,.100,.086,.086,.090];HANDR=1.38;WR=.041;neckr=.064;girth=dict(upperarm=1.3,lowerarm=1.3,hand=1.3,thigh=1.25,calf=1.25,pelvis=1.25,spine=1.25,neck=1.25);bt=.25
    HEAD=dict(skin='#C78E68',scale=1.34,browt=.006,lid=.4);PAD=hexc('#35505A');headgain=1.9
    def bootsg(s):s.boots(top=s.bt,w=1.08,r=.082)
    def hair(s):
        m=s.m;m.part('helmet',.003,.010);m.xf=s.L();m.ell((0,.034,-.012),(.108,.108,.118),k=0);m.ell((0,-.030,-.020),(.100,.082,.104),k=.03);m.plane((0,-.098,0),(0,-1,0),k=.014)
        m.box((0,-.022,.130),(.080,.064,.068),r=.030,op=SUB,k=.008);m.chain([(0,.128,.040),(0,.139,-.012),(0,.112,-.078)],[.010,.012,.010],n=10,k=.014,flat=(2.0,.8),up=(0,1,.2))
        for i in(1,-1):m.cyl((i*.106,.006,-.006),.026,.010,.007,R=rot(0,0,90),k=.004)
        m.part('chin',.002,.006);m.ell((0,-.080,.052),(.070,.030,.050),k=0);m.ell((0,-.040,.02),(.084,.050,.080),op=SUB,k=.006)
        m.part('glass',.0015,.004);m.ell((0,.004,.020),(.0985,.090,.106),k=0);m.box((0,-.012,.10),(.100,.062,.090),r=.030,op=INTER,k=.008);m.ell((0,.004,.020),(.0935,.085,.101),op=SUB,k=.001);m.xf=None
    def extra(s):
        m,J=s.m,s.J;g=0
        for i in(1,-1):
            u,e,h=J('upperarm',i),J('lowerarm',i),J('hand',i);d=V3(i,0,0);t,c,f=J('thigh',i),J('calf',i),J('foot',i)
            m.part('pad.%d'%i,.003,.010);m.ell(u+d*.030+V3(0,.012,0),(.112,.108,.122),k=0);m.cyl(u+d*.030+V3(0,-.135,0),.3,.09,.01,op=SUB,k=.010);m.ell(u+d*.105+V3(0,.004,0),(.080,.100,.112),k=.012);m.torus(u+d*.075+V3(0,.02,0),.093,.012,R=rot(0,0,90),op=EMB,k=.010,h=-.006)
            m.part('farm.%d'%i,.003,.010);m.cone(lerp(e,h,.16),lerp(e,h,.80),.090,.078,k=0);m.cyl(lerp(e,h,.48),.16,abs(h[0]-e[0])*.34,.012,R=rot(0,0,90),op=INTER,k=.012);m.box(lerp(e,h,.48)+V3(0,.082,0),(.075,.012,.036),r=.010,k=.010)
            m.part('shin.%d'%i,.003,.010);q=lerp(c,f,.48);m.cone(c+V3(0,-.07,.012),lerp(c,f,.92)+V3(0,0,.018),.104,.094,k=0);m.box((c[0],q[1]-.01,.10),(.090,.150,.085),r=.03,op=INTER,k=.012);m.box((c[0],q[1]-.01,.104),(.022,.13,.018),r=.010,k=.012)
            m.part('knee.%d'%i,.003,.010);m.ell((c[0],c[1]+.012,.072),(.076,.078,.052),k=0);m.ell((c[0],c[1]+.012,.110),(.046,.050,.030),k=.012)
        m.part('chestp',.003,.012);s3=J('spine_03')[1];z=s.vz
        m.box((0,s3+.040,z-.022),(.135,.082,.040),r=.036,k=0);m.box((0,s3+.050,z-.004),(.098,.050,.036),r=.026,k=.010);m.box((0,s3-.042,z+.004),(.120,.0035,.05),r=.003,op=SUB,k=.006)
        m.part('gorg',.003,.010);n=J('neck_01');m.torus((0,n[1]+.024,-.006),1,.30,scale=(.105,.10,.108),R=rot(10,0,0),k=0)
    def x_weights(s,V,I,W,names):
        for sd in(1,-1):
            c='l' if sd>0 else 'r'
            for n,b in(('pad',{'upperarm_':.55,'clavicle_':.45}),('farm',{'lowerarm_':1}),('shin',{'calf_':1}),('knee',{'calf_':.55,'thigh_':.45})):
                k=I==names.index(f'{n}.{sd}');W[k]=0
                for bb,w in b.items():W[k,IX[bb+c]]=w
        return W
    def x_skin(s,C,P,N,aa):k=abs(P[:,0])<.30;return np.where(k[:,None],s.cloth(P,N,hexc('#1B2327'))*(1+.10*np.sin(P[:,1]*1100))[:,None],C)      # balaclava
    rigid={**Garde.rigid,'helmet':'Head','glass':'Head','chin':'Head','gorg':{'spine_03':.7,'neck_01':.3},'chestp':'spine_03'}
    def plate(s,P,N,c=None):
        c=s.PAD if c is None else c;return mix(np.repeat(np.asarray(c)[None],len(P),0),bright(c,1.8),ss(.45,1,N[:,1])*.45)
    def p_pad(s,P,N,aa):
        u=s.J('upperarm_l')[0];C=s.plate(P,N);return mix(C,CREAM,s.line(abs(P[:,0])-u-.078,.009,aa)*(N[:,1]>-.2))
    def p_farm(s,P,N,aa):return s.plate(P,N)
    p_shin=p_knee=p_chestp=p_gorg=p_chin=p_farm
    def p_helmet(s,P,N,aa):
        p=s.loc(P);C=s.plate(P,N,hexc('#28444D'));C=mix(C,CREAM,s.line(p[:,0],.0085,aa)*(p[:,1]>.075));C=mix(C,PET*.8,decal('IRIS',-p[:,0],p[:,1]-.020,.026)*(p[:,2]<-.05));return C
    def p_glass(s,P,N,aa):
        p=s.loc(P);C=mix(np.repeat(hexc('#0E1C22')[None],len(P),0),hexc('#2E6A78'),ss(-.03,.055,p[:,1])*.85);d=p[:,0]*.55+p[:,1];C=mix(C,hexc('#BFE8EA'),.75*ss(.004,.002,abs(d-.034)-.006)*(p[:,1]>-.035));C=mix(C,hexc('#BFE8EA'),.5*ss(.003,.001,abs(d-.014)-.0018)*(p[:,1]>-.035));return C
class Traqueur(Coat):
    id='traqueur';COAT=hexc('#34363D');TROU=hexc('#1E2024');GLOVE=hexc('#1B1C20')
    skelp=dict(shoulder=1.06,neck=.72,leg=1.09,torso=1.02,arm=1.06,hand=1.16,foot=1.14);footp=1.14;topm=.36
    BD=dict(cw=.158,cd=.108,ww=.124,wd=.094,hw=.138,hd=.104,sh=.056);LEGR=[.094,.080,.066,.064,.064];HANDR=1.12;WR=.030;neckr=.048;hem=.40;skirtr=(.15,.225);SARM=[.076,.065,.060];legend=.17
    HEAD=dict(scale=1.27);notch=1;headgain=1.8
    def sculpt(s):
        m,J=s.m,s.J;s.mask();n=J('neck_01');w=s.waist=J('spine_01')[1]+.01
        m.part('glove',.003,.014);
        for i in(1,-1):hand(m,J,i,s.HANDR,wr=s.WR);e,h=J('lowerarm',i),J('hand',i);m.cone(lerp(e,h,.80),lerp(e,h,.99),.046,.036,k=.012)
        s.topbottom('shirt','trou',sleeves=False);s.coat();s.coatdetail();s.extra()
        s.boots(top=.26,w=1.0,r=.060)
    def mask(s):
        m,J=s.m,s.J;S=s.H['scale'];n=J('neck_01');h=J('Head');m.part('mask',.003,.02);m.xf=s.L()
        m.ell((0,.036,-.012),(.082,.094,.096),k=0);m.ell((0,-.030,.020),(.064,.082,.070),k=.035);m.ell((0,-.088,.044),(.034,.028,.034),k=.03);m.ell((0,.0,.060),(.060,.075,.042),k=.03)
        m.chain([(0,.125,.030),(0,.040,.098),(0,-.050,.100),(0,-.108,.068)],.004,op=EMB,k=.008,h=.0035,n=12)
        # visor band
        m.part('vis',.0008,.003);m.ref('mask',.0045);m.xf=s.L();m.box((0,.006,.075),(.076,.0155,.070),r=.0150,op=INTER,k=.003);m.ell((0,.075,.0),(.2,.052,.3),op=SUB,k=.004);m.xf=None
        m.part('hood',.003,.02);m.cone((0,n[1]-.05,-.020),(0,h[1]+.05,.0),.060,.056,k=0)
        for q in range(4):m.torus((0,n[1]+.030+.021*q,-.008+.004*q),.057,.0085,k=.006)
    def coatdetail(s):
        m,J=s.m,s.J;n=J('neck_01');w=s.waist;B=s.B
        s.highcol(.050,.070)
        m.part('trim',.002,.006);m.chain([(.034,n[1]-.02,.075),(.046,J('spine_03')[1],B['cd']+.024),(.036,w+.05,B['wd']+.024),(.034,w+.005,B['wd']+.020)],[.006,.0065,.0065,.006],n=14,k=0,flat=(1.6,.7),up=(0,0,1))
        m.part('belt',.002,.006);m.torus((0,w,.002),1,.09,scale=(B['ww']+.026,.24,B['wd']+.027),k=0);m.part('buckle',.001,.003);m.box((0,w,B['wd']+.036),(.026,.022,.007),r=.006)
        for i in(1,-1):m.part('pad.%d'%i,.003,.010);u=J('upperarm',i);m.ell(u+V3(i*.012,.030,0),(.088,.056,.090),k=0);m.cyl(u+V3(0,-.110,0),.3,.09,.01,op=SUB,k=.012)
    def highcol(s,h,r):
        m=s.m;n=s.J('neck_01');m.part('hcol',.003,.008);a=np.radians(np.linspace(26,334,15))
        for q,(dy,dr) in enumerate(((0,0),(h*.5,.004),(h,.010))):m.chain([((r+dr)*1.10*np.sin(t),n[1]+.006+dy-.016*np.cos(t),-.012+(r+dr)*1.02*np.cos(t)) for t in a],.0095,k=.018 if q else 0,n=24)
    def extra(s):pass
    def emissive(s,P,I):
        return ((I==s.idx['vis'])*.92) if 'vis' in s.idx else np.zeros(len(P))
    def p_mask(s,P,N,aa):
        p=s.loc(P);c=hexc('#5C6068');C=mix(np.repeat(c[None]*.85,len(P),0),hexc('#A4AAB2'),ss(.3,1,N[:,1])*.5+.2*ss(.6,1,N[:,2]));C=mix(C,c*.35,s.line(abs(p[:,0])-.052-.25*(p[:,1]+.02)*(p[:,1]<-.02),.0012,aa)*(p[:,2]>0)*(p[:,1]<.09))
        for q in range(3):C=mix(C,c*.22,ss(aa,-aa,rbox(abs(p[:,0])-.020,p[:,1]+.062+.011*q,.010-.001*q,.0022,.002))*(p[:,2]>.03))
        return C
    def p_vis(s,P,N,aa):
        p=s.loc(P);t=np.exp(-(p[:,0]/.030)**2);return mix(np.repeat(hexc('#F0A83C')[None],len(P),0),hexc('#FFE9B0'),t*.75*ss(.012,.002,abs(p[:,1]-.006)))
    def p_hood(s,P,N,aa):return s.cloth(P,N,hexc('#1a1b1f'))
    p_shirt=p_hood
    def p_glove(s,P,N,aa):
        h=s.J('hand_l')[0];C=mix(np.repeat(s.GLOVE[None],len(P),0),hexc('#4a4c54'),ss(.3,1,N[:,1])*.5);return mix(C,hexc('#F0A83C'),s.line(abs(P[:,0])-h+.018,.0024,aa))
    def p_hcol(s,P,N,aa):return s.cloth(P,N,s.COAT*1.18)
    def p_pad(s,P,N,aa):return s.cloth(P,N,s.COAT*.86)
    def p_trim(s,P,N,aa):return np.repeat(hexc('#C98A35')[None],len(P),0)
    def p_belt(s,P,N,aa):return s.cloth(P,N,hexc('#141518'))
    def p_buckle(s,P,N,aa):return np.repeat(hexc('#C98A35')[None],len(P),0)
    def p_boot(s,P,N,aa):return mix(np.repeat(hexc('#17181B')[None],len(P),0),hexc('#464a52'),ss(.2,1,N[:,1])*.6)
    rigid={**Suited.rigid,'mask':'Head','vis':'Head','hood':{'neck_01':.7,'Head':.3},'hcol':{'spine_03':.85,'neck_01':.15},'pad':{'clavicle_$':.45,'upperarm_$':.55},'belt':{'spine_01':.8,'pelvis':.2},'buckle':{'spine_01':.8,'pelvis':.2}}
class Voss(Traqueur):
    id='voss';COAT=hexc('#26272E')
    skelp=dict(shoulder=1.14,neck=.78,leg=1.16,torso=1.06,arm=1.10,hand=1.20,foot=1.18);footp=1.18;hem=.34;skirtr=(.16,.245);topm=.38;zext=(.28,.30)
    BD=dict(cw=.168,cd=.114,ww=.128,wd=.096,hw=.142,hd=.106,sh=.060);headgain=2.1
    HEAD=dict(skin='#D9B8A6',lip='#9A6A62',blush='#B98474',hair='#D8D4CC',brow='#8A8580',iris='#C8862A',age=.5,bags=1.,jaw=.041,jawr=.020,chin=.0190,chiny=-.104,cheek=.0215,cheekx=.046,nosel=.038,nosew=.0118,noser=.0098,nosez=.0255,nosehook=.004,ew=.0180,eu=.0104,el=.0070,lid=.38,tilt=8,browt=.0052,browy=.0185,browtilt=10,browbulge=.0125,scale=1.30,face=(.0595,.082,.063))
    def mask(s):
        m,J=s.m,s.J;n=J('neck_01');h=J('Head');s.head();neck(m,J,s.neckr);s.brows()
        s.cap_hair(front=.046,low=-.146)
        for x in np.linspace(-.95,.95,8):
            a=x*.95;m.chain([(np.sin(a)*.058,.036+np.cos(a)*.066,.056),(np.sin(a)*.074,.046+np.cos(a)*.086,.010),(np.sin(a)*.078,.040+np.cos(a)*.080,-.050),(np.sin(a)*.060,.010+np.cos(a)*.052,-.102),(np.sin(a)*.040,-.050,-.100)],[.007,.0140,.0145,.0135,.004],n=12,flat=(1.25,.7),up=(np.sin(a),np.cos(a),0),k=.004)
        m.xf=None
        # half mask: nose to chin
        m.part('mask',.0015,.006);m.ref('skin',.0065);m.xf=s.L();m.ell((0,-.052,.112),(.030,.036,.018),k=.020);m.box((0,-.075,.055),(.090,.062,.075),r=.02,op=INTER,k=.004);m.ell((0,.070,.110),(.056,.098,.12),op=SUB,k=.006);m.plane((0,0,-.004),(0,0,-1),k=.006)
        for i in(1,-1):m.cyl((i*.044,-.074,.084),.0165,.014,.004,R=rot(62,0,0)@rot(0,0,-i*30),k=.004)
        m.xf=None;m.part('strap',.001,.003);m.ref('hair',.0025);m.ref('skin',.004);m.xf=s.L();m.box((0,-.028,-.045),(.12,.0085,.080),r=.004,op=INTER,k=.002);m.xf=None
        m.part('hood',.003,.02);m.cone((0,n[1]-.05,-.020),(0,n[1]+.030,-.012),.060,.058,k=0)
    def coatdetail(s):
        super().coatdetail();s.m.part('hcol');s.highcol(.085,.078)
    def extra(s):       # tuning fork hanging from the belt (left hip)
        m,B=s.m,s.B;x=B['ww']+.050;y=s.waist-.035;z=.052;s.fx=x;m.part('fork',.001,.003);a=lambda q,w,d=0:V3(x+(-w*.02)*0+d*.25,y-q,z+w)
        m.cone(a(-.04,0),a(.055,0),.0062,.0062,k=0);m.ell(a(-.045,0),.0095,k=.002);m.chain([a(.055,0),a(.068,.014),a(.092,.019),a(.225,.019)],.0062,n=8,k=.002);m.chain([a(.055,0),a(.068,-.014),a(.092,-.019),a(.225,-.019)],.0062,n=8,k=.002)
        m.part('buckle');m.torus((x-.004,y+.012,z),.012,.004,R=rot(0,0,0),k=.001)
    def emissive(s,P,I):return (I==s.idx['fork'])*.25
    def x_skin(s,C,P,N,aa):
        p=s.loc(P);d=np.hypot((p[:,0]-.0335)/1.,(p[:,1]-.0)*1.0);l=s.line((p[:,0]-.040)-(p[:,1])*-.12,.0014,aa)*(p[:,1]>.010)*(p[:,1]<.060)*(p[:,2]>.03);return mix(C,hexc('#B9857A'),.8*l)
    def p_mask(s,P,N,aa):
        p=s.loc(P);c=hexc('#3B3E46');C=mix(np.repeat(c[None],len(P),0),hexc('#8C929C'),ss(.2,1,N[:,1])*.55)
        for q in range(4):C=mix(C,hexc('#F0A83C'),ss(aa,-aa,rbox(p[:,0],p[:,1]+.040+.0105*q,.0125-.0012*q,.0021,.002))*(p[:,2]>.08))
        r=np.hypot(abs(p[:,0])-.049,p[:,1]+.080);C=mix(C,c*.3,ss(aa,-aa,abs(r-.0085)-.0016)*(p[:,2]>.05));return C
    def p_strap(s,P,N,aa):return np.repeat(hexc('#1b1c20')[None],len(P),0)
    def p_fork(s,P,N,aa):return mix(np.repeat(hexc('#D9A24A')[None],len(P),0),hexc('#FFE7B5'),ss(.2,1,N[:,2])*.6)
    rigid={**Traqueur.rigid,'strap':'Head','fork':{'pelvis':.7,'thigh_l':.3}}
CAST={c.id:c for c in(Ilan,DetenuA,DetenuB,DetenuC,Louis,Basile,Nour,Milo,Soline,Carrel,Emeri,Garde,GardeLourd,Traqueur,Voss,Brack)}
