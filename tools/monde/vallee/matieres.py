"""Matières 10 à 17, procédurales et répétables (bruit périodique), + recopie de 0 à 9."""
import numpy as np,io,os
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
from carte import OUT,H as HERE
S=512;y,x=np.mgrid[0:S,0:S]/S
def n(f,seed,fy=None,o=1,g=.5):
    """bruit de gradient périodique : f cellules par carreau"""
    fy=fy or f;s=0;a=1
    for k in range(o):
        X,Y=x*f*2**k,y*fy*2**k;F,G=f*2**k,fy*2**k;r=np.random.default_rng(seed*31+k);t=r.uniform(0,6.283,(G,F));gx,gy=np.cos(t),np.sin(t);i=np.floor(X).astype(int);j=np.floor(Y).astype(int);u=X-i;v=Y-j
        d=lambda a_,b_:gx[(j+b_)%G,(i+a_)%F]*(u-a_)+gy[(j+b_)%G,(i+a_)%F]*(v-b_);q=lambda t:t*t*t*(t*(t*6-15)+10);U,V=q(u),q(v);s=s+a*((d(0,0)*(1-U)+d(1,0)*U)*(1-V)+(d(0,1)*(1-U)+d(1,1)*U)*V)*1.5;a*=g
    return s
def vor(c,seed,jit=.9,sx=1.,sy=1.):
    """cellules périodiques : distance au bord, identifiant"""
    r=np.random.default_rng(seed);cx,cy=c if hasattr(c,'__len__') else(c,c);P=np.stack(np.meshgrid(np.arange(cx),np.arange(cy)),-1)+.5+r.uniform(-.5,.5,(cy,cx,2))*jit;X,Y=x*cx,y*cy;i=np.floor(X).astype(int);j=np.floor(Y).astype(int);D=[];I=[]
    for a in(-1,0,1):
        for b in(-1,0,1):
            ii,jj=(i+a),(j+b);p=P[jj%cy,ii%cx];dx=p[...,0]+(ii-ii%cx)-X;dy=p[...,1]+(jj-jj%cy)-Y;D.append(np.hypot(dx*sx,dy*sy));I.append((jj%cy)*cx+ii%cx)
    D=np.array(D);I=np.array(I);o=np.argsort(D,0);d1=np.take_along_axis(D,o[:1],0)[0];d2=np.take_along_axis(D,o[1:2],0)[0];return d1,d2,np.take_along_axis(I,o[:1],0)[0],r.uniform(0,1,cx*cy)
warp=lambda a,dx,dy:map_coordinates(a,[(y+dy)*S,(x+dx)*S],order=1,mode='grid-wrap')
bl=lambda a,s:gaussian_filter(a,s,mode='wrap')
nz=lambda a:(a-a.mean())/a.std()
def omb(h,k):  # lumière rasante douce peinte dans l'albedo
    return nz((np.roll(h,-1,1)-np.roll(h,1,1))*.4-(np.roll(h,-1,0)-np.roll(h,1,0)))*k
def ss(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def traits(nb,l0,l1,w,seed,ang=None,sp=.5,cour=.15):
    """brins/fibres : dessinés en 3x3 pour la répétition, renvoie hauteur du dernier brin dessiné + teinte"""
    from PIL import ImageDraw
    r=np.random.default_rng(seed);A=2;im=Image.new('F',(S*A,S*A));d=ImageDraw.Draw(im);L=[]
    for k in range(nb):
        px,py=r.uniform(0,S*A,2);l=r.uniform(l0,l1)*A;a=(ang if ang is not None else r.uniform(0,6.28))+r.normal(0,sp);c=r.normal(0,cour);t=np.linspace(0,1,7);an=a+c*t*3;qx=px+np.cumsum(np.cos(an))*l/7;qy=py+np.cumsum(np.sin(an))*l/7;v=.25+.75*k/nb*r.uniform(.6,1.)
        for ox in(-S*A,0,S*A):
            for oy in(-S*A,0,S*A):
                if qx.min()+ox>S*A+9 or qx.max()+ox<-9 or qy.min()+oy>S*A+9 or qy.max()+oy<-9: continue
                for q in range(6): d.line([(qx[q]+ox,qy[q]+oy),(qx[q+1]+ox,qy[q+1]+oy)],fill=float(v*(.7+.3*q/5)),width=max(1,int(w*A*(1-q/6.5))))
    return np.asarray(im.resize((S,S),Image.BOX))
T={}
# 10 herbe : touffes de brins superposés
g=traits(9000,16,44,2.4,1,sp=0);h=g+.25*n(5,3,o=2);T[10]=(nz(g)*.8+omb(bl(g,.8),.5)+nz(n(4,5,o=3))*.35,h,(.6,.0,-.7))
# 11 roche : plaques fracturées en strates, arêtes claires, fissures sombres
wx=n(4,11,o=4)*.05;wy=n(4,12,o=4)*.05;d1,d2,i,r=vor((5,8),13,sx=1,sy=1.3);e=warp(d2-d1,wx,wy);idv=r[i];idv=warp(idv,wx,wy);a1,a2,_,_=vor((13,19),14);e2=warp(a2-a1,wx*1.3,wy*1.3)
h=.55*idv+.35*n(6,15,o=6,g=.6)+.25*n(3,16,fy=14,o=3);h-=.35*ss(.13,0,e)+.15*ss(.10,0,e2)*(n(5,17)>.0);T[11]=(omb(bl(h,1.3),.95)+nz(h)*.5-ss(.07,0,e)*1.5+nz(n(9,18,o=4))*.25,h,(.0,.02,-.12))
# 12 terre : mottes, cailloux, brindilles
d1,d2,i,r=vor(22,21);peb=ss(.42,.15,d1)*(r[i]>.62);h=.5*n(6,22,o=6,g=.62)+.55*bl(peb,1)*(.4+.6*r[i]);br=traits(90,18,50,2,23,sp=1);T[12]=(omb(bl(h,1),.8)+nz(n(6,24,o=6,g=.7))*.5+peb*.7+nz(br)*.12,h+br*.3,(.25,.0,-.3))
# 13 écorce : plaques verticales, sillons profonds
wx=n(6,31,o=3)*.035;wy=n(4,32,o=3)*.06;d1,d2,i,r=vor((13,4),33,jit=1,sy=.42);e=warp(d2-d1,wx,wy);h=ss(.02,.45,e)*(.7+.3*warp(r[i],wx,wy))+.16*n(20,34,fy=5,o=4);T[13]=(nz(h)*.8+omb(bl(h,1),.55)+nz(n(26,35,fy=5,o=3))*.35,h,(.3,.0,-.3))
# 14 tuile : écailles rondes en quinconce (8 rangs de 8, 25 cm)
NR=8;NC=8;R=np.random.default_rng(41);best=np.full((S,S),-9.);col=np.zeros((S,S));hh=np.zeros((S,S));tv=R.normal(0,1,(NR,NC));tj=R.uniform(-.05,.05,(NR,NC,2))
for k in range(-2,NR+2):
    for c in range(-1,NC+2):
        X=(x*NC-(c+(k%2)*.5)-.5-tj[k%NR,c%NC,0]);Y=(y*NR-k-tj[k%NR,c%NC,1])      # Y : 0 haut de la tuile visible .. 1 bas
        L=1.62;w=.485;yb=L-.0-(1-np.sqrt(np.clip(1-(X/w)**2,0,1)))*.42;ins=(np.abs(X)<w)&(Y>0)&(Y<yb);z=k+.0;m=ins&(z>best) if False else ins
        # les rangs du haut recouvrent ceux du bas : on dessine de bas en haut
        pass
for k in range(NR+1,-3,-1):
    for c in range(-1,NC+2):
        X=(x*NC-(c+(k%2)*.5)-tj[k%NR,c%NC,0]);Y=(y*NR-k-tj[k%NR,c%NC,1]);w=.487;yb=1.62-(1-np.sqrt(np.clip(1-(X/w)**2,0,1)))*.45;ins=(np.abs(X)<w)&(Y>-.1)&(Y<yb);bord=np.minimum(yb-Y,(w-np.abs(X))*1.0)
        col[ins]=(tv[k%NR,c%NC]*.55+.8*ss(0,.10,bord)+.55*np.clip(Y/1.6,0,1)-.35*np.abs(X)/w)[ins];hh[ins]=(.35+.4*np.clip(Y/1.6,0,1)+.25*(1-(X/w)**2)-.35*ss(.09,0,bord))[ins]
ao=np.roll(hh,0);T[14]=(nz(col)*.85+omb(bl(hh,.8),.55)+nz(n(8,42,o=5,g=.6))*.35,hh,(.35,-.05,-.35))
# 15 planches : 6 lames horizontales décalées, fil et nœuds, clous
k=np.floor(y*6).astype(int);fy=y*6-k;R=np.random.default_rng(51);off=R.uniform(0,1,6)[k];tv=R.normal(0,1,6)[k];X=(x+off)%1;X2=X.copy();joint=np.minimum(np.abs(X-.0),1-np.abs(X))
fil=np.zeros((S,S))
for q in range(6):
    b_=n(3,60+q,fy=30,o=4,g=.7);fil=np.where(k==q,b_,fil)
kn=np.zeros((S,S))
for q in range(9): cx,cy=R.uniform(0,1),(R.integers(0,6)+R.uniform(.3,.7))/6;dx=(x-cx+.5)%1-.5;dy=y-cy;d=np.hypot(dx*.5,dy);kn+=np.exp(-(d/.02)**2)*1.2;fil+=np.sin(d*330)*np.exp(-(d/.045)**2)*.35
fe=ss(.0,.06,fy)*ss(1,.94,fy)*ss(0,.004,joint);nail=sum(np.exp(-((((X-v+.5)%1-.5)*S/3.2)**2+((fy-w_)*S/6/3.2)**2)) for v in(.025,.975) for w_ in(.25,.75));h=.5*fe+.12*fil+.1*n(4,52,o=3);T[15]=(tv*.5+nz(fil)*.6-(1-fe)*2.4-kn*.9-nail*1.6+nz(n(5,53,o=4))*.3,h,(.45,.03,-.5))
# 16 neige : ondulations de vent, grain, éclats
h=.6*n(3,61,fy=7,o=3)+.25*n(9,62,fy=16,o=3)+.06*n(64,63,o=2);sp=(np.random.default_rng(64).random((S,S))>.9985).astype(float);T[16]=(omb(bl(h,2),.5)*.9+bl(sp,.7)*4+nz(n(48,65,o=2))*.22,h+bl(sp,.6)*2,(-.15,.0,.2))
# 17 gravier de route : cailloux tassés, deux tailles, ornières douces
d1,d2,i,r=vor(30,71);p1=ss(.02,.30,d2-d1)*(.35+.65*r[i]);a1,a2,j,s=vor(64,72);p2=ss(.02,.3,a2-a1)*(.3+.7*s[j]);m=ss(-.15,.35,n(5,73,o=4));h=p2*.5*(1-m)+p1*m+.2*n(4,74,o=3);T[17]=(nz(p2*(1-m)*.7+p1*m)*.7+omb(bl(h,.9),.6)+nz(n(5,75,o=5))*.35,h,(.12,.0,-.12))
T[14]=(T[14][0][::-1],T[14][1][::-1],T[14][2])   # v monte avec la hauteur : arrondi vers le bas du toit
def sortie(k):
    a,h,t=T[k];a=nz(a);a=np.tanh(a/2.2)*2.2;amp={16:9,10:31,11:31,12:28,13:34,14:30,15:29,17:29}[k];L=177+a*amp;tint=nz(a+n(3,900+k,o=3)*.8);rgb=np.stack([L+tint*t[j]*8+0 for j in range(3)],-1);rgb+=177-rgb.mean((0,1));h=(h-h.mean())/h.std();return np.clip(rgb,0,255),np.clip(138+h*58,0,255)
D=[np.asarray(Image.open(HERE+'/../../../game/assets/ui/'+f).convert('RGB')) for f in('detail.webp','detail_h.webp')]
def ecrire(px,nom,q):
    out=[]
    for m in(0,1):
        im=np.zeros((px*18,px,3),'u1')
        for k in range(18):
            c=D[m][k*512:k*512+512] if k<10 else (sortie(k)[0] if m==0 else np.repeat(sortie(k)[1][...,None],3,-1)).round().astype('u1');im[k*px:k*px+px]=np.asarray(Image.fromarray(c).resize((px,px),Image.BOX)) if px!=512 else c
        b=io.BytesIO();Image.fromarray(im).save(b,'WEBP',quality=q,method=5);f=OUT+nom+('_h' if m else '')+'.webp';open(f+'.tmp','wb').write(b.getvalue());os.replace(f+'.tmp',f);out.append(im)
    return out
a,h=ecrire(256,'matieres',92);ecrire(512,'matieres_512',86)
sh=Image.new('RGB',(4*516,4*516))
for q,k in enumerate(range(10,18)):
    for m,src in enumerate((a,h)): t=Image.fromarray(src[k*256:k*256+256]);X0,Y0=(q%4)*516,(q//4)*1032+m*516;[sh.paste(t,(X0+u*256,Y0+v*256)) for u in(0,1) for v in(0,1)]
sh.resize((1376,1376)).save('/tmp/claude-0/s/695267905587/scratchpad/vallee/mat.jpg')
for k in range(10,18): t=a[k*256:k*256+256].astype(float);print(k,t.mean((0,1)).round(1),t.std((0,1)).round(1))
