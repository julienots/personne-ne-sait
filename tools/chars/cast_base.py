"""shared blocks of the cast: base class, jumpsuit, beard, glasses, hair"""
import numpy as np
from sdf import *
from head import *
from body import *
from skel import skeleton,IX
from PIL import Image,ImageDraw,ImageFont
OCRE=hexc('#C8672E');CREAM=hexc('#EFE2C6');PET=hexc('#1B3A42');DARK=hexc('#2A2B30');BOOT=hexc('#3A2E2A')
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
_txt={}
def text_mask(t):
    if t not in _txt:
        f=ImageFont.truetype(FONT,160);b=f.getbbox(t);im=Image.new('L',(b[2]-b[0]+40,b[3]-b[1]+40),0)
        ImageDraw.Draw(im).text((20-b[0],20-b[1]),t,font=f,fill=255);_txt[t]=np.asarray(im)/255.
    return _txt[t]
def decal(t,u,v,h):
    """text of cap height h centred at u=0,v=0 (u to the reader's right)"""
    M=text_mask(t);H,W=M.shape;s=(H-40)/h
    x=np.clip(u*s+W/2,0,W-1).astype(int);y=np.clip(H/2-v*s,0,H-1).astype(int);return M[y,x]

class Char:
    id='x';skelp={};BD={};HEAD={}
    footp=1.08
    tris=7600;headgain=2.1;handgain=1.35;topm=.32;zext=(.24,.27);girth={};wsmooth=5
    rigid={}      # part name -> bone (or {bone:weight})
    def emissive(s,P,I): return np.zeros(len(P))
    def weights(s,V,I,W,names):
        for p,n in enumerate(names):
            q=n.split('.')[0]
            b=s.rigid.get(n,s.rigid.get(q,'Head' if q in('hair','brow','beard','glasses','cap') else None))
            if b is None:continue
            k=I==p;W[k]=0
            for bn,w in(b if isinstance(b,dict) else {b:1}).items():
                bn=bn.replace('$','l' if n.endswith('.1') else 'r');W[k,IX[bn]]=w
        return s.x_weights(V,I,W,names)
    def x_weights(s,V,I,W,names):return W
    def __init__(s):
        s.T=skeleton(**s.skelp);s.J=Rig(s.T);s.H=dict(HD);s.H.update(s.HEAD)
        if s.H['brow'] is None:s.H['brow']=s.H['hair']
        s.B=dict(pec=.030,cw=.158,cd=.112,ww=.128,wd=.098,hw=.146,hd=.108,sh=.056);s.B.update(s.BD)
        s.O=s.J('Head')+np.array([0,.128*s.H['scale'],.014])
        s.m=Model();s.sculpt();s.m.build();s.idx={n:i for i,n in enumerate(s.m.parts)}
        s.cache={}
    def loc(s,P): return (P-s.O)/s.H['scale']
    # ---- generic paint
    def paint(s,P,I,N,aa=.0008):
        C=np.full((len(P),3),.5);names=s.m.parts
        for i in np.unique(I):
            k=I==i;C[k]=np.clip(getattr(s,'p_'+names[i].split('.')[0])(P[k],N[k],aa),0,1)
        return C
    def p_skin(s,P,N,aa):
        p=s.loc(P);sk=hexc(s.H['skin']);C=paint_skin(s.H,p,N,aa/s.H['scale'])
        # body skin: pinker elbows / knuckles / shoulders
        out=p[:,1]<-.125;x=abs(P[:,0])
        b=np.repeat(sk[None],len(P),0)
        for n,r in(('lowerarm_l',.045),('index_02_l',.012),('middle_02_l',.012),('ring_02_l',.012),('pinky_02_l',.012),('middle_01_l',.03)):
            q=s.J(n);b=mix(b,hexc(s.H['blush']),.30*np.exp(-((x-q[0])/r)**2))
        b=mix(b,sk*np.array([1.05,1.04,1.0]),.5*ss(0,.9,N[:,1]))
        # nails
        w=ss(-.128,-.140,p[:,1]);w=np.where(x>.3,1,w)
        C=mix(C,b,w)
        for f in('index','middle','ring','pinky'):
            c,b2=s.J(f+'_03_l'),s.J(f+'_02_l');e=c+(c-b2)*(.62 if f!='pinky' else .75)
            d=np.sqrt(((x-e[0])/.0085)**2+((P[:,2]-e[2])/.0072)**2);C=mix(C,mix(sk,np.array([1,.86,.80]),.55),ss(1.05,.9,d)*(N[:,1]>.35)*.9)
        return s.x_skin(C,P,N,aa)
    def x_skin(s,C,P,N,aa):return C
    def p_brow(s,P,N,aa):return np.repeat(hexc(s.H['brow'])[None],len(P),0)
    def p_hair(s,P,N,aa):return s.hairpaint(P,N,hexc(s.H['hair']))
    def p_beard(s,P,N,aa):return s.hairpaint(P,N,hexc(s.H.get('beardc',s.H['hair'])),(0,1,0))
    def hairpaint(s,P,N,c,ax=None):
        p=s.loc(P);a=np.arctan2(p[:,0],p[:,2]+.02);ph=a*26+np.sin(p[:,1]*18+a*2)*.6
        st=.6*np.sin(ph)+.4*np.sin(2.3*ph+1.)
        gl=np.exp(-((N[:,1]-.62)/.22)**2)*.17*(1+.5*st)
        return c[None]*(1+.08*st)[:,None]+gl[:,None]*(c*.9+np.array([.10,.09,.08]))
    def p_boot(s,P,N,aa):
        c=mix(np.repeat(BOOT[None],len(P),0),BOOT*1.35,ss(.2,1,N[:,1])*.7)
        return c
    def p_sole(s,P,N,aa):return np.repeat(hexc('#1d1a1b')[None],len(P),0)
    def cloth(s,P,N,c,amt=.05):
        n=np.sin(P[:,0]*900)*np.sin(P[:,1]*900+P[:,2]*900)
        return np.repeat(np.asarray(c)[None],len(P),0)*(1+amt*.35*n)[:,None]
    def line(s,d,w,aa):return ss(w+aa,w-aa,abs(d))
    def stitch(s,C,d,t,aa,c,off=.0):
        """dashed stitching: d distance to line, t coordinate along it"""
        return mix(C,c,ss(.0013+aa,.0013-aa,abs(d))*ss(-.2,.2,np.sin(t*2*np.pi/.012))*.7)
    # ---- blocks
    def head(s,**k): sculpt(s.m,s.H,s.O);
    def brows(s): brow_geo(s.m,s.H,s.O)
    def L(s): return (s.O,s.H['scale'],np.eye(3))
    def boots(s,**k):
        s.m.part('boot',.002,.01)
        for i in(1,-1):
            s.m.part('boot.%d'%i,.002,.01);boot(s.m,s.J,i,foot=s.footp,**k)
            s.m.part('sole.%d'%i,.0015,.006);sole(s.m,s.J,i,foot=s.footp,w=k.get('w',1))

def hair_clump(m,pts,r,flat=(1.25,.7),up=None,k=.006,n=9,tip=.16):
    r=np.array([.55,1,.86,tip])*r if len(pts)==4 else np.array([.7,1,tip])*r
    m.chain(pts,r,n=n,flat=flat,up=up,k=k)

def tufts(m,seed,rows,flow=(.2,1.),r=.021,lift=.5,rad=(.083,.086,.090),c=(0,.046,-.018),k=.007,wid=1.15,side=1,jit=.25):
    """short tousled hair: overlapping pointed tufts. rows=(z, y, count, length) from the back to the front, in the head frame"""
    rng=np.random.default_rng(seed);c=np.array(c);rad=np.array(rad)
    for z,y,n,L in rows:
        for q in range(n):
            a=(q-(n-1)/2)/max(1,(n-1)/2)*wid+rng.uniform(-.06,.06)
            d=np.array([np.sin(a)*(1.0),max(np.cos(a),.0)*1.0,0]);p0=np.array([0,y-c[1],z-c[2]])
            v=np.array([np.sin(a)*rad[0]*np.sqrt(max(.1,1-(p0[2]/rad[2])**2)),np.cos(a)*rad[1]*np.sqrt(max(.1,1-(p0[2]/rad[2])**2)),p0[2]])
            nr=v/rad**2;nr/=np.linalg.norm(nr)
            f=np.array([flow[0]+np.sin(a)*.55*side,-.25*abs(np.sin(a)),flow[1]])+rng.normal(0,jit,3);f-=nr*(f@nr);f/=np.linalg.norm(f)
            l=L*rng.uniform(.88,1.15);li=lift*rng.uniform(.7,1.25);R=r*rng.uniform(.9,1.12)
            b=c+v
            pts=[b-nr*R*.55-f*l*.25,b+nr*R*(.25+li*.5)+f*l*.25,b+nr*R*(.2+li)+f*l*.72,b+nr*R*(-.25+li*1.0)+f*l*1.18]
            m.chain(pts,np.array([.75,1.0,.72,.10])*R,n=8,flat=(1.25,.62),up=nr,k=k)

def rbox(a,b,w,h,r):
    """2D rounded box distance"""
    return np.hypot(np.maximum(abs(a)-w+r,0),np.maximum(abs(b)-h+r,0))+np.minimum(np.maximum(abs(a)-w,abs(b)-h)+r,0)-r
def bright(c,k=1.5):return np.clip(np.asarray(c)*k+.04,0,1)
def skull(az,el,off=0,c=(0,.044,-.016),r=(.0815,.086,.090)):
    """point of the hair ellipsoid, az 0 = front, + = left, el 90 = top (degrees), pushed by off"""
    a,e=np.radians([az,el]);d=np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]);r=np.array(r);t=1/np.sqrt(((d/r)**2).sum());return np.array(c)+d*(t+off)
def lock(m,path,w,off=.006,flat=(1.5,.55),k=.006,n=13,tail=()):
    """hair lock following (az,el) or (az,el,off) waypoints on the skull then free points; w = widths"""
    P=[skull(q[0],q[1],q[2] if len(q)>2 else off) for q in path]+[np.array(t,float) for t in tail];mid=P[len(P)//2]-np.array([0,.02,-.016])
    m.chain(P,np.asarray(w,float),n=n,flat=flat,up=mid/np.linalg.norm(mid),k=k)
class Suited(Char):
    """blocks shared by everybody wearing sleeves and trousers"""
    ARMR=[.072,.062,.054];LEGR=[.094,.087,.074,.074,.079];HANDR=1.12;WR=.030;SUIT=OCRE;cuffL=1.90;folds=1.;legend=.125;zipopen=.05;infl=.010;neckr=.052;bw=1.02
    waist=None;GL='#2a2422';BELT='#20181a'
    rigid={'col':{'spine_03':.75,'neck_01':.25},'pad':{'upperarm_$':.55,'clavicle_$':.45},'radio':'spine_03','buckle':{'pelvis':.75,'spine_01':.25},'pouch':'pelvis'}
    def bodyskin(s,fore=.45):
        m,J=s.m,s.J;s.head();neck(m,J,s.neckr);m.part('skin',.003,.014)
        n=J('neck_01');m.ell((0,n[1]-.055,-.012),(s.B['cw']*.62,.055,s.B['cd']*.72),k=.03)
        for i in(1,-1):
            e,h=J('lowerarm',i),J('hand',i);m.cone(lerp(e,h,fore),h,s.WR*1.3,s.WR,k=.01);hand(m,J,i,s.HANDR,wr=s.WR)
    def topbottom(s,top='suit',bottom=None,sleeves=True):
        """torso + sleeves (part top) and trousers (part bottom or same)"""
        m,J,B=s.m,s.J,s.B;w=J('spine_01')[1]+.01;s.waist=w
        m.part(top,.003,.03);torso(m,J,B,s.infl)
        if bottom:
            m.part(bottom,.003,.03);m.ell((0,J('pelvis')[1]+.022,-.008),(B['hw']+s.infl,.110,B['hd']+s.infl),k=0)
        seat(m,J,B,s.infl)
        for i in(1,-1):trousers(m,J,i,s.LEGR,end=s.legend,folds=s.folds,seed=1)
        slab(m,J)
        if bottom:m.plane((0,w,0),(0,1,0),k=.008);m.part(top,.003,.03)
        if sleeves:
            for i in(1,-1):sleeve(m,J,i,0,s.cuffL-.02,s.ARMR,folds=s.folds,seed=2+i)
    def collarcut(s):
        m,J=s.m,s.J;n=J('neck_01')
        m.ell((0,n[1]+.012,.012),(s.neckr+.020,.052,.074),op=SUB,k=.008)
        if s.zipopen:m.cone((0,n[1]-.01,.10),(0,n[1]-.03-s.zipopen,.155),.036,.012,op=SUB,k=.010)
    def creases(s,part):
        m,J,B=s.m,s.J,s.B;w=s.waist;r=B['ww']+s.infl;rd=B['wd']+s.infl;m.part(part)
        if not B.get('belly'):m.torus((0,w,.004),1,.10,scale=(r*1.03,.09,rd*1.05),op=EMB,k=.012,h=-.006)
        m.noise(.0050*s.folds,(.12,.034,.12),(0,w+.055,0),(r*1.7,.10,r*1.6),rot(0,0,12),True,3)
        m.noise(.0035*s.folds,(.10,.040,.12),(0,J('spine_03')[1],0),(.24,.14,.22),rot(0,0,-24),True,6)
    def cuffs(s,arm=True,leg=True):
        m,J=s.m,s.J;m.part('cuff',.002,.01);g=0
        for i in(1,-1):
            u,e,h=J('upperarm',i),J('lowerarm',i),J('hand',i)
            if arm:
                c=lerp(e,h,s.cuffL-1) if s.cuffL>1 else lerp(u,e,s.cuffL);rr=np.interp(s.cuffL,[0,1,2],s.ARMR);m.cyl(c,rr+.004,.017,.010,R=rot(0,0,90),k=g);g=.001
            if leg:f=J('foot',i);m.cyl((f[0],s.legend+.004,f[2]+.004),s.LEGR[4]+.003,.016,.010,k=g);g=.001
        if leg:slab(m,J)
    def collar(s,part='col',h=.0,r=None,open_=38):
        """shirt collar: ring + turned-down leaf + two points"""
        m,J=s.m,s.J;n=J('neck_01');r=(r or s.neckr)+.022;m.part(part,.002,.008);y=n[1]+.004+h
        a=np.radians(np.linspace(open_,360-open_,11));pts=[(r*1.10*np.sin(q),y+.010-.012*np.cos(q),-.010+r*1.04*np.cos(q)) for q in a]
        m.chain(pts,.0095,k=0,n=22);m.chain([(p[0]*1.16,p[1]-.016,(p[2]+.014)*1.16-.014) for p in pts],.0085,k=.022,n=22)
        for i in(1,-1):
            b=np.array(pts[0 if i>0 else -1]);m.chain([b,b+V3(i*.004,-.026,.026),b+V3(-i*.004,-.055,.036)],[.0095,.010,.004],flat=(1.7,.8),up=(0,.3,1),n=5,k=.010)
    def seams(s,C,P,N,aa,base,stripes=True,mark=True,num='000',knee=True):
        """leg/sleeve stripes, zip, pocket, name tag, back number, knee patches"""
        J=s.J;base=np.asarray(base);x=abs(P[:,0]);th=J('thigh_l');ua=J('upperarm_l');u=x-th[0];dk=base*.62;br=bright(base)
        arm=x>ua[0];leg=(P[:,1]<th[1]+.02)&~arm
        if stripes is not False:
            sc=CREAM if stripes is True else stripes
            for d,k in((P[:,2]+.004,(u>0)&leg),(P[:,2]-ua[2],arm&(N[:,1]>-.1))):
                C=mix(C,sc,s.line(d,.0115,aa)*k);C=mix(C,dk,s.line(abs(d)-.0155,.0010,aa)*k)
        C=mix(C,dk,.8*s.line(x-ua[0]+.008,.0011,aa)*(P[:,1]>ua[1]-.2))
        C=mix(C,dk,.75*s.line(P[:,1]-s.waist,.0011,aa)*(~arm));C=s.stitch(C,(P[:,1]-s.waist-.007)+(arm)*1,P[:,0]+P[:,2],aa,br)
        C=mix(C,dk,.8*s.line(u,.0011,aa)*leg*(P[:,2]<0))
        s3=J('spine_03')[1];fr=(P[:,2]>0)&(~arm)
        if mark:
            z=fr*(P[:,1]>th[1]+.01);C=mix(C,dk*.8,s.line(P[:,0],.0045,aa)*z);C=mix(C,hexc('#c9b48a'),s.line(P[:,0],.0018,aa)*z*(np.sin(P[:,1]*1400)>-.2))
            cx=s.B['cw']*.52;py=s3+.035
            d=rbox(P[:,0]-cx,P[:,1]-py,.036,.040,.008);C=mix(C,dk,.9*s.line(d,.0011,aa)*fr);C=s.stitch(C,(d+.0045)+(~fr)*1,P[:,0]+P[:,1],aa,br);C=mix(C,dk,.8*s.line(P[:,1]-py-.021,.0010,aa)*(d<0)*fr)
            d=rbox(P[:,0]+cx,P[:,1]-py-.008,.034,.014,.004);C=mix(C,CREAM,ss(aa,-aa,d)*fr);C=mix(C,PET*.8,decal(num,(P[:,0]+cx),P[:,1]-py-.008,.017)*fr*(d<0))
            bk=(N[:,2]<-.15)&(~arm);d=rbox(P[:,0],P[:,1]-s3-.005,.092,.046,.012);C=mix(C,CREAM,ss(aa,-aa,d)*bk);C=mix(C,PET*.9,decal(num,-P[:,0],P[:,1]-s3-.005,.060)*bk*(d<0))
        if knee:
            d=rbox(u,P[:,1]-J('calf_l')[1]+.005,.052,.067,.022);fr=(P[:,2]>.0)&leg;C=mix(C,base*.86,ss(aa,-aa,d)*fr);C=s.stitch(C,(d+.004)+(~fr)*1,u+P[:,1],aa,br)
        return C
    def dirt(s,C,P,c,amt=.5):
        t=ss(.36,.10,P[:,1]);n=.5+.5*np.sin(P[:,0]*60+np.sin(P[:,1]*70)*2)*np.sin(P[:,2]*55+P[:,1]*30);return mix(C,C*np.asarray(c),amt*t*(.5+.5*n))
    def p_cuff(s,P,N,aa):return s.cloth(P,N,s.SUIT*.82)
    def p_col(s,P,N,aa):return s.cloth(P,N,s.SUIT*1.05)
    # ---- head dressing
    def cap_hair(s,part='hair',front=.030,low=-.140,r=(.0815,.086,.090),cut=(.09,.080,.062),blend=.002):
        """close cropped hair volume with a clean hairline (leaves the head frame active)"""
        m=s.m;m.part(part,blend,.008);m.xf=s.L();m.ell((0,.044,-.016),r,k=0)
        for i in(1,-1):m.ell((i*.066,.006,-.022),(.0165,.038,.034),k=.018)
        m.ell((0,-.022,-.066),(.052,.046,.032),k=.03)
        m.box((0,front-.060,.112),cut,r=.035,op=SUB,k=.012);m.ell((0,low,-.03),(.16,.082,.16),op=SUB,k=.012)
        for i in(1,-1):m.ell((i*.090,-.014,-.008),(.030,.036,.022),op=SUB,k=.008)
    def beard(s,full=.5,length=.0,mous=1,part='beard',lumps=.004,wid=1.,mouth=.0205):
        m,H=s.m,s.H;my=H['mouthy'];cy=H['chiny'];jw=H['jaw'];m.part(part,.002,.010);m.xf=s.L();t=.0045+.007*full;g=0
        for i in(1,-1):
            m.chain([(i*.0745*wid,-.010,.004),(i*(jw+.0245)*wid,H['jawy']+.004,.016),(i*(.036)*wid,cy+.012-length*.35,.054),(0,cy-.002-length*.6,.074)],[.004+t*.3,.011+t*.7,.017+t,.019+t],n=11,k=g,flat=(.80,1.),up=(1,0,0));g=.012
        m.ell((0,cy-.004-length*.7,.066),(.030+t,.022+length*.62,.021+t),k=.018);m.ell((0,my-.0165,.0855),(.013,.008,.008),k=.010)
        if mous:
            for i in(1,-1):m.chain([(0,my+.0148,.0925),(i*.014,my+.0135,.0905),(i*.027,my+.004,.080),(i*.033,my-.016,.071)],np.array([.0058,.0072,.0062,.006])*mous,n=9,k=.006)
        m.ell((0,my+.0005,.103),(mouth,.0072,.030),op=SUB,k=.004);m.noise(lumps,(.016,.040,.016),(0,cy,.04),(.12,.10,.12),None,True,3);m.xf=None
    def moustache(s,r=.0085,w=.034,drop=.016,part='beard',y=.0145):
        m,H=s.m,s.H;my=H['mouthy'];m.part(part,.002,.006);m.xf=s.L();g=0
        for i in(1,-1):m.chain([(0,my+y+.001,.0935),(i*w*.45,my+y,.0925),(i*w*.88,my+y-drop*.45,.083),(i*w*1.12,my+y-drop*1.25,.0735)],[r*.85,r*1.15,r*.9,r*.25],n=10,k=g,flat=(1,.85),up=(0,0,1));g=.004
        m.noise(.0018,(.008,.05,.02),(0,my+y,.085),(.06,.04,.05),None,True,3);m.xf=None
    def glasses(s,r=.021,t=.0024,sq=1,part='glasses',y=-.002):
        m,H=s.m,s.H;ex=H['ex']+.0005;z=max(zfront(m,s.O,H['scale'],[ex,ex,ex+.012],[y,y+.012,y]))+.0045;m.part(part,.0008,.002);m.xf=s.L();g=0
        for i in(1,-1):
            m.torus((i*ex,y,z-.001),r,t,R=rot(90,0,0),scale=(1.05*sq,1,.94),k=g);g=.001
            m.chain([(i*(ex+r*1.05*sq),y+.004,z-.002),(i*.0765,y+.006,z-.026),(i*.0835,y+.006,.012),(i*.0850,y+.002,-.012)],t*.95,n=10,k=.002)
        m.chain([(-ex+r*.98*sq,y+.004,z-.0005),(0,y+.0085,z+.002),(ex-r*.98*sq,y+.004,z-.0005)],t,n=6,k=.002);m.xf=None
    def p_glasses(s,P,N,aa):return np.repeat(hexc(s.GL)[None],len(P),0)
class Inmate(Suited):
    num='000'
    def sculpt(s):
        s.bodyskin();s.brows();s.hair();s.topbottom();s.collarcut();s.creases('suit');s.cuffs();s.collar();s.extra();s.boots(top=.17,w=s.bw,r=.062)
    def extra(s):pass
    def hair(s):pass
    def p_suit(s,P,N,aa):return s.dirt(s.seams(s.cloth(P,N,s.SUIT),P,N,aa,s.SUIT,num=s.num),P,(.72,.66,.62))
