"""Relief sculpté puis érodé. python terrain.py [etat]"""
import sys,time,json,os; from carte import *
import numba as nb
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter,distance_transform_edt,map_coordinates,maximum_filter
from scipy.spatial import cKDTree
from PIL import Image
ax=O+PAS*np.arange(N);X,Z=np.meshgrid(ax,ax)
rng=np.random.default_rng(417)
def perlin(X,Z,f,seed):
    r=np.random.default_rng(seed);a=r.uniform(0,2*np.pi,(256,256));gx,gz=np.cos(a),np.sin(a);x=X*f+50.3;z=Z*f+50.7;i=np.floor(x).astype(int);j=np.floor(z).astype(int);u=x-i;v=z-j
    d=lambda di,dj:gx[(j+dj)%256,(i+di)%256]*(u-di)+gz[(j+dj)%256,(i+di)%256]*(v-dj)
    s=u*u*u*(u*(u*6-15)+10);t=v*v*v*(v*(v*6-15)+10);return ((d(0,0)*(1-s)+d(1,0)*s)*(1-t)+(d(0,1)*(1-s)+d(1,1)*s)*t)*1.55
def fbm(X,Z,f,o,seed,g=.5): return sum(perlin(X,Z,f*2**k,seed+k)*g**k for k in range(o))
def ridge(X,Z,f,o,seed,g=.5):
    s=0;w=1
    for k in range(o): n=(1-np.abs(perlin(X,Z,f*2**k,seed+k)))**2;s=s+n*w*g**k;w=np.clip(n*1.4,0,1)
    return s
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
# ---------- 1. grandes masses : points de contrôle
A=[(0,0,0),(100,0,0),(-100,0,0),(0,100,0),(0,-100,0),(95,95,0),(-95,95,0),(95,-95,0),(-95,-95,0),(140,0,0),(0,140,0),(-140,60,0),(0,-140,1),(-140,-60,0),
(0,170,1),(-10,195,2),(60,330,12),(0,330,10),(120,330,14),(60,390,20),(-60,330,9),(-105,420,9),(-60,420,16),(150,410,52),(0,450,60),(60,250,8),(130,230,17),(56,410,22),(180,240,24),
(-130,214,3),(-200,200,6),(-270,170,9),(-390,170,16),(-200,290,24),(-150,330,14),(-240,250,25),(-218,262,29),(-215,421,9),(-250,421,14),(-300,421,70),(-215,460,42),(-250,380,30),(-60,250,8),(-100,280,11),
(-420,-120,52),(-395,0,28),(-420,100,42),(-400,250,48),(-310,340,48),(-400,-230,58),(-388,-268,64),(-180,130,-2),(-150,160,1),(-210,80,-16),
(-150,-200,2),(-100,-180,5),(0,-180,12),(-10,-250,40),(40,-320,92),(40,-400,146),(-50,-400,112),(120,-410,108),(40,-455,112),(-150,-300,34),(-230,-270,12),(-130,-400,84),(-260,-340,48),(160,-300,56),(110,-200,20),(-60,-300,54),(110,-340,84),
(165,0,1),(200,0,8),(190,-60,4),(236,-140,10),(340,-190,78),(290,-262,74),(380,-190,98),(292,-120,44),(230,-240,38),(180,-180,18),(160,-240,34),(300,-60,34),
(200,100,7),(270,150,20),(330,150,34),(270,225,34),(330,60,34),(220,180,13),(390,150,62),(310,270,56),(240,60,14),(250,-20,26),(320,-20,46),(390,-60,80),(200,310,34),(250,350,66),(200,180,12)]
A=np.array(A,float);g=np.stack([X[::8,::8].ravel(),Z[::8,::8].ravel()],1)
b=RBFInterpolator(A[:,:2],A[:,2],kernel='thin_plate_spline',smoothing=4)(g).reshape(65,65);H=map_coordinates(b,[(Z-O)/16,(X-O)/16],order=3,mode='nearest')
wx=fbm(X,Z,1/170,3,1)*34;wz=fbm(X,Z,1/170,3,9)*34
# ---------- 2. couronne de montagnes : crête puis versant extérieur
fr0=ridge(X-wx*.5,Z+wz*.5,1/105,4,27)
q=((np.abs(X+wx)/512)**4+(np.abs(Z+wz)/512)**4)**.25;d=(1-q)*512+(fr0-.72)*46*ss(20,90,(1-q)*512)*ss(260,150,(1-q)*512)+38*np.exp(-(((X-60)/120)**2+((Z-420)/60)**2))
R=ridge(X+wx*.8,Z+wz*.8,1/150,5,21);cr=158+30*fbm(X,Z,1/190,2,33)
u_=np.clip((205-d)/165,0,1);mt=cr*(.35*u_**1.5+.65*ss(.18,1.,u_)**1.15)-np.clip(34-d,0,60)*1.1+(R-.75)*(16+34*u_)*ss(.02,.35,u_)
H=smax(np.minimum(H,150)*ss(30,150,d)+mt*.0,mt,26)
# relief moyen : collines, croupes, vallons
am=ss(6,45,H)
H=H+fbm(X+wx,Z+wz,1/95,4,41)*(3.5+13*am)+(ridge(X+wx,Z+wz,1/120,4,55)-.7)*26*am
rp=np.hypot(X,Z);H*=ss(134,190,rp)*.9+.1
# strates : bancs rocheux qui font de vraies marches de falaise en altitude
b_=11+4*fbm(X,Z,1/200,2,71);t=H/b_+fbm(X,Z,1/60,3,75)*.5;fr=t-np.floor(t);st=(np.floor(t)+ss(.42,.9,fr))*b_-(t*b_-H);H=H+(st-H)*.55*ss(26,70,H)
H=np.where(H>150,150+(H-150)*.72,H)
print('masses',H.min(),H.max())
# ---------- 3. érosion hydraulique (gouttes) + thermique
@nb.njit(cache=True,fastmath=True)
def hydro(h,mob,n,seed,rad=3):
    np.random.seed(seed);S=h.shape[0];dep=np.zeros_like(h);flow=np.zeros_like(h);cap_k,emin,er,dp,ev,gr,iner=5.,.01,.32,.28,.018,4.,.06
    br=[(a,b,max(0.,rad-math.sqrt(a*a+b*b))) for a in range(-rad,rad+1) for b in range(-rad,rad+1) if a*a+b*b<rad*rad];tot=sum([w for _,_,w in br])
    for k in range(n):
        x=np.random.random()*(S-3)+1;y=np.random.random()*(S-3)+1;dx=dy=0.;v=1.;w=1.;s=0.
        for it in range(70):
            i=int(x);j=int(y);u=x-i;t=y-j;a,b,c,d=h[j,i],h[j,i+1],h[j+1,i],h[j+1,i+1];gx=(b-a)*(1-t)+(d-c)*t;gy=(c-a)*(1-u)+(d-b)*u;h0=(a*(1-u)+b*u)*(1-t)+(c*(1-u)+d*u)*t
            dx=dx*iner-gx*(1-iner);dy=dy*iner-gy*(1-iner);l=math.sqrt(dx*dx+dy*dy)
            if l<1e-5: break
            dx/=l;dy/=l;x+=dx;y+=dy
            if x<1 or y<1 or x>=S-2 or y>=S-2: break
            i2=int(x);j2=int(y);u2=x-i2;t2=y-j2;h1=(h[j2,i2]*(1-u2)+h[j2,i2+1]*u2)*(1-t2)+(h[j2+1,i2]*(1-u2)+h[j2+1,i2+1]*u2)*t2;dh=(h1-h0)
            flow[j,i]+=w;cap=max(-dh*.5,emin)*v*w*cap_k
            if s>cap or dh>0:
                q=min(dh,s) if dh>0 else (s-cap)*dp;q=min(q,.6);s-=q
                h[j,i]+=q*(1-u)*(1-t);h[j,i+1]+=q*u*(1-t);h[j+1,i]+=q*(1-u)*t;h[j+1,i+1]+=q*u*t
            else:
                q=min((cap-s)*er,-dh,.5)*mob[j,i];s+=q
                for (a_,b_,w_) in br:
                    if 0<=j+a_<S and 0<=i+b_<S: h[j+a_,i+b_]-=q*w_/tot
            v=math.sqrt(max(.01,v*v-dh*gr*.25));w*=1-ev
    return flow
@nb.njit(cache=True)
def thermo(h,mob,n,tal):
    S=h.shape[0]
    for k in range(n):
        for j in range(1,S-1):
            for i in range(1,S-1):
                for a,b,l in((0,1,1.),(1,0,1.),(1,1,1.414),(1,-1,1.414)):
                    d=h[j,i]-h[j+a,i+b];m=tal[j,i]*l*2.;
                    if abs(d)>m:
                        q=(abs(d)-m)*.2*min(mob[j,i],mob[j+a,i+b]);q=q if d>0 else -q;h[j,i]-=q;h[j+a,i+b]+=q
dur=fbm(X,Z,1/70,3,91);wb=fbm(X,Z,1/80,3,93)*13+fbm(X,Z,1/22,2,95)*3
def dur_(H):  # bancs durs / bancs tendres selon l'altitude : falaises et vires
    b=.5+.5*np.sin((H+wb)*2*np.pi/15.5);b2=.5+.5*np.sin((H+wb*.7)*2*np.pi/6.1);v=ss(.30,.62,b*.72+b2*.28);return np.clip(.62+v*(2.5+dur*1.6),.6,4.)
t0=time.time();mob=np.clip(.25+.75*(1-ss(.55,1.1,fbm(X,Z,1/45,3,81)+.4)),.2,1)
H=H.astype('f8');F=hydro(H,mob,int(os.environ.get('GOUTTES',520000)),7);

for _ in range(5): thermo(H,np.ones_like(H),5,np.where(H>18,dur_(H),np.where(dur>.02,1.65,.9)))
print('érosion %.0fs'%(time.time()-t0),H.min(),H.max())
gz_,gx_=np.gradient(gaussian_filter(H,2),PAS);pr=ss(.75,1.5,np.hypot(gx_,gz_))*ss(20,60,H);H=H+pr*((ridge(X+wx*.4,Z+wz*.4,1/37,4,97,.55)-.72)*15+(np.abs(perlin(X+wz*.3,Z-wx*.3,1/14,98))-.3)*4.5)
for _ in range(3): thermo(H,np.ones_like(H),2,np.where(H>18,dur_(H),1.3))
nat=H.copy()
# ---------- 4. lac, ravin, carrière
W=lambda f,s,a:fbm(X,Z,f,3,s)*a
def cerc(cx,cz,r): return np.hypot(X-cx,Z-cz)-r
lac=smin(smin(cerc(-268,-122,104),cerc(-196,-46,44),30),smin(cerc(-322,20,62),cerc(-328,110,46),30),34)+W(1/52,101,11)
_t=np.clip((Z+34)/72,0,1);lac=smin(lac,np.hypot(X-(-197-2*_t),Z-(-34+72*_t))-12+W(1/30,103,2),16)   # anse du ponton
ouest=ss(-100,-128,X)*ss(135,95,np.abs(Z+20))       # côté falaise du plateau
fond=-24-np.clip(-lac,0,60)*.42;fond=np.maximum(fond,-39+W(1/40,111,2))
rive=-24+np.clip(lac,0,None)*(.16+.75*ss(3,26,lac))+np.clip(lac-26,0,None)*.6
H=np.where(lac<0,np.minimum(fond,H),smin(H,rive+ss(20,70,lac)*40+ss(60,120,lac)*200,6))
def poly(p,pas=1.):
    c=catmull(p,pas);t=cKDTree(c);d,i=t.query(np.stack([X.ravel(),Z.ravel()],1),workers=2);return c,d.reshape(N,N),i.reshape(N,N)
c,dr,ir=poly(RIVIERE);s=ir/len(c)
dv=dr+W(1/34,121,5)+W(1/12,125,1.6)
lb=9+15*np.exp(-((s-.0)/.13)**2)+3*np.exp(-((s-.62)/.1)**2)     # demi-largeur du lit : bassin sous le barrage
gorge=-26.5+np.clip(dv-lb*.62,0,None)*.35+np.clip(dv-lb,0,None)*1.25+np.clip(dv-lb-9,0,None)*.75+np.clip(dv-lb-24,0,None)*1.6
gorge+=2.2*np.sin((gorge+60)/5.2*2+W(1/50,131,2))*ss(-20,-10,gorge)
fin=ss(488,470,Z);gorge=gorge*fin+(1-fin)*200
H=smin(H,gorge,3.)
# culées du pont suspendu : seuils dégagés
cu=ss(-232,-214,X)*ss(-92,-106,X);H=np.where(cu>0,H*(1-cu)+np.minimum(H,8.6+np.clip(np.abs(Z-421)-13,0,None)*.62+np.clip(np.abs(Z-421)-26,0,None)*4)*cu,H)
# carrière : gradins de 9 m, front irrégulier, ouverte à l'ouest
PC=PADS['carriere'];u=(X-PC[0])/1.12;v=Z-PC[1];rc=np.hypot(u,v)+W(1/38,141,7)+W(1/14,145,1.4)
t=(rc-31)/9.5;ben=6+np.where(t<0,0,(np.floor(t)+ss(.0,.22,t-np.floor(t))))*9.;ben=np.where(rc>31+9.5*8,400,ben)
mi=ss(-1,1.5,H-ben);H=np.minimum(H,ben)
# falaise ouest du plateau : deux ressauts puis une grève ; talus doux ailleurs
H=np.where(rp<=137,0,H*ss(137,166,rp))
ecr=(ridge(X,Z,1/30,3,151)-.45)*15*(1-.92*np.exp(-((Z+20)/11)**2))+W(1/9,155,1.5);tv=np.clip(rp-137-np.clip(ecr,0,15),0,None);c_=[(0,0),(1.2,-1.2),(3.4,-9),(5.4,-10.6),(7.6,-17.5),(9.2,-18.6),(11.,-21.9),(16,-22.6),(24,-23.6),(30,-25.5),(60,-40)]
fa=np.interp(tv,*np.array(c_).T);ang=np.degrees(np.arctan2(Z,-X))      # 0 = plein ouest, + = sud
fw=ss(-72,-46,ang)*ss(38,14,ang)*(X<0)*ss(75,30,tv);fa=np.where(lac<0,np.minimum(fa,H),np.maximum(fa,-22.2-np.clip(4-lac,0,4)*.4))
H=H*(1-fw)+np.minimum(fa,H+0)*fw;H=np.where(rp<=137,0,H)
# ---------- 5. plates-formes
fixe=(rp<=137).astype(float)
for n,(x,z,r,y,f) in PADS.items():
    if n in('prison','carriere'): continue
    d_=np.hypot(X-x,Z-z);dl=np.abs(H-y);f_=np.maximum(f,0)*np.clip(.6+dl/14,.6,2.2);w=1-ss(r,r+f_,d_+W(1/9,161,.6)*ss(r,r+3,d_));H=H*(1-w)+y*w;fixe=np.maximum(fixe,(d_<=r+1.5))
# ---------- 6. routes : profil en long lissé et borné, déblais/remblais
Hs=gaussian_filter(H,3);masV=np.zeros((N,N));routes={}
samp=lambda a,x,z:map_coordinates(a,[(np.asarray(z)-O)/PAS,(np.asarray(x)-O)/PAS],order=1)
def tracer(nom,l,pm,pts,val):
    global H,masV,fixe
    c=catmull(pts,1.);n=len(c);seg=np.r_[0,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))];y=samp(H,c[:,0],c[:,1]);fx=[]
    for q in pts:
        i=int(np.argmin(np.hypot(c[:,0]-q[0],c[:,1]-q[1])))
        if len(q)>2: fx.append((i,q[2]))
    # une branche part au niveau de la voie déjà tracée
    for i in(0,n-1):
        if not any(j==i for j,_ in fx) :
            for r in routes.values():
                e=np.hypot(r[:,0]-c[i,0],r[:,2]-c[i,1]);j=e.argmin()
                if e[j]<3: fx.append((i,r[j,1]));break
    fx=sorted(fx);fi=np.array([i for i,_ in fx]);fy=np.array([v for _,v in fx])
    ds=np.diff(seg)
    for (i,v),(j,w_) in zip(fx,fx[1:]):
        if abs(w_-v)/(seg[j]-seg[i])>pm: pm=abs(w_-v)/(seg[j]-seg[i])*1.01;print('   !',nom,'pente nécessaire %.2f'%pm)
    y=gaussian_filter(y,9,mode='nearest');D_=np.abs(seg[:,None]-seg[None])*pm
    def lip(y):
        if fx: y=np.clip(y,np.max([v-pm*np.abs(seg-seg[i]) for i,v in fx],0),np.min([v+pm*np.abs(seg-seg[i]) for i,v in fx],0))
        return (np.min(y[None]+D_,1)+np.max(y[None]-D_,1))/2
    for it in range(9): y=lip(gaussian_filter(lip(y),4,mode='nearest'))
    p=np.abs(np.diff(y)/ds).max();r=np.stack([c[:,0],y,c[:,1]],1);routes[nom]=r
    t=cKDTree(c);d_,i_=t.query(np.stack([X.ravel(),Z.ravel()],1),workers=2);d_=d_.reshape(N,N);yy=y[i_].reshape(N,N)
    # talus : 0 sur la voie puis pente de raccord
    w=l+1.3;cut=np.clip(d_-w,0,None);hi_=yy+cut*(.55+cut*.10);lo_=yy-cut*(.55+cut*.08);Hn=np.clip(H,lo_,hi_);Hn=np.where(d_<w,yy,Hn);lib=(rp>137)&(d_<60);garde=fixe>.5
    H=np.where(lib&~(garde&(d_>w)),Hn,H);fixe=np.maximum(fixe,d_<w)
    masV=np.maximum(masV,val*(1-ss(l-.4,l+.9,d_)))
    print('  %-9s %4.0f m pente max %.1f%% y %.1f..%.1f'%(nom,seg[-1],p*100,y.min(),y.max()))
for n,(l,pm,p) in ROUTES.items(): tracer(n,l,pm,p,1.)
for n,(l,pm,p) in SENTIERS.items(): tracer(n,l,pm,p,.55)
# ---------- 7. adoucis thermique du naturel, bouches de tunnels, détail
lib=1-np.clip(gaussian_filter(fixe,1.)*1.6,0,1);lib[fixe>.5]=0
mine=mi>.5;thermo(H,lib*np.where(mine,0,1),5,np.where(H>18,dur_(H)+.3,np.where(dur>.02,2.3,1.35)))
H+=(fbm(X,Z,1/9,2,171)*.34+fbm(X,Z,1/24,2,175)*.5)*lib*(1-.7*mine)*ss(-26,-22,H)
H=np.where((rp<=137),0,H)
trous=[]
for n,(x,z,dr_,y,hw) in BOUCHES.items():
    i0=int(round((x-O)/PAS));j0=int(round((z-O)/PAS));dx,dz={'x+':(1,0),'x-':(-1,0),'z+':(0,1),'z-':(0,-1)}[dr_]
    ht=y+(7.5 if n!='sortie' else 9.5);W2=hw+1
    for e in range(-W2-2,W2+3):
        for k in range(-7,9):
            i=i0+dx*k+(e if dx==0 else 0);j=j0+dz*k+(e if dz==0 else 0)
            if abs(e)<=W2:
                if k<=0: H[j,i]=y-.12 if k>-6 else H[j,i]*.5+(y-.12)*.5
                else: H[j,i]=max(ht,min(H[j,i],ht+(k-1)*4.5))
            elif k>=1: H[j,i]=max(H[j,i],ht-1.5)
    nc=dict(sortie=4).get(n,2)
    for e in range(-nc//2,nc//2):
        i=i0+(dx if dx<0 else 0)+(e if dx==0 else 0);j=j0+(dz if dz<0 else 0)+(e if dz==0 else 0);trous.append([i,j])
H[:, [0,-1]]=np.minimum(H[:,[0,-1]],190)
# ---------- 8. masques 1024
sx=np.linspace(-512,511,1024);SX,SZ=np.meshgrid(sx,sx);up=lambda a,o=1:map_coordinates(a,[(SZ-O)/PAS,(SX-O)/PAS],order=o)
gz,gx=np.gradient(H,PAS);pente=np.hypot(gx,gz);humid=gaussian_filter(np.log1p(F),1.5);humid/=np.percentile(humid,99)
nz=fbm(X,Z,1/60,4,181);neige=ss(98,128,H+nz*16-pente*9)
veg=(1-ss(.62,1.05,pente+nz*.12))*ss(-23.6,-21.5,H)*(1-ss(92,118,H+nz*14))*np.clip(.62+.5*nz+.35*humid,.12,1)
veg*=1-ss(12,0,31+9.5*7.5-rc)*0;veg*=1-.88*gaussian_filter(mi,1.5);veg*=1-ss(.02,.35,gaussian_filter(masV,1.0))
pv=PADS['place'];veg*=ss(17,20,np.hypot(X-pv[0],Z-pv[1]));veg*=ss(17,24,np.hypot(X-40,Z+400));veg*=np.where(rp<137,.55,1)*ss(113,117,rp)
# route : redessinée à 1024 pour un bord net
GV=np.zeros((1024,1024));P2=np.stack([SX.ravel(),SZ.ravel()],1)
bruit=perlin(SX,SZ,1/5,191)*.35
for D,val in((ROUTES,1.),(SENTIERS,.55)):
    for n,(l,pm,p) in D.items(): dd=cKDTree(routes[n][:,[0,2]]).query(P2,distance_upper_bound=12,workers=2)[0].reshape(1024,1024);dd=np.where(np.isfinite(dd),dd,99)+bruit*(1 if val==1 else 1.6);GV=np.maximum(GV,val*(1-ss(l-.6,l+.7,dd)))
im=np.zeros((1024,1024,3));im[...,0]=np.clip(up(veg),0,1);im[...,1]=GV;im[...,2]=np.clip(up(neige),0,1)
etat=sys.argv[1] if len(sys.argv)>1 else 'brouillon'
hmin,hmax=math.floor(H.min())-1.,math.ceil(H.max())+1.
def ecrire(nom,data): open(OUT+nom+'.tmp','wb').write(data);os.replace(OUT+nom+'.tmp',OUT+nom)
ecrire('terrain.bin',np.round((H-hmin)/(hmax-hmin)*65535).astype('<u2').tobytes())
import io;bf=io.BytesIO();Image.fromarray((im*255+.5).astype('u1'),'RGB').save(bf,'WEBP',lossless=True,quality=90,method=5);ecrire('terrain_masque.webp',bf.getvalue())
R=lambda r:[[round(float(v),2) for v in q] for q in np.r_[r[::4],r[-1:]]]
ecrire('terrain.json',json.dumps(dict(n=N,pas=2,x0=-512,z0=-512,hmin=hmin,hmax=hmax,eau=EAU,etat=etat,trous=trous,souterrains=TUNNELS,routes={k:dict(l=(ROUTES|SENTIERS)[k][0]*2,sentier=int(k not in ROUTES),pts=R(v)) for k,v in routes.items()}),separators=(',',':')).encode())
np.savez_compressed(os.environ.get('TMPV','/tmp/claude-0/s/695267905587/scratchpad/vallee')+'/ter.npz',H=H,F=F,pente=pente,veg=veg,neige=neige,fixe=fixe,rc=rc,lac=lac,dr=dr)
print('H',H.min(),H.max(),'trous',len(trous),'%.0fs'%(time.time()-t0))
if __name__=='__main__':
    L=np.array([-.5,.75,-.45]);L/=np.linalg.norm(L);s=np.clip((-gx*L[0]+L[1]-gz*L[2])/np.sqrt(1+gx*gx+gz*gz),0,1)
    c=np.array([.42,.40,.37])[None,None]*np.ones((N,N,1));c=c*(1-veg[...,None])+np.array([.25,.42,.16])*veg[...,None];m=im[::2,::2,1];m=np.pad(m,((0,1),(0,1)),'edge')[...,None];c=c*(1-m)+np.array([.75,.6,.4])*m;c=c*(1-neige[...,None])+np.array([.95,.97,1])*neige[...,None]
    c=c*(.25+1.1*s[...,None]);c=np.where((H<EAU)[...,None],np.array([.06,.2,.26])*(1+(H[...,None]+24)/30),c);Image.fromarray((np.clip(c,0,1)**(1/1.6)*255).astype('u1')).resize((1026,1026)).save('/tmp/claude-0/s/695267905587/scratchpad/vallee/carte.png')
