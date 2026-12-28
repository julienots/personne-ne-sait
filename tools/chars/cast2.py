"""open world additions: the Fantome (Ilan hooded) and two mountain villagers"""
from cast import *
from cast import CAST
def yw(s,V):return (V[:,1]-s.O[1])/s.H['scale']
class IlanCapuche(Ilan):
    id='ilan_capuche';HANDR=1.26;WR=.042;neckr=.072;ARMR=[.130,.112,.070];cuffL=1.92;HOOD=hexc('#26343E');SCARF=hexc('#2E8C90');topm=.40;zext=(.34,.30)
    def sculpt(s):
        m,J=s.m,s.J;s.bodyskin(.6);s.brows();n=J('neck_01');p=J('pelvis')[1];s3=J('spine_03')[1];B=s.B;w=s.waist=J('spine_01')[1]+.01
        # fringe showing under the hood
        s.cap_hair(front=.040);
        for az0,az1,e1,o in((-46,-34,26,.010),(-24,-8,30,.016),(-4,20,27,.018),(20,44,18,.012)):lock(m,[(az0*.6,72,.004),(az0,54,.010),(az0*.7+az1*.3,42,.016),(az1,e1,o)],[.011,.0185,.0165,.0030],n=9,k=.004,flat=(1.3,.7))
        m.xf=None
        # trousers and hanging sleeves of the jumpsuit
        m.part('suit',.003,.03);m.ell((0,p+.022,-.006),(.156,.105,.121),k=0);seat(m,J,B,.012)
        for i in(1,-1):trousers(m,J,i,s.LEG,end=.125,seed=1)
        slab(m,J);m.plane((0,p-.012,0),(0,1,0),k=.01)
        kz=.118;ky=p+.048;s.ky=ky-.030;s.kz=kz;m.part('knot',.002,.012)
        m.chain([(-.014,ky-.075,kz-.016),(-.034,ky-.118,kz+.016),(-.048,ky-.180,kz+.012),(-.056,ky-.262,kz-.002)],[.018,.027,.031,.033],n=9,flat=(1,.50),up=(0,0,1),k=0)
        m.chain([(.014,ky-.075,kz-.016),(.038,ky-.116,kz+.016),(.050,ky-.158,kz+.014),(.064,ky-.220,kz+.0)],[.018,.026,.030,.032],n=9,flat=(1,.50),up=(0,0,1),k=.006)
        # hoodie
        m.part('hoodie',.003,.03);torso(m,J,B,.016);ua=J('upperarm_l');m.ell((0,w+.035,.004),(B['ww']+.050,.200,B['wd']+.046),k=.05)
        for i in(1,-1):   # les masses se devinent sous le molleton
            m.ell((i*B['cw']*.46,s3+.052,B['cd']*.68),(B['cw']*.55,.092,B['cd']*.50),R=rot(0,i*20,i*7),k=.024);m.ell((i*B['cw']*.84,s3-.020,-B['cd']*.32),(B['cw']*.38,.165,B['cd']*.60),R=rot(0,0,-i*15),k=.04)
            m.cone((i*.040,n[1]+.030,-.034),(i*ua[0]*.80,ua[1]+.044,-.036),.050,.058,k=.04)
            u,e,h=J('upperarm',i),J('lowerarm',i),J('hand',i);m.ell(lerp(u,e,.10)+V3(0,.016,0),(.118,.124,.136),k=.012);m.ell(lerp(u,e,.62)+V3(0,.014,.036),(.100,.094,.088),k=.022);m.ell(lerp(u,e,.52)+V3(0,-.030,-.046),(.115,.090,.084),k=.022);m.ell(lerp(e,h,.24),(.090,.090,.090),k=.022)
        m.ell((0,p+.040,-.006),(B['hw']+.030,.150,B['hd']+.032),k=.05);seat(m,J,B,.027)
        for i in(1,-1):t=J('thigh',i);m.ell((t[0],p-.030,.002),(.112,.13,.118),k=.04)
        for i in(1,-1):sleeve(m,J,i,0,s.cuffL-.02,s.ARMR,folds=1.35,seed=3+i)
        m.plane((0,p-.045,0),(0,-1,0),k=.014)
        m.noise(.0075,(.12,.036,.12),(0,w+.02,0),(.24,.12,.22),rot(0,0,12),True,3);m.noise(.0045,(.10,.042,.12),(0,s3,0),(.24,.14,.22),rot(0,0,-22),True,6)
        m.box((0,w-.030,B['wd']+.008),(.100,.060,.036),r=.034,k=.034)                                   # kangaroo pocket
        for i in(1,-1):m.cone((i*.112,w-.070,B['wd']+.045),(i*.084,w+.012,B['wd']+.060),.012,.012,op=SUB,k=.008)
        m.part('rib',.002,.01);m.torus((0,p-.040,-.008),1,.135,scale=(B['hw']+.036,.17,B['hd']+.026),k=0)
        for i in(1,-1):e,h=J('lowerarm',i),J('hand',i);m.cyl(lerp(e,h,s.cuffL-1),s.ARMR[2]-.006,.022,.012,R=rot(0,0,90),k=.001)
        # hood
        m.part('capu',.003,.02);m.xf=s.L();c=np.array([0,.036,-.008]);r=np.array([.111,.116,.128])
        m.ell(c,r,k=0);m.ell((0,-.060,-.026),(.096,.085,.098),k=.04);m.ell((0,.070,-.105),(.046,.046,.052),k=.05)
        o=lambda a,q=1:np.array([.070*np.sin(a)*q,-.014+.094*np.cos(a)*q]);pts=[]
        for a in np.linspace(0,2*np.pi,19):x,y=o(a);pts.append((x,y,c[2]+r[2]*np.sqrt(max(.08,1-(x/r[0])**2-((y-c[1])/r[1])**2))))
        m.ell((0,-.014,.128),(.0705,.095,.110),op=SUB,k=.012);m.chain(pts,.0085,n=30,k=.010);m.noise(.0040,(.05,.05,.05),(0,.03,-.05),.14,None,True,2);m.xf=None
        m.torus((0,n[1]+.016,-.012),.078,.026,R=rot(12,0,0),scale=(1.12,.9,1.),k=.03);m.noise(.005,(.07,.026,.07),(0,n[1]+.015,0),(.14,.06,.14),rot(0,0,8),True,4)
        for i in(1,-1):m.chain([(i*.034,n[1]-.004,.082),(i*.040,n[1]-.060,.118),(i*.036,n[1]-.120,.132+.0)],[.0042,.0042,.0058],n=7,k=.002)  # draw strings
        # scarf: nose to chin, wrapped, two tails on the back
        m.part('scarf',.002,.012);m.ref('skin',.0085);m.xf=s.L();m.ell((0,-.044,.094),(.036,.038,.030),k=.026);m.ell((0,-.080,.066),(.052,.036,.040),k=.03);m.box((0,-.085,.050),(.090,.066,.090),r=.02,op=INTER,k=.004)
        m.ell((0,.066,.122),(.066,.090,.13),op=SUB,k=.006);m.noise(.0048,(.075,.017,.075),(0,-.07,.06),(.09,.06,.09),rot(0,0,9),True,7);m.xf=None
        m.torus((0,n[1]+.034,.004),.064,.024,R=rot(-8,0,5),scale=(1.08,.9,1.12),k=.014);m.torus((0,n[1]+.006,.012),.070,.021,R=rot(-16,0,-6),scale=(1.1,.9,1.14),k=.010)
        m.part('tail',.002,.006);z=-B['cd']-.050
        m.chain([(.050,n[1]+.020,-.085),(.074,n[1]-.040,z-.028),(.082,n[1]-.150,z-.034),(.070,n[1]-.270,z-.020),(.080,n[1]-.350,z-.018)],[.020,.032,.036,.038,.036],n=16,flat=(1.,.34),up=(0,0,1),k=0)
        m.chain([(.030,n[1]+.016,-.090),(.024,n[1]-.050,z-.040),(.030,n[1]-.140,z-.044),(.016,n[1]-.235,z-.030)],[.018,.028,.032,.031],n=13,flat=(1.,.34),up=(0,0,1),k=.003);m.noise(.004,(.03,.10,.03),(.05,n[1]-.18,z),(.09,.2,.09),None,True,5)
        s.boots(top=.17,w=1.04,r=.062)
    rigid={**Ilan.rigid,'scarf':'Head','tail':{'spine_03':.85,'spine_02':.15}}
    def x_weights(s,V,I,W,names):
        for nm in('capu','scarf'):
            k=I==names.index(nm);y=yw(s,V[k]);h=ss(-.170,-.115,y);d=ss(-.150,-.215,y);W[k]=0;W[k,IX['Head']]=h;W[k,IX['neck_01']]=(1-h)*(1-d);W[k,IX['spine_03']]=(1-h)*d
        return W
    def p_hoodie(s,P,N,aa):
        C=s.cloth(P,N,s.HOOD,.08);J=s.J;ua=J('upperarm_l');k=s.HOOD*.5;x=abs(P[:,0]);C=mix(C,k,.8*s.line(x-ua[0]+.006,.0012,aa)*(P[:,1]>ua[1]-.2))
        f=(P[:,2]>0)&(x<ua[0]);d=rbox(P[:,0],P[:,1]-s.waist+.030,.098,.060,.03);C=mix(C,k,.8*s.line(d,.0013,aa)*f);C=s.stitch(C,(d+.006)+(~f)*1,P[:,0]+P[:,1],aa,bright(s.HOOD,1.7))
        return mix(C,bright(s.HOOD,1.35),.4*ss(.4,1,N[:,1]))
    def p_capu(s,P,N,aa):
        p=s.loc(P);C=s.cloth(P,N,s.HOOD*1.06,.08);C=mix(C,s.HOOD*.5,.8*s.line(p[:,0],.0014,aa)*((p[:,2]<.06)|(p[:,1]>.10)));C=mix(C,bright(s.HOOD,1.5),.45*ss(.3,1,N[:,1]))
        x=abs(p[:,0])-.0*p[:,1];C=mix(C,CREAM*.92,ss(.0062,.0052,np.minimum(abs(abs(P[:,0])-.037),1))*(P[:,2]>.10)*(P[:,1]<s.J('neck_01')[1]-.022));return C
    def p_rib(s,P,N,aa):
        a=np.where(abs(P[:,0])>s.J('upperarm_l')[0],np.arctan2(P[:,1]-s.J('hand_l')[1],P[:,2]-s.J('hand_l')[2])*.055,np.arctan2(P[:,0],P[:,2])*.15);return s.cloth(P,N,s.HOOD*.82)*(1+.16*np.sin(a*2*np.pi/.0085))[:,None]
    def p_scarf(s,P,N,aa):
        C=s.cloth(P,N,s.SCARF,.09);t=P[:,1]*1.+P[:,0]*.12;C=mix(C,s.SCARF*.72,.55*ss(-.3,.3,np.sin(t*2*np.pi/.042)));return mix(C,bright(s.SCARF,1.35),.4*ss(.3,1,N[:,1]))
    def p_tail(s,P,N,aa):
        C=s.cloth(P,N,s.SCARF*.96,.09);y=P[:,1]-s.J('neck_01')[1];lo=np.where(P[:,0]>.048,-.330,-.215)
        for d in(.030,.046):C=mix(C,CREAM,ss(.0042+aa,.0042-aa,abs(y-lo-d)))
        return C
class VillageoisA(Inmate):
    """old shepherd: wool bonnet, grey beard, sheepskin waistcoat, checked shirt, corduroy trousers"""
    id='villageois_a';SUIT=hexc('#5F4A37');SH=hexc('#A8433A');GI=hexc('#96683F');FUR=hexc('#EFE3CB');topm=.36
    skelp=dict(shoulder=1.05,neck=.58,leg=.93,torso=1.02,hand=1.20,foot=1.18);footp=1.18;ARMR=[.076,.066,.058];HANDR=1.18;WR=.032;neckr=.054;cuffL=1.90;legend=.20;infl=.010
    BD=dict(cw=.164,cd=.118,ww=.156,wd=.118,hw=.150,hd=.114,sh=.060,belly=.028)
    HEAD=dict(skin='#CE9470',lip='#9A5A4A',blush='#C8664C',hair='#A9A49A',brow='#8E887C',iris='#5A7F92',age=.9,bags=.5,jaw=.044,jawr=.023,nosel=.035,nosew=.0145,noser=.0145,nosez=.026,cheek=.026,browt=.0078,browy=.0215,browtilt=-3,browbulge=.012,lid=.30,ear=1.1,smile=.003)
    def sculpt(s):
        m,J,B=s.m,s.J,s.B;s.bodyskin(.6);s.brows();n=J('neck_01');p=J('pelvis')[1];ua=J('upperarm_l')
        s.cap_hair(front=.036);m.xf=None;s.beard(.9,.020,1.2,lumps=.0055)
        m.part('cap',.002,.008);m.xf=s.L();m.ell((0,.066,-.018),(.0935,.092,.1020),k=0);m.ell((.010,.140,-.050),(.040,.030,.044),k=.05);m.plane((0,.040,0),(0,-1,.12),k=.006)
        m.torus((0,.050,-.014),1,.150,scale=(.0890,.125,.0965),R=rot(-8,0,0),k=.006);m.noise(.0030,(.05,.03,.05),(0,.11,0),.12,None,True,3);m.xf=None
        s.topbottom('shirt','suit');s.collarcut();s.creases('shirt');s.cuffs(leg=False);s.collar()
        # waistcoat
        w=s.waist;t=.026;m.part('gilet',.003,.03);torso(m,J,B,t);m.ell((0,p+.030,-.006),(B['hw']+.040,.14,B['hd']+.038),k=.04)
        for i in(1,-1):m.ell((i*(ua[0]+.012),ua[1]-.005,-.02),(.070,.100,.25),op=SUB,k=.012)
        m.box((0,p+.30,0),(ua[0]*.95,.345,.3),r=.03,op=INTER,k=.012);m.ell((0,n[1]+.03,.02),(s.neckr+.034,.075,.10),op=SUB,k=.012)
        front=[(0,n[1]+.02,.08),(0,n[1]-.10,.13),(0,w,.17),(0,p-.06,.17)];m.chain(front,[.040,.034,.034,.052],op=SUB,k=.014,n=12,flat=(1,1.7),up=(0,0,1));m.noise(.004,(.11,.04,.11),(0,w,0),(.24,.13,.22),rot(0,0,14),True,9)
        m.part('fur',.003,.016);g=0;z=B['cd']+t
        for i in(1,-1):
            m.chain([(i*.036,n[1]+.026,-.096),(i*.094,n[1]+.022,-.020),(i*.090,n[1]-.024,.058),(i*.052,n[1]-.105,z-.014),(i*.044,w+.02,B['wd']+t+.022),(i*.056,p-.035,B['hd']+.040)],[.017,.022,.023,.020,.018,.019],n=20,k=g,flat=(1.15,.85),up=(0,0,1));g=.004
            m.torus((i*(ua[0]-.028),ua[1]-.012,-.006),1,.17,scale=(.094,.105,.078),R=rot(0,0,90+8*i)@np.eye(3),k=.004)
        m.torus((0,p-.040,-.006),1,.115,scale=(B['hw']+.036,.16,B['hd']+.034),k=.004);m.chain([(-.04,n[1]+.026,-.096),(0,n[1]+.028,-.102),(.04,n[1]+.026,-.096)],.018,n=4,k=.004);m.box((0,p-.03,.175),(.040,.09,.05),op=SUB,k=.01);m.noise(.0062,(.024,.024,.024),(0,w,0),.5,None,False,8)
        # wool socks turned over the boots
        m.part('sock',.002,.010);g=0
        for i in(1,-1):f=J('foot',i);m.torus((f[0],s.legend+.006,f[2]+.002),.072,.0165,k=g);g=.002
        s.boots(top=.20,w=1.04,r=.068)
    rigid={**Suited.rigid,'cap':'Head'}
    def x_weights(s,V,I,W,names):
        k=I==names.index('sock');W[k]=0;W[k&(V[:,0]>0),IX['calf_l']]=1;W[k&(V[:,0]<0),IX['calf_r']]=1;return W
    def uv(s,P):
        arm=abs(P[:,0])>s.J('upperarm_l')[0];h=s.J('lowerarm_l');return np.where(arm,P[:,0],P[:,1]),np.where(arm,np.arctan2(P[:,1]-h[1],P[:,2]-h[2])*.065,np.arctan2(P[:,0],P[:,2])*.15)
    def p_shirt(s,P,N,aa):
        C=s.cloth(P,N,s.SH);u,v=s.uv(P);g=.046
        for q in(u,v):C=mix(C,s.SH*.38,.55*ss(.010+aa,.010-aa,abs(q%g-g/2)));C=mix(C,CREAM,.55*ss(.0016+aa,.0016-aa,abs((q+.012)%g-g/2)))
        return C
    p_cuff=p_shirt
    p_col=p_shirt
    def p_suit(s,P,N,aa):
        C=s.cloth(P,N,s.SUIT);a=abs(P[:,0])-s.J('thigh_l')[0];C=C*(1+.10*np.sin(np.arctan2(a,P[:,2])*.075*2*np.pi/.0075))[:,None];kn=s.J('calf_l')[1];d=rbox(a,P[:,1]-kn,.046,.058,.02);f=P[:,2]>0
        C=mix(C,s.SUIT*.74,ss(aa,-aa,d)*f);C=s.stitch(C,(d+.005)+(~f)*1,a+P[:,1],aa,hexc('#C9A77A'));return s.dirt(C,P,(.78,.74,.68))
    def p_gilet(s,P,N,aa):
        C=s.cloth(P,N,s.GI);n=.5+.5*np.sin(P[:,0]*47+np.sin(P[:,1]*39)*2)*np.sin(P[:,1]*31+P[:,2]*44);C=C*(.90+.16*n)[:,None];f=P[:,2]>0
        for i in(1,-1):d=rbox(P[:,0]-i*.112,P[:,1]-s.waist+.030,.034,.034,.008);C=mix(C,s.GI*.55,s.line(d,.0014,aa)*f);C=s.stitch(C,(d+.006)+(~f)*1,P[:,0]+P[:,1],aa,CREAM)
        C=mix(C,s.GI*.55,.8*s.line(P[:,0],.0014,aa)*(~f));C=s.stitch(C,abs(P[:,0])-.010+f*1,P[:,1],aa,CREAM);return C
    def p_fur(s,P,N,aa):
        n=np.sin(P[:,0]*260+np.sin(P[:,1]*170)*2)*np.sin(P[:,1]*240+np.sin(P[:,2]*190)*2);return np.repeat(s.FUR[None],len(P),0)*(.95+.08*n)[:,None]
    def p_sock(s,P,N,aa):return s.cloth(P,N,hexc('#D8CDB4'))*(1+.12*np.sin(np.arctan2(P[:,2],abs(P[:,0])-s.J('foot_l')[0])*30))[:,None]
    def p_cap(s,P,N,aa):
        p=s.loc(P);a=np.arctan2(p[:,0],p[:,2]+.014);c=hexc('#3E5B66');C=s.cloth(P,N,c)*(1+.13*np.sin(a*46))[:,None];b=ss(.082,.079,p[:,1]+.14*p[:,2]);C=mix(C,s.cloth(P,N,hexc('#D9CBAC'))*(1+.12*np.sin(a*46))[:,None],b*ss(.060,.063,p[:,1]+.14*p[:,2]));return C
class VillageoisB(Suited):
    """mountain woman: pompom bonnet, braid, patterned jumper, roll neck, lined boots"""
    id='villageois_b';SUIT=hexc('#3E4A3C');KN=hexc('#2F6B70');CR=hexc('#F0E4CA');OC=hexc('#D0813A');topm=.38
    skelp=dict(shoulder=.91,neck=.70,leg=.94,torso=.95,arm=.92,hand=1.06,foot=1.10);footp=1.10
    BD=dict(cw=.138,cd=.100,ww=.116,wd=.092,hw=.148,hd=.110,sh=.046,bust=.024);ARMR=[.072,.066,.062];LEGR=[.096,.084,.070,.066,.066];HANDR=1.0;WR=.026;neckr=.042;cuffL=1.90;legend=.22;infl=.016
    HEAD=dict(skin='#E8B492',lip='#B45E52',blush='#D8705A',hair='#7E4A28',iris='#6A8A4A',fem=1,lash=.8,full=1.,jaw=.033,jawr=.0185,chin=.0158,chiny=-.089,cheek=.0240,ew=.0205,eu=.0134,el=.0088,lid=.18,tilt=6,nosel=.0275,nosew=.0118,noser=.0112,nosez=.0195,bridge=.0060,lipu=.0048,lipl=.0064,mouthw=.0215,browt=.0044,browy=.0240,browtilt=8,browbulge=.007,cran=(.077,.085,.090),face=(.0590,.076,.063),smile=.0042,freckle=.6)
    def sculpt(s):
        m,J,B=s.m,s.J,s.B;s.bodyskin(.6);s.brows();n=J('neck_01');p=J('pelvis')[1]
        s.cap_hair(front=.052,r=(.0825,.0875,.092),low=-.150)
        for i in(1,-1):
            for a0,e0,a1,e1,a2,e2,w in((6,50,44,30,92,0,.0165),(12,62,64,44,112,4,.018)):lock(m,[(i*a0,e0,.002),(i*a1,e1,.007),(i*a2,e2,.007),(i*150,-22,.006)],[.007,w,w,.011],k=.004,flat=(1.5,.5),n=12)
            m.chain([(i*.062,.046,.050),(i*.0745,.010,.048),(i*.0715,-.040,.046)],[.0050,.0080,.0012],n=8,k=.003,flat=(1.4,.6),up=(i,0,.4))
        m.xf=None
        # braid over the left shoulder
        m.part('tail',.002,.005);A=s.O+s.H['scale']*V3(.030,-.050,-.095);Q=[A,V3(.088,n[1]+.035,-.066),V3(.118,n[1]-.005,.010),V3(.100,n[1]-.085,B['cd']+.040),V3(.090,n[1]-.200,B['cd']+.050)]
        from scipy.interpolate import CubicSpline;cs=CubicSpline(np.linspace(0,1,5),np.array(Q));g=0
        for q in range(11):
            t=q/11;c=cs(t);d=cs(t,1);d/=np.linalg.norm(d);sd=np.cross(d,V3(.3,.2,1));sd/=np.linalg.norm(sd);e=(1 if q%2 else -1);r=.0205*(1-.25*t);m.cone(c-sd*e*.012,c+sd*e*.008+d*.032,r,r*.72,k=g);g=.004
        m.chain([cs(.98),cs(1.0)-V3(0,.02,0),cs(1.0)-V3(0,.052,.004)],[.009,.018,.003],n=6,k=.004)
        m.part('band',.002,.004);m.torus(cs(.985),.010,.0065,k=0)
        # bonnet
        m.part('cap',.002,.008);m.xf=s.L();m.ell((0,.066,-.020),(.0955,.094,.1035),k=0);m.plane((0,.046,0),(0,-1,.20),k=.006);m.torus((0,.056,-.016),1,.155,scale=(.0905,.125,.0980),R=rot(-12,0,0),k=.006);m.xf=None
        m.part('pom',.004,.01);m.xf=s.L();m.ell((0,.176,-.036),.033,k=0);m.noise(.0055,(.012,.012,.012),(0,.176,-.036),.06,None,False,4);m.xf=None
        # jumper
        s.topbottom('knit','suit');m.part('knit');w=s.waist;m.ell((0,p+.030,-.006),(B['hw']+.024,.125,B['hd']+.026),k=.04);m.plane((0,p-.045,0),(0,-1,0),k=.014);m.noise(.0060,(.11,.036,.11),(0,w,0),(.22,.12,.2),rot(0,0,14),True,5)
        m.part('rib',.002,.01);m.torus((0,p-.036,-.006),1,.115,scale=(B['hw']+.016,.17,B['hd']+.018),k=0)
        for i in(1,-1):e,h=J('lowerarm',i),J('hand',i);m.cyl(lerp(e,h,s.cuffL-1),s.ARMR[2]-.008,.022,.012,R=rot(0,0,90),k=.001)
        for y,r in((.024,.058),(.046,.055)):m.torus((0,n[1]+y,-.010+(y-.02)*.35),1,.32,scale=(r*1.0,.060,r*1.06),R=rot(-8,0,0),k=.006)
        m.part('sock',.002,.010);g=0
        for i in(1,-1):f=J('foot',i);m.torus((f[0],s.legend+.022,f[2]+.002),.060,.022,k=g);g=.002
        m.noise(.0055,(.022,.022,.022),(0,s.legend+.02,0),.3,None,False,8)
        s.boots(top=.235,w=.98,r=.060)
    rigid={**Suited.rigid,'cap':'Head','pom':'Head','band':'spine_03'}
    def x_weights(s,V,I,W,names):
        k=I==names.index('sock');W[k]=0;W[k&(V[:,0]>0),IX['calf_l']]=1;W[k&(V[:,0]<0),IX['calf_r']]=1
        k=I==names.index('tail');n=s.J('neck_01')[1];t=ss(n+.075,n+.01,V[k,1]);W[k]=0;W[k,IX['Head']]=1-t;W[k,IX['spine_03']]=t
        k=I==names.index('rib');y=V[k,1];u=y>n;W[k]=np.where(u[:,None],0,W[k]);W[np.where(k)[0][u],IX['neck_01']]=.7;W[np.where(k)[0][u],IX['spine_03']]=.3;return W
    def rows(s,P):
        arm=abs(P[:,0])>s.J('upperarm_l')[0]+.02;h=s.J('lowerarm_l');return arm,np.where(arm,np.arctan2(P[:,1]-h[1],P[:,2]-h[2])*.066,np.arctan2(P[:,0],P[:,2])*.15)
    def p_knit(s,P,N,aa):
        arm,a=s.rows(P);n=s.J('neck_01');C=s.cloth(P,N,s.KN)*(1+.05*np.sin(a*2*np.pi/.010)+.04*np.sin((P[:,1]+P[:,0])*2*np.pi/.008))[:,None]
        r=np.hypot(np.hypot(P[:,0],P[:,2]),1.1*(P[:,1]-n[1]-.03));th=np.arctan2(P[:,0],P[:,2]);r=np.where(arm,9,r);z=abs(((th*8/np.pi)%1)-.5)*2   # yoke
        C=mix(C,s.CR,ss(aa,-aa,abs(r-.198)-.0045));C=mix(C,s.CR,ss(aa,-aa,abs(r-.172-.020*(z-.5))-.0060));C=mix(C,s.OC,ss(aa,-aa,abs(r-.140)-.0060));C=mix(C,s.CR,ss(aa*2,-aa,abs(r-.122)-.0040)*(np.sin(th*32)>0))
        u=abs(P[:,0])-(s.J('hand_l')[0]-.085)
        for d,c in((u,s.CR),(u+.024,s.OC),(u+.048,s.CR)):C=mix(C,c,ss(aa,-aa,abs(d)-.0050)*arm)
        y=P[:,1]-s.J('pelvis')[1]-.020;y=np.where(arm,9,y);z=abs(((a/.15*10/np.pi)%1)-.5)*2;C=mix(C,s.CR,ss(aa,-aa,abs(y-.014*(z-.5))-.0052));C=mix(C,s.OC,ss(aa,-aa,abs(y-.030)-.0042));return C
    def p_rib(s,P,N,aa):arm,a=s.rows(P);return s.cloth(P,N,s.KN*.78)*(1+.16*np.sin(a*2*np.pi/.0095))[:,None]
    def p_suit(s,P,N,aa):return s.dirt(s.seams(s.cloth(P,N,s.SUIT),P,N,aa,s.SUIT,stripes=False,mark=False),P,(.8,.76,.7))
    def p_sock(s,P,N,aa):return s.cloth(P,N,s.CR)
    def p_cap(s,P,N,aa):
        p=s.loc(P);a=np.arctan2(p[:,0],p[:,2]+.014);q=p[:,1]+.2*p[:,2];C=s.cloth(P,N,s.OC)*(1+.12*np.sin(a*44))[:,None];z=abs(((a*7/np.pi)%1)-.5)*2;C=mix(C,s.CR,ss(.001,-.001,abs(q-.102-.012*(z-.5))-.0045));return mix(C,s.KN*(1+.0*a[:,None]),ss(.083,.081,q)*.0+ss(.074,.073,q))
    def p_pom(s,P,N,aa):n=np.sin(P[:,0]*300)*np.sin(P[:,1]*280+P[:,2]*260);return np.repeat(s.CR[None],len(P),0)*(.95+.09*n)[:,None]
    def p_tail(s,P,N,aa):return s.hairpaint(P,N,hexc(s.H['hair']))*(.94+.10*np.sin((P[:,1]-P[:,0]*.5)*900))[:,None]
    def p_band(s,P,N,aa):return s.cloth(P,N,s.OC)
CAST.update({c.id:c for c in(IlanCapuche,VillageoisA,VillageoisB)})
