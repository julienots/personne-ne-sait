"""forme.py : modeleur léger pour La Pupille (murs courbes percés, dalles, balayages, escaliers, garde-corps) au-dessus de pack.Pack.
Repère Blender (X est, Y nord, Z haut). Voie = polyligne ; décalage o>0 = à droite du sens de marche (dehors pour un contour antihoraire)."""
import sys,os,math,json,random; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..',H+'/../../levels']
from pack import *
import shapely,shapely.geometry as sg
from shapely.geometry import Polygon,box as rect,Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
# ---------- palette
PET='#2f5c5b';PETD='#1d3b3d';PETL='#4d8480';OCR='#c8672e';OCRD='#9c4a22';CRM='#e8dcc0';CRMD='#cfc3a4';STL='#93a3a0';DRK='#1f2a2c';RST='#8a4a2c';WOD='#a87547';RED='#c23a32';MNT='#58f5c6';YEL='#e0a93a';SOD='#ffb066';WHT='#dfe6e0';CON='#7f908a';PIE='#b4ae9a';SAB='#b6a98a';NEO='#cfeef0'
# ---------- décors allégés (3 à 6 fois moins de triangles, mêmes silhouettes)
class L(P):
    def box(s,*a,**k):
        k['seg']=1
        if min(a[:3])<.13: k['b']=0
        return P.box(s,*a,**k)
    def cyl(s,r,h,*a,**k): k['n']=max(6,int(k.get('n',18)*.55));k['seg']=1;k['b']=0 if r<.12 or h<.12 else k.get('b',.02);return P.cyl(s,r,h,*a,**k)
    def sph(s,*a,**k): k['n']=max(6,int(k.get('n',16)*.6));return P.sph(s,*a,**k)
    def tor(s,*a,**k): k['n']=max(8,int(k.get('n',24)*.6));k['m']=4;return P.tor(s,*a,**k)
    def tube(s,p,r,c='#888888',layer=METAL,m=8,**k): return P.tube(s,p,r,c,layer,4 if k.get('M') else min(m,5),**k)
    def lathe(s,p,*a,**k): k['n']=max(8,int(k.get('n',24)*.6));return P.lathe(s,p,*a,**k)
def leger(n):
    import pack
    if n not in pack._pc: p=L();f,ft,h=props.REG[n];f(p);pack._pc[n]=(p.data(),ft,h)
    return pack._pc[n]
import pack; pack.pdata=leger
def _table(p):
    p.cyl(.75,.06,0,0,.72,STL,n=32,b=.02);p.cyl(.07,.72,0,0,0,PETD,n=12);p.cyl(.34,.04,0,0,0,PETD,n=18)
    for i in range(4): a=45+90*i;x,y=pol(1.02,a);p.box(.98,.05,.06,x*.5,y*.5,.17,PETD,b=0,rot=(0,0,a));p.cyl(.025,.4,x,y,.02,PETD,n=8);p.cyl(.18,.05,x,y,.42,OCR,n=14,b=.02)
def _plateaux(p):
    _table(p)
    for a,cc in((17,CRM),(126,CRM),(235,CRM)): x,y=pol(.45,a);p.box(.36,.26,.025,x,y,.785,PETL,b=0,rot=(0,0,a+90));p.lathe([(.05,0),(.08,.05),(0,.03)],x,y,.81,cc,n=12);p.cyl(.03,.09,x*.75+.06,y*.75,.8,RED,n=10)
def _rayon(p):
    rnd=random.Random(9);p.box(1.9,.46,.08,0,0,0,PETD,b=0)
    for x in(-.94,0,.94): p.box(.05,.46,2.15,x,0,0,PETD,b=0)
    for z in(.08,.6,1.12,1.64):
        p.box(1.88,.44,.035,0,0,z-.03,PET,b=0)
        for sx in(-.9,.04):
            x=sx+.02
            for j in range(2): w=rnd.uniform(.32,.42);h=rnd.uniform(.28,.42);p.box(w,.36,h,x+w/2,rnd.uniform(-.02,.02),z+.005,rnd.choice([WOD,'#b98a5a',CRM,OCR,'#8b9d7a',PETL]),CLOTH,b=0);x+=w+.012
    p.box(1.9,.48,.05,0,0,2.13,PETD,b=0)
def _etagere(p):
    rnd=random.Random(4)
    for x in(-.71,.71): p.box(.05,.48,1.85,x,0,0,PETD,b=0)
    for z in(.12,.66,1.2,1.74):
        p.box(1.42,.48,.04,0,0,z,STL,b=0);x=-.62
        for j in range(3): w=rnd.uniform(.24,.38);h=rnd.uniform(.16,.36);p.box(w,.32,h,x+w/2,0,z+.04,rnd.choice([WOD,OCR,CRM,PETL,'#8b9d7a']),CLOTH,b=0,rot=(0,0,rnd.uniform(-5,5)));x+=w+.06
def _arbre(p):
    p.lathe([(1.02,0),(1.1,.06),(1.1,.42),(.92,.45),(.9,.36),(0,.36)],c=CON,layer=CONC,n=26);p.tube([(0,0,.3),(.04,.02,.9),(-.06,.05,1.5),(.05,0,2.0)],[.13,.1,.085,.05],'#6b4a33',WOOD,m=5)
    for x,y,z,r in((0,0,2.35,.52),(-.42,.12,2.02,.4),(.45,-.1,2.1,.42),(.1,.32,2.05,.36)): p.sph(r,x,y,z,'#6f8f4e' if r>.45 else '#5f7a42',CLOTH,sc=(1,1,.8),n=11)
def _int(p,prof,n,c):
    q=L();q.lathe(prof,c=c,n=n)
    for a in range(len(q.pos)): p.pos.append(q.pos[a].reshape(-1,3,3)[:,::-1].reshape(-1,3));p.nor.append(-q.nor[a].reshape(-1,3,3)[:,::-1].reshape(-1,3));p.col.append(q.col[a]);p.lay.append(q.lay[a])
props.REG['etagere']=(_etagere,('r',1.5,.55),1.9);props.REG['arbre']=(_arbre,('c',1.1),1.0)
props.REG['table_ronde']=(_table,('c',.78),.78);props.REG['table_plateaux']=(_plateaux,('c',.78),.78);props.REG['rayon']=(_rayon,('r',1.9,.5),2.2)
def pol(r,a,cx=0,cy=0): t=math.radians(a);return cx+r*math.cos(t),cy+r*math.sin(t)
def hexv(c): return hexc(c) if isinstance(c,str) else np.asarray(c,float)
def teinte(c,f): return np.clip(hexv(c)*f,0,1)
def npas(r,da,s=.03): return max(1,math.ceil(abs(math.radians(da))*r/math.sqrt(8*r*s)))
def arcpts(cx,cy,r,a0,a1,s=.03,n=None):
    n=n or npas(r,a1-a0,s);return [pol(r,a0+(a1-a0)*i/n,cx,cy) for i in range(n+1)]
def secteur(r0,r1,a0,a1,cx=0,cy=0,s=.03):
    if a1-a0>=359.9: d=Point(cx,cy).buffer(0) if 0 else Polygon(arcpts(cx,cy,r1,0,360,s)[:-1]);return d.difference(Polygon(arcpts(cx,cy,r0,0,360,s)[:-1])) if r0>0 else d
    n=npas(r1,a1-a0,s);return Polygon(arcpts(cx,cy,r1,a0,a1,n=n)+(arcpts(cx,cy,r0,a1,a0,n=n) if r0>0 else [(cx,cy)]))
def disque(cx,cy,r,s=.03,n=None): return Polygon(arcpts(cx,cy,r,0,360,s,n)[:-1])
def arrondi(p,r): return p.buffer(-r,join_style=2).buffer(r,quad_segs=5)
class Voie:
    def __init__(s,pts,ferme=False):
        P_=[np.array(p[:2],float) for p in pts]
        if ferme and np.linalg.norm(P_[0]-P_[-1])<1e-6: P_=P_[:-1]
        q=[P_[0]]
        for p in P_[1:]:
            if np.linalg.norm(p-q[-1])>1e-4: q.append(p)
        if ferme: q.append(q[0].copy())
        s.p=np.array(q);s.ferme=ferme;d=np.diff(s.p,axis=0);l=np.linalg.norm(d,axis=1);s.u=np.r_[0,np.cumsum(l)];s.L=s.u[-1];s.t=d/l[:,None];s.n=np.stack([s.t[:,1],-s.t[:,0]],1);N=len(s.p)
        s.m=np.zeros((N,2));s.sa=np.zeros((N,2));s.sb=np.zeros((N,2))   # onglet ; normale lissée avant/après
        for i in range(N):
            a=s.n[i-1] if i>0 else (s.n[-1] if ferme else s.n[0]);b=s.n[i] if i<N-1 else (s.n[0] if ferme else s.n[-1])
            m=a+b;m/=np.linalg.norm(m);s.m[i]=m/max(.35,m@a);ok=a@b>.8;s.sa[i]=m if ok else a;s.sb[i]=m if ok else b
    @staticmethod
    def arc(cx,cy,r,a0,a1,s=.03): return Voie(arcpts(cx,cy,r,a0,a1,s),abs(a1-a0)>=359.9)
    @staticmethod
    def poly(p): return Voie(list(orient(p).exterior.coords),True)
    def seg(s,u): return int(np.clip(np.searchsorted(s.u,u+1e-7,'right')-1,0,len(s.t)-1))
    def P(s,u,o=0,i=None):
        i=s.seg(u) if i is None else i;f=(u-s.u[i])/(s.u[i+1]-s.u[i]);return (s.p[i]+s.m[i]*o)*(1-f)+(s.p[i+1]+s.m[i+1]*o)*f
    def N(s,u,i=None):
        i=s.seg(u) if i is None else i;f=(u-s.u[i])/(s.u[i+1]-s.u[i]);n=s.sb[i]*(1-f)+s.sa[i+1]*f;return n/np.linalg.norm(n)
    def proche(s,x,y):
        q=np.array([x,y]);best=(1e9,0)
        for i in range(len(s.t)):
            f=np.clip((q-s.p[i])@s.t[i],0,s.u[i+1]-s.u[i]);d=np.linalg.norm(s.p[i]+s.t[i]*f-q)
            if d<best[0]: best=(d,s.u[i]+f)
        return best[1]
    def yaw(s,u): t=s.t[s.seg(u)];return math.degrees(math.atan2(t[1],t[0]))   # angle Blender de la tangente
    def coupe(s,u0,u1):
        us=[u0]+[u for u in s.u if u0+1e-3<u<u1-1e-3]+[u1];return Voie([s.P(u) for u in us])
# ouverture dans un mur : centre u, largeur w, z bas/haut relatifs au pied du mur
def O(u,w,zb,zt,f='cintre',cadre=PETD,barre=0,verre=0,rev=None,c2=None): return dict(u=u,w=w,zb=zb,zt=zt,f=f,cadre=cadre,barre=barre,verre=verre,rev=rev,c2=c2 or cadre)
def oforme(o,z0):
    u,w,a,b=o['u'],o['w']/2,o['zb']+z0,o['zt']+z0;f=o['f']
    if f=='rond': return Polygon([(u+w*math.cos(t),(a+b)/2+(b-a)/2*math.sin(t)) for t in np.linspace(0,2*math.pi,17)[:-1]])
    if f=='rect': return rect(u-w,a,u+w,b)
    if f=='plein': r=min(w,b-a)
    elif f=='cintre': r=None
    else: r=min(.35,w*.5)
    if r is None:   # arc surbaissé
        h=min(w*.35,(b-a)*.3);n=7 if w>1.4 else 5
        return Polygon([(u-w,a),(u+w,a)]+[(u+w*math.cos(t),b-h+h*math.sin(t)) for t in np.linspace(0,math.pi,n+1)])
    if f=='plein': return Polygon([(u-w,a),(u+w,a)]+[(u+w*math.cos(t),b-r+r*math.sin(t)) for t in np.linspace(0,math.pi,11)])
    q=[]                                   # rectangle à coins ronds (bas droit si posé au sol)
    for cx,cy,t0 in ((u+w-r,b-r,0),(u-w+r,b-r,90)): q+=[pol(r,t0+30*i,cx,cy) for i in range(4)]
    return Polygon(([(u-w,a)]+[(u+w,a)] if o['zb']<=.02 or f=='porte' else [pol(r,180+30*i,u-w+r,a+r) for i in range(4)]+[pol(r,270+30*i,u+w-r,a+r) for i in range(4)])+q)
def debruite(a):
    """Open Image Denoise (livrée avec bpy) sur une image HDR"""
    import ctypes as C,bpy
    L=C.CDLL(next(p for p in(d+'/bpy/lib/libOpenImageDenoise.so.2' for d in sys.path) if os.path.exists(p)));L.oidnNewDevice.restype=L.oidnNewFilter.restype=C.c_void_p
    h,w=a.shape[:2];a=np.ascontiguousarray(a,'f4').copy();o=np.zeros_like(a);d=C.c_void_p(L.oidnNewDevice(1));L.oidnSetDeviceInt(d,b'numThreads',int(os.environ.get('TH','2')));L.oidnCommitDevice(d);f=C.c_void_p(L.oidnNewFilter(d,b'RT'))
    for n,b in((b'color',a),(b'output',o)): L.oidnSetSharedFilterImage(f,n,C.c_void_p(b.ctypes.data),3,C.c_size_t(w),C.c_size_t(h),C.c_size_t(0),C.c_size_t(0),C.c_size_t(0))
    L.oidnSetFilterBool(f,b'hdr',True);L.oidnCommitFilter(f);L.oidnExecuteFilter(f);m=C.c_char_p();e=L.oidnGetDeviceError(d,C.byref(m));L.oidnReleaseFilter(f);L.oidnReleaseDevice(d)
    if e: print('  OIDN',e,m.value);return a
    return np.maximum(o,0)
def sans_couture(v,ouv):
    """décale le départ d'une voie fermée pour qu'aucune ouverture ne tombe sur la couture"""
    d=lambda u,o:abs((u-o['u']+v.L/2)%v.L-v.L/2)-o['w']/2-.3
    if not v.ferme or not ouv or all(d(0,o)>0 for o in ouv): return v,ouv
    i=max(range(len(v.t)),key=lambda i:min(d(v.u[i],o) for o in ouv));w=Voie(np.roll(v.p[:-1],-i,axis=0),True);return w,[dict(o,u=(o['u']-v.u[i])%v.L) for o in ouv]
FIN=dict(ext='gros',int='petit')     # pièces trop fines pour la carte de lumière : éclairées par sommet
def tris(p):
    o=[]
    for q in ([p] if p.geom_type=='Polygon' else getattr(p,'geoms',[])):
        if q.geom_type!='Polygon' or q.area<1e-4: continue
        for t in shapely.constrained_delaunay_triangles(q).geoms: o+=list(orient(t).exterior.coords)[:3]
    return o
class K(Pack):
    def __init__(k,nom): super().__init__(nom);k.verre=[];k.vb=[];k.rnd=random.Random(nom)
    # ---- primitives brutes
    def tri(k,lot,pos,nor,col,lay,emit=0):
        n=len(pos)
        if not n: return
        col=np.asarray(col,float);col=np.tile(col,(n,1)) if col.ndim==1 else col;nor=np.asarray(nor,float);nor=np.tile(nor,(n,1)) if nor.ndim==1 else nor
        c=np.concatenate([col[:,:3],np.full((n,1),float(emit))],1)
        if lot=='verre': k.verre.append((np.asarray(pos,float),nor,c,np.full(n,lay)));return
        g=k.g[lot];g.pos.append(np.asarray(pos,float));g.nor.append(nor);g.col.append(c);g.lay.append(np.full(n,lay))
    def quads(k,lot,A,B,C,D,nA,nB,nC,nD,cA,cB,cC,cD,lay,emit=0):
        """tableaux (n,3) ; ordre antihoraire vu de face"""
        S=lambda a,b,c,d:np.stack([a,b,c,a,c,d],1).reshape(-1,3);k.tri(lot,S(A,B,C,D),S(nA,nB,nC,nD),S(cA,cB,cC,cD),lay,emit)
    # ---- mur courbe percé
    def mur_v(k,v,z0,z1,t=.3,ouv=(),e=None,i=None,le='ext',li='int',col=True,fl=0,haut=True,bouts=True,bas=False,cb=None):
        """e,i : habillage dehors/dedans = [(hauteur relative du haut de bande, couleur, couche),...] ou None (face non dessinée)"""
        ouv=[o for o in ouv if o];v,ouv=sans_couture(v,ouv);F=[(o,oforme(o,z0)) for o in ouv];trou=unary_union([f for _,f in F]) if F else None
        for sty,s,lot in ((e,1,le),(i,-1,li)):
            if sty is None: continue
            zz=[z0]+[min(z0+b[0],z1) for b in sty];zz[-1]=z1
            Q=[[],[],[],[]];
            for b,(h_,c,lay) in enumerate(sty):
                za,zb=zz[b],zz[b+1]
                if zb-za<1e-3: continue
                c=hexv(c);cols=lambda z:c*(1 if z-z0>1.0 else .72+.28*max(0,z-z0))
                pos=[];nor=[];cl=[]
                for j in range(len(v.t)):
                    u0,u1=v.u[j],v.u[j+1];cell=rect(u0,za,u1,zb)
                    f=1+.05*math.sin(j*12.9898+b*7+z0) 
                    if trou is not None and trou.intersects(cell):
                        T=tris(shapely.set_precision(cell.difference(trou),1e-4))
                    else: T=[(u0,za),(u1,za),(u1,zb),(u0,za),(u1,zb),(u0,zb)]
                    # vu de la droite (dehors) : u va vers la gauche => inverser
                    for a in range(0,len(T),3):
                        for q in (T[a:a+3][::-1] if s<0 else T[a:a+3]):
                            u_=min(max(q[0],u0),u1);x,y=v.P(u_,s*t/2,j);n=v.N(u_,j)*s;pos.append((x,y,q[1]));nor.append((*n,0));cl.append(cols(q[1])*f)
                k.tri(lot,pos,nor,np.clip(np.array(cl),0,1) if cl else [],lay)
        lot0=li if i is not None else le
        # tableaux, encadrements, barreaux
        for o,f in F:
            rc=hexv(o['rev'] or (i or e)[-1][1]);pp=list(orient(f).exterior.coords)[:-1];lt=li if i is not None else le
            A=[];nn=[];
            for a in range(len(pp)):
                q0,q1=pp[a],pp[(a+1)%len(pp)]
                if abs(q0[1]-z0)<1e-3 and abs(q1[1]-z0)<1e-3:
                    # seuil : plaque dans l'épaisseur du mur, sinon on voit le vide sous la porte
                    ua,ub=sorted((q0[0],q1[0]));us=[ua]+[uu for uu in v.u if ua+.02<uu<ub-.02]+[ub];zs=z0+.006;S_=[]
                    for x0,x1 in zip(us[:-1],us[1:]):
                        j_=v.seg((x0+x1)/2);g=[(*v.P(x,oo,j_),zs) for x,oo in((x0,-t/2-.07),(x1,-t/2-.07),(x1,t/2+.07),(x0,t/2+.07))]
                        if np.cross(np.array(g[1])-g[0],np.array(g[2])-g[0])[2]<0: g=g[::-1]
                        S_+=[g[m] for m in(0,1,2,0,2,3)]
                    k.tri(FIN.get(lt,lt),S_,(0,0,1),hexv('#4b5a57'),PLATE);continue
                if q0[1]>z1-1e-3 and q1[1]>z1-1e-3: continue
                ks=max(1,sum(1 for uu in v.u if min(q0[0],q1[0])+.01<uu<max(q0[0],q1[0])-.01)+1)
                for h in range(ks):
                    r0=[q0[m]+(q1[m]-q0[m])*h/ks for m in(0,1)];r1=[q0[m]+(q1[m]-q0[m])*(h+1)/ks for m in(0,1)]
                    du,dz=r1[0]-r0[0],r1[1]-r0[1];l=math.hypot(du,dz) or 1;tn=v.t[v.seg((r0[0]+r1[0])/2)];n=(-dz/l*tn[0],-dz/l*tn[1],du/l)
                    a0,a1=v.P(r0[0],-t/2),v.P(r1[0],-t/2);b0,b1=v.P(r0[0],t/2),v.P(r1[0],t/2)
                    A+=[(*a0,r0[1]),(*a1,r1[1]),(*b1,r1[1]),(*a0,r0[1]),(*b1,r1[1]),(*b0,r0[1])] if 0 else [(*a0,r0[1]),(*b0,r0[1]),(*b1,r1[1]),(*a0,r0[1]),(*b1,r1[1]),(*a1,r1[1])];nn+=[n]*6
            # orientation : vérifier la première face
            if A:
                A_=np.array(A);N_=np.array(nn);fn=np.cross(A_[1::3]-A_[::3],A_[2::3]-A_[::3]);fl_=(fn*N_[::3]).sum(1)<0
                A3=A_.reshape(-1,3,3);A3[fl_]=A3[fl_][:,::-1];k.tri(FIN.get(lt,lt),A3.reshape(-1,3),N_,rc*.92,CONC)
            if o['cadre']:
                w=.13 if o['w']>1 else .09;ring=f.buffer(w,join_style=2,mitre_limit=2).difference(f.buffer(.001)).intersection(rect(f.bounds[0]-1,z0+(0 if o['zb']<=.02 else -9),f.bounds[2]+1,z1-.02))
                for sty,s,lot,cc in ((e,1,le,o['cadre']),(i,-1,li,o['c2'])):
                    if sty is None or not cc: continue
                    off=s*(t/2+.045);c=hexv(cc);pos=[];nor=[]
                    T=[]
                    for j in range(len(v.t)):
                        g=ring.intersection(rect(v.u[j],-99,v.u[j+1],99)) if ring.bounds[0]<v.u[j+1] and ring.bounds[2]>v.u[j] else None
                        if g is None or g.is_empty: continue
                        T=tris(g)
                        for a in range(0,len(T),3):
                            for q in (T[a:a+3][::-1] if s<0 else T[a:a+3]): u_=min(max(q[0],v.u[j]),v.u[j+1]);pos.append((*v.P(u_,off,j),q[1]));nor.append((*(v.N(u_,j)*s),0))
                    k.tri(FIN.get(lot,lot),pos,nor,c,METAL)
                    ex=f.buffer(w,join_style=2,mitre_limit=2);pq=list(orient(ex).exterior.coords)[:-1];pos=[];nor=[]
                    for a in range(len(pq)):
                        q0,q1=pq[a],pq[(a+1)%len(pq)]
                        if o['zb']<=.02:
                            if q0[1]<z0 and q1[1]<z0: continue
                            q0=(q0[0],max(q0[1],z0));q1=(q1[0],max(q1[1],z0))
                        du,dz=q1[0]-q0[0],q1[1]-q0[1];l=math.hypot(du,dz)
                        if l<1e-4: continue
                        tn=v.t[v.seg((q0[0]+q1[0])/2)];n=(dz/l*tn[0],dz/l*tn[1],-du/l);a0,a1=v.P(q0[0],s*t/2),v.P(q1[0],s*t/2);b0,b1=v.P(q0[0],off),v.P(q1[0],off)
                        w4=[(*a0,q0[1]),(*b0,q0[1]),(*b1,q1[1]),(*a1,q1[1])];fn=np.cross(np.array(w4[1])-w4[0],np.array(w4[2])-w4[0])
                        if fn@np.array(n)<0: w4=w4[::-1]
                        pos+=[w4[m] for m in(0,1,2,0,2,3)];nor+=[n]*6
                    k.tri(FIN.get(lot,lot),pos,nor,c*1.1,METAL)
            zb,zt=o['zb']+z0,o['zt']+z0
            if o['barre']:
                n=max(2,round(o['w']/.2));c=o['barre'] if isinstance(o['barre'],str) else DRK
                for a in range(1,n):
                    uu=o['u']-o['w']/2+o['w']*a/n;g=f.intersection(sg.LineString([(uu,zb-1),(uu,zt+1)]))
                    if g.is_empty: continue
                    x,y=v.P(uu,.02);k.tige('petit',[(x,y,g.bounds[1]),(x,y,g.bounds[3])],.018,c,m=4)
                for h in ((.5,) if zt-zb<1.6 else (.3,.7)):
                    z=zb+(zt-zb)*h;k.tige('petit',[(*v.P(o['u']-o['w']/2,.02),z),(*v.P(o['u']+o['w']/2,.02),z)],.022,c,m=4)
            if o['verre']:
                pos=[];nor=[]
                for s in(1,-1):
                    T=tris(f)
                    for a in range(0,len(T),3):
                        for q in (T[a:a+3][::-1] if s<0 else T[a:a+3]): pos.append((*v.P(q[0],-.05+s*.005),q[1]));nor.append((*(v.N(q[0])*s),0))
                k.tri('verre',pos,nor,hexv('#7fb0aa'),METAL)
        # dessus / dessous / bouts
        cc=hexv(cb or (e or i)[-1][1])
        if haut:
            J=range(len(v.t));A=np.array([(*(v.p[j]+v.m[j]*-t/2),z1) for j in J]);B=np.array([(*(v.p[j]+v.m[j]*t/2),z1) for j in J]);C=np.array([(*(v.p[j+1]+v.m[j+1]*t/2),z1) for j in J]);D=np.array([(*(v.p[j+1]+v.m[j+1]*-t/2),z1) for j in J]);U=np.tile([0,0,1.],(len(A),1));q=np.tile(cc*1.05,(len(A),1)).clip(0,1);k.quads(le if e is not None else li,A,B,C,D,U,U,U,U,q,q,q,q,CONC)
        if bas:
            J=range(len(v.t));A=np.array([(*(v.p[j]+v.m[j]*-t/2),z0) for j in J]);B=np.array([(*(v.p[j]+v.m[j]*t/2),z0) for j in J]);C=np.array([(*(v.p[j+1]+v.m[j+1]*t/2),z0) for j in J]);D=np.array([(*(v.p[j+1]+v.m[j+1]*-t/2),z0) for j in J]);U=np.tile([0,0,-1.],(len(A),1));q=np.tile(cc*.8,(len(A),1));k.quads(li if i is not None else le,D,C,B,A,U,U,U,U,q,q,q,q,CONC)
        if bouts and not v.ferme:
            for u,j,s in ((0,0,-1),(v.L,len(v.t)-1,1)):
                a,b=v.P(u,-t/2,j),v.P(u,t/2,j);n=(*(v.t[j]*s),0);q=[(*a,z0),(*b,z0),(*b,z1),(*a,z1)]
                if s>0: q=q[::-1]
                fn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);q=q if fn@np.array(n)>0 else q[::-1];k.tri(lot0,[q[m] for m in(0,1,2,0,2,3)],n,cc*.95,CONC)
        if col: k.col_mur(v,z0,z1,t,ouv,fl)
    def col_mur(k,v,z0,z1,t,ouv=(),fl=0):
        v,ouv=sans_couture(v,ouv)
        for j in range(len(v.t)):
            u0,u1=v.u[j],v.u[j+1];cu=sorted({u0,u1,*[x for o in ouv for x in(o['u']-o['w']/2,o['u']+o['w']/2) if u0<x<u1]});ang=math.degrees(math.atan2(v.t[j][1],v.t[j][0]))
            for a,b in zip(cu,cu[1:]):
                if b-a<.02: continue
                m=(a+b)/2;c=v.P(m,0,j);hl=(b-a)/2+(.02 if t<.5 else t*.06);iv=sorted((o['zb']+z0,min(z1,o['zt']+z0)) for o in ouv if abs(o['u']-m)<o['w']/2)
                z=z0
                for za,zb in iv:
                    if za-z>.05: k.box(*c,hl,t/2,z,za,ang,fl)
                    z=max(z,zb)
                if z1-z>.05: k.box(*c,hl,t/2,z,z1,ang,fl)
        for o in ouv:
            if o['barre'] or o['verre']:
                c=v.P(o['u'],.02);k.box(*c,o['w']/2,.04,o['zb']+z0,o['zt']+z0,v.yaw(o['u']),1)
    # ---- dalle : polygone, dessus décoré, dessous, chants
    def dalle(k,poly,z0,z1,c=CON,lay=CONC,cb=None,lb=CONC,cs=None,le='ext',li=None,dec=(),chant=True,dessus=True,dessous=True):
        """le : lot du dessus et des chants ; li : lot du dessous (défaut = le). dec=[(polygone,couleur,couche)] peints dans le dessus sans superposition"""
        poly=orient(poly) if poly.geom_type=='Polygon' else poly
        if dessus:
            reste=poly;parts=[]
            for p,cc,l in dec: parts.append((p.intersection(reste),cc,l));reste=reste.difference(p)
            for p,cc,l in [*parts,(reste,c,lay)]:
                T=tris(p)
                if T: k.tri(le,[(x,y,z1) for x,y in T],(0,0,1),hexv(cc),l)
        if dessous and z0<z1:
            T=tris(poly);T=[q for a in range(0,len(T),3) for q in T[a:a+3][::-1]];k.tri(li or le,[(x,y,z0) for x,y in T],(0,0,-1),hexv(cb or c),lb)
        if chant and z0<z1:
            for g in ([poly] if poly.geom_type=='Polygon' else poly.geoms):
                for R in [g.exterior,*g.interiors]:
                    q=list(R.coords);v=Voie(q,True);k.balaye(v,[(0,z0),(0,z1)],cs or c,CONC,le)
    # ---- balayage d'un profil (o,z) le long d'une voie. profil parcouru de bas en haut, face vers o+ ; profil fermé : boucler le premier point
    def balaye(k,v,prof,c=CON,lay=CONC,lot='ext',emit=0,bouts=False,lisse=.75):
        p=np.array(prof,float);d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1);ok=l>1e-6;n=np.stack([d[:,1],-d[:,0]],1)/np.maximum(l,1e-9)[:,None];M=len(d);clos=np.allclose(p[0],p[-1]);J=len(v.t);c=hexv(c)
        for m in range(M):
            if not ok[m]: continue
            pa=n[m-1] if (m>0 or clos) else n[m];pb=n[(m+1)%M] if (m<M-1 or clos) else n[m];na=n[m]+pa if n[m]@pa>lisse else n[m];nb=n[m]+pb if n[m]@pb>lisse else n[m];na=na/np.linalg.norm(na);nb=nb/np.linalg.norm(nb)
            (o0,z0),(o1,z1)=p[m],p[m+1]
            Q=lambda i,o,z:np.concatenate([v.p[i]+v.m[i]*o,np.full((len(i),1),z)],1);I=np.arange(J);NN=lambda s,nn:np.concatenate([s*nn[0],np.full((len(s),1),nn[1])],1)
            A,B,C,D=Q(I,o0,z0),Q(I+1,o0,z0),Q(I+1,o1,z1),Q(I,o1,z1);cc=np.tile(c,(J,1))
            k.quads(lot,A,B,C,D,NN(v.sb[I],na),NN(v.sa[I+1],na),NN(v.sa[I+1],nb),NN(v.sb[I],nb),cc,cc,cc,cc,lay,emit)
        if bouts and not v.ferme:
            q=Polygon(prof);T=tris(q)
            for i,j,s in ((0,0,-1),(J,J-1,1)):
                pos=[(*(v.p[i]+v.m[i]*o),z) for o,z in T];fn=np.cross(np.array(pos[1])-pos[0],np.array(pos[2])-pos[0]);nn=(*(v.t[j]*s),0)
                if fn@np.array(nn)<0: pos=[w for a in range(0,len(pos),3) for w in pos[a:a+3][::-1]]
                k.tri(lot,pos,nn,c,lay,emit)
    # ---- révolution
    def tour(k,lot,prof,x=0,y=0,z=0,c=CON,lay=CONC,n=24,a0=0,a1=360,emit=0,lisse=.75):
        """profil (r,z) de bas en haut, face vers l'extérieur"""
        v=Voie([pol(1,a0+(a1-a0)*i/n) for i in range(n+1)],a1-a0>=359.9);p=np.array(prof,float);A=np.radians(np.linspace(a0,a1,n+1));cs=np.stack([np.cos(A),np.sin(A)],1);d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1);nn=np.stack([d[:,1],-d[:,0]],1)/np.maximum(l,1e-9)[:,None];M=len(d);c=hexv(c)
        for m in range(M):
            if l[m]<1e-6: continue
            pa=nn[m-1] if m>0 else nn[m];pb=nn[m+1] if m<M-1 else nn[m];na=nn[m]+pa if nn[m]@pa>lisse else nn[m];nb=nn[m]+pb if nn[m]@pb>lisse else nn[m];na=na/np.linalg.norm(na);nb=nb/np.linalg.norm(nb)
            Q=lambda q,r,h:np.concatenate([q*r+[x,y],np.full((len(q),1),h+z)],1);NN=lambda q,w:np.concatenate([q*w[0],np.full((len(q),1),w[1])],1);a,b=cs[:-1],cs[1:];cc=np.tile(c,(n,1))
            (r0,z0),(r1,z1)=p[m],p[m+1];q=[Q(a,r0,z0),Q(b,r0,z0),Q(b,r1,z1),Q(a,r1,z1)];w=[NN(a,na),NN(b,na),NN(b,nb),NN(a,nb)]
            if r0<1e-4: k.tri(lot,np.stack([q[0],q[2],q[3]],1).reshape(-1,3),np.stack([w[0],w[2],w[3]],1).reshape(-1,3),c,lay,emit)
            elif r1<1e-4: k.tri(lot,np.stack([q[0],q[1],q[2]],1).reshape(-1,3),np.stack([w[0],w[1],w[2]],1).reshape(-1,3),c,lay,emit)
            else: k.quads(lot,*q,*w,cc,cc,cc,cc,lay,emit)
    def tige(k,lot,pts,r,c=STL,m=5,lay=METAL,ferme=False,emit=0,bouts=False):
        if np.max(r)<.2: lot=FIN.get(lot,lot)
        p=np.array(pts,float);N=len(p);R=[];NR=[];t0=None
        for i in range(N):
            a=p[i-1] if i>0 or ferme else p[i];b=p[(i+1)%N] if i<N-1 or ferme else p[i];t=(b-a);t/=np.linalg.norm(t)
            if t0 is None: up=np.array([0,0,1.]) if abs(t[2])<.9 else np.array([1.,0,0])
            s=np.cross(t,up);s/=np.linalg.norm(s);up=np.cross(s,t);t0=t;th=np.arange(m)*2*math.pi/m+math.pi/m;q=np.outer(np.cos(th),s)+np.outer(np.sin(th),up);R.append(p[i]+q*(r[i] if hasattr(r,'__len__') else r));NR.append(q)
        R=np.array(R);NR=np.array(NR);I=np.arange(N if ferme else N-1);K_=(I+1)%N;j=np.arange(m);j1=(j+1)%m;G=lambda X,i,jj:X[np.ix_(i,jj)].reshape(-1,3);c=hexv(c);cc=np.tile(c,(len(I)*m,1))
        k.quads(lot,G(R,I,j),G(R,I,j1),G(R,K_,j1),G(R,K_,j),G(NR,I,j),G(NR,I,j1),G(NR,K_,j1),G(NR,K_,j),cc,cc,cc,cc,lay,emit) if np.dot(np.cross(R[0][1]-R[0][0],R[1][0]-R[0][0]),NR[0][0]+NR[0][1])>0 else k.quads(lot,G(R,I,j1),G(R,I,j),G(R,K_,j),G(R,K_,j1),G(NR,I,j1),G(NR,I,j),G(NR,K_,j),G(NR,K_,j1),cc,cc,cc,cc,lay,emit)
        if bouts:
            for q,nn in ((R[0],p[0]-p[1]),(R[-1],p[-1]-p[-2])):
                T=[w for i in range(1,m-1) for w in(q[0],q[i],q[i+1])];fn=np.cross(T[1]-T[0],T[2]-T[0]);T=T if fn@nn>0 else [w for a in range(0,len(T),3) for w in T[a:a+3][::-1]];k.tri(lot,T,nn/np.linalg.norm(nn),c,lay,emit)
    # ---- collisions en secteurs
    def col_sect(k,r0,r1,a0,a1,z0,z1,trous=(),fl=0,cx=0,cy=0,s=.05):
        """anneau ou secteur moins trous (secteurs r0,r1,a0,a1)"""
        T=[]
        for t in trous:
            for d in(-360,0,360):
                if t[2]+d<a1 and t[3]+d>a0 and t[0]<r1 and t[1]>r0: T.append((t[0],t[1],t[2]+d,t[3]+d))
        R=sorted({r0,r1,*[x for t in T for x in t[:2] if r0<x<r1]})
        for ra,rb in zip(R,R[1:]):
            if rb-ra<.02: continue
            U=[(a0,a1)]
            for t in T:
                if t[0]<rb-.01 and t[1]>ra+.01: U=[w for a,b in U for w in((a,min(b,t[2])),(max(a,t[3]),b)) if w[1]-w[0]>.02]
            for a,b in U:
                n=max(1,math.ceil(abs(math.radians(b-a))*rb/math.sqrt(8*rb*s)));da=(b-a)/n
                for i in range(n):
                    m=a+da*(i+.5);rm=(ra+rb)/2;hw=(ra if rb-ra>4 and T else rb)*math.tan(math.radians(da)/2) if 0 else rb*math.tan(math.radians(da)/2)
                    k.box(*pol(rm,m,cx,cy),(rb-ra)/2,hw+.01,z0,z1,m,fl)
    # ---- escalier le long d'une voie (u croissant = monte)
    def escalier(k,v,o0,o1,z0,z1,lot='int',c=CON,lay=CONC,nez=OCR,plein=None,cs=None,ep=.22,contre=True,fl=0,marche=.18,cotes=True,dessous=True):
        """o0<o1. plein=z : massif jusqu'à z. Collision = rampes"""
        n=max(2,round((z1-z0)/marche));h=(z1-z0)/n;du=v.L/n;c=hexv(c);cs=hexv(cs or c);G=lambda u,o,z:(*v.P(min(max(u,0),v.L),o),z)
        for i in range(n):
            u0,u1=i*du,(i+1)*du;z=z0+(i+1)*h;t=v.t[v.seg((u0+u1)/2)];cc=c*(1.06 if i%2 else .97)
            A,B,C,D=G(u0,o0,z),G(u0,o1,z),G(u1,o1,z),G(u1,o0,z);q=[A,B,C,A,C,D]
            m=np.cross(np.array(B)-A,np.array(C)-A)[2]>0;q=q if m else [A,C,B,A,D,C]
            if nez and u1-u0>.2:
                un=u0+.05;E,F=G(un,o1,z),G(un,o0,z);T=[A,B,E,A,E,F] if m else [A,E,B,A,F,E];k.tri(lot,T,(0,0,1),hexv(nez),METAL);q=[F,E,C,F,C,D] if m else [F,C,E,F,D,C]
            k.tri(lot,q,(0,0,1),cc.clip(0,1),lay)
            if contre:
                q=[G(u0,o0,z-h),G(u0,o1,z-h),B,A];nn=(-t[0],-t[1],0);fn=np.cross(np.array(q[1])-q[0],np.array(q[2])-q[0]);q=q if fn@np.array(nn)>0 else q[::-1];k.tri(lot,[q[w] for w in(0,1,2,0,2,3)],nn,c*.72,lay)
        if cotes: k.limons(v,o0,o1,z0,z1,h,lot,cs,METAL if lay==PLATE else CONC,plein,ep,dessous)
        k.col_rampe(v,o0,o1,z0,z1,plein,fl)
    def limons(k,v,o0,o1,z0,z1,h,lot,cs,lay,plein=None,ep=.22,dessous=True,e=.07,d=.05):
        """flancs pleins d'un escalier : une seule bande continue par côté (sommets communs = un seul îlot de lumière), arête haute droite au-dessus des marches"""
        L=v.L;p=(z1-z0)/L;Z=lambda u:z0+p*u;haut=lambda u:min(Z(u)+h+d,z1+.012);bas=(lambda u:plein) if plein is not None else (lambda u:max(z0,Z(u)-ep))
        us={0.,L,*[float(u) for u in v.u]};uc=(z1+.012-h-d-z0)/p;ub=ep/p
        for u in(uc,ub):
            if 0<u<L and min(abs(u-x) for x in us)>.02: us.add(u)
        us=sorted(us);pc=[x for x,y in zip(us,us[1:]) if y-x>1e-4]+[us[-1]];us=pc;C_=np.asarray(cs,float)
        def bande(f,g,nf,c):
            """bande entre deux lignes u->(o,z) ; nf(u) = normale voulue"""
            for a,b in zip(us,us[1:]):
                A,B,C,D=[np.array((*v.P(u,q[0]),q[1])) for u,q in((a,f(a)),(b,f(b)),(b,g(b)),(a,g(a)))]
                if np.linalg.norm(A-D)<1e-4 and np.linalg.norm(B-C)<1e-4: continue
                n=[np.asarray(nf(u),float) for u in(a,b,b,a)];q=[0,1,2,0,2,3];Q=[A,B,C,D];fn=np.cross(B-A,C-A)+np.cross(C-A,D-A);q=q if fn@n[0]>0 else q[::-1]
                t=[(Q[x],n[x]) for x in q];T=[y for w in(0,3) if np.linalg.norm(np.cross(t[w+1][0]-t[w][0],t[w+2][0]-t[w][0]))>1e-6 for y in t[w:w+3]]
                if T: k.tri(lot,[x for x,_ in T],[y for _,y in T],c,lay)
        for o,s in((o0,-1),(o1,1)):
            oi=o-s*e;m=lambda u,s=s:(*(v.N(u)*s),0.);mi=lambda u,s=s:(*(-v.N(u)*s),0.)
            bande(lambda u:(o,bas(u)),lambda u:(o,haut(u)),m,C_);bande(lambda u:(o,haut(u)),lambda u:(oi,haut(u)),lambda u:(0,0,1),C_*1.08);bande(lambda u:(oi,haut(u)),lambda u:(oi,Z(u)-.01),mi,C_)
            t=v.t[0];q=[np.array((*v.P(0,x),z)) for x,z in((o,bas(0)),(oi,bas(0)),(oi,haut(0)),(o,haut(0)))];fn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if fn[:2]@-t>0 else q[::-1];k.tri(lot,[q[w] for w in(0,1,2,0,2,3)],(*-t,0),C_,lay)
        t=v.t[-1];zf=plein if plein is not None else z1-ep;q=[np.array((*v.P(L,x),z)) for x,z in((o0,zf),(o1,zf),(o1,z1),(o0,z1))];fn=np.cross(q[1]-q[0],q[2]-q[0]);q=q if fn[:2]@t>0 else q[::-1];k.tri(lot,[q[w] for w in(0,1,2,0,2,3)],(*t,0),C_,lay)
        if plein is None and dessous: bande(lambda u:(o0,bas(u)),lambda u:(o1,bas(u)),lambda u:(0,0,-1.),C_*.85)
    def col_rampe(k,v,o0,o1,z0,z1,plein=None,fl=0,lmax=1.6):
        us=[0.]
        for j in range(len(v.t)):
            l=v.u[j+1]-v.u[j];m=max(1,math.ceil(l/lmax)) if len(v.t)<2 or l>4 else 1
            us+=[v.u[j]+l*(i+1)/m for i in range(m)] if len(v.t)>1 else []
        if len(v.t)==1: us=[0,v.L]
        Z=lambda u:z0+(z1-z0)*u/v.L;om=(o0+o1)/2;w=abs(o1-o0)
        for a,b in zip(us,us[1:]):
            p,q=v.P(a,om,v.seg((a+b)/2)),v.P(b,om,v.seg((a+b)/2));d=q-p;l=np.linalg.norm(d);d/=l;p1,q1=v.P(a,o1),v.P(b,o1);p2,q2=v.P(a,o0),v.P(b,o0);ex=max(0,(max(np.linalg.norm(q1-p1),np.linalg.norm(q2-p2))-l)/2)+.01;g=(Z(b)-Z(a))/l
            p=p-d*ex;q=q+d*ex;k.rampe(*p,*q,w,Z(a)-g*ex,Z(b)+g*ex,fl)
            if plein is not None and Z(a)-plein>.1: m=(p+q)/2;k.box(*m,l/2,w/2,plein,Z(a)-g*ex+.01,math.degrees(math.atan2(d[1],d[0])),fl)
    # ---- garde-corps
    def garde(k,v,o=0,z=0,h=1.05,trous=(),lot='petit',c=PETL,main=OCR,pas=1.7,lisses=2,col=True,r=.028,plaque=None):
        """z : nombre ou fonction z(u). trous=[(u0,u1)]"""
        Z=z if callable(z) else (lambda u:z);iv=[(0,v.L)]
        for a,b in sorted(trous): iv=[w for x,y in iv for w in((x,min(y,a)),(max(x,b),y)) if w[1]-w[0]>.15]
        for a,b in iv:
            us=[a]+[u for u in v.u if a+.05<u<b-.05]+[b];pt=lambda u,dz:(*v.P(u,o),Z(u)+dz)
            k.tige(lot,[pt(u,h) for u in us],r*1.3,main,4,bouts=True)
            for i in range(lisses): k.tige(lot,[pt(u,h*(i+1)/(lisses+1)) for u in us],r*.6,c,3)
            n=max(1,round((b-a)/pas))
            for i in range(n+1): u=a+(b-a)*i/n;k.tige(lot,[pt(u,-.02),pt(u,h)],r,c,3)
            if plaque: k.balaye(v.coupe(a,b),[(o-.012,Z(a)+.1),(o+.012,Z(a)+.1),(o+.012,Z(a)+h-.12),(o-.012,Z(a)+h-.12),(o-.012,Z(a)+.1)],plaque,METAL,lot)
            if col:
                for x,y in zip(us,us[1:]):
                    m=max(1,math.ceil(abs(Z(y)-Z(x))/.4))
                    for i in range(m):
                        p,q=x+(y-x)*i/m,x+(y-x)*(i+1)/m;A,B=v.P(p,o),v.P(q,o);d=B-A;k.box(*((A+B)/2),np.linalg.norm(d)/2+.02,.04,min(Z(p),Z(q)),max(Z(p),Z(q))+h,math.degrees(math.atan2(d[1],d[0])),1)
    # ---- texte plat (police intégrée de Blender), posé sur un plan vertical ; a = angle Blender de la normale
    _tx={}
    def texte(k,lot,s,x,y,z,h,a,c=CRM,emit=0,sol=False,ep=.012):
        import bpy
        if s not in K._tx:
            cu=bpy.data.curves.new('t','FONT');cu.body=s;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=2;ob=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(ob);bpy.context.view_layer.update();me=ob.to_mesh();me.calc_loop_triangles();V=np.array([w.co[:2] for w in me.vertices]);T=np.array([t.vertices[:] for t in me.loop_triangles]);
            q=V[T];e1,e2=q[:,1]-q[:,0],q[:,2]-q[:,0];s_=e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]<0;q[s_]=q[s_][:,::-1];K._tx[s]=q.reshape(-1,2);ob.to_mesh_clear();bpy.data.objects.remove(ob)
        q=K._tx[s]*h*1.35;A=math.radians(a)
        if sol: u=np.array([-math.sin(A),math.cos(A)]);w=-np.array([math.cos(A),math.sin(A)]);pos=np.concatenate([np.outer(q[:,0],-u)*-1+np.outer(q[:,1],w)+[x,y],np.full((len(q),1),z)],1);n=(0,0,1)
        else: u=np.array([-math.sin(A),math.cos(A)]);pos=np.concatenate([np.outer(q[:,0],u)+[x+ep*math.cos(A),y+ep*math.sin(A)],(z+q[:,1])[:,None]],1);n=(math.cos(A),math.sin(A),0)
        fn=np.cross(pos[1]-pos[0],pos[2]-pos[0])
        if fn@np.array(n)<0: pos=pos.reshape(-1,3,3)[:,::-1].reshape(-1,3)
        k.tri(lot,pos,n,hexv(c),CLOTH,emit)
    def peint(k,v,face,t,poly,c,lot='int',lay=PEEL,off=.012,emit=0):
        """motif peint sur un mur courbe : polygone shapely en (u,z absolu) ; face=1 dehors, -1 dedans"""
        for g in ([poly] if poly.geom_type=='Polygon' else getattr(poly,'geoms',[])):
            for j in range(len(v.t)):
                if g.bounds[0]>v.u[j+1] or g.bounds[2]<v.u[j]: continue
                T=tris(g.intersection(rect(v.u[j],-99,v.u[j+1],999)));pos=[];nor=[]
                for a in range(0,len(T),3):
                    for q in (T[a:a+3][::-1] if face<0 else T[a:a+3]): u_=min(max(q[0],v.u[j]),v.u[j+1]);pos.append((*v.P(u_,face*(t/2+off),j),q[1]));nor.append((*(v.N(u_,j)*face),0))
                k.tri(lot,pos,nor,hexv(c),lay,emit)
    def enseigne(k,v,face,t,s,u,z,h,c=CRM,lot='int',off=.014,emit=0):
        """texte peint qui suit la courbe"""
        if s not in K._tx: k.g['_']=P();k.texte('_',s,0,0,0,1,0);del k.g['_']
        q=K._tx[s]*h*1.35;pos=[];
        for x,y in q: pos.append((*v.P(min(max(u+x*face,0.),v.L),face*(t/2+off)),z+y))
        n=np.array([(*(v.N(min(max(u+x*face,0),v.L))*face),0) for x,_ in q]);p=np.array(pos).reshape(-1,3,3);f=(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])*n[::3]).sum(1)<0;p[f]=p[f][:,::-1];k.tri(lot,p.reshape(-1,3),n,hexv(c),PEEL,emit)
    # ---- luminaires
    def applique(k,x,y,z,a,force=60,c=SOD,nuit=0,lot='petit',g=1.):
        """lampe sodium ronde sur un mur ; a = angle de la normale (Blender)"""
        p=k.modele('applique');k.put(lot,p,x,y,z,a+90,g);dx,dy=pol(.45*g,a);k.lampe(x+dx,y+dy,z-.05,force,c,nuit,.12)
    def neon(k,x,y,z,a,force=55,c=NEO,L_=1.4,lot='petit',nuit=0,pend=0):
        """réglette sous plafond (z = plafond), a = direction de la réglette"""
        q=P();cc=hexv(c);q0=K('t') if 0 else None
        k.put(lot,k.modele('neon'),x,y,z-pend,a)
        if pend:
            for s in(-.5,.5): dx,dy=pol(s,a);k.tige(lot,[(x+dx,y+dy,z-pend),(x+dx,y+dy,z)],.012,DRK,3)
        k.lampe(x,y,z-pend-.22,force,c,nuit,.3)
    def suspension(k,x,y,z,force=80,c=SOD,pend=.8,lot='petit',g=1.,nuit=0):
        k.put(lot,k.modele('cloche'),x,y,z-pend,0,g);k.tige(lot,[(x,y,z-pend+.2),(x,y,z)],.012,DRK,3);k.lampe(x,y,z-pend-.12,force,c,nuit,.12)
    _md={}
    def modele(k,n):
        if n in K._md: return K._md[n]
        p=L()
        if n=='applique': p.box(.3,.06,.2,0,-.03,-.1,PETD,b=0);p.lathe([(0,-.13),(.1,-.09),(.13,.02),(.13,.04)],0,-.15,0,'#ffd9a4',n=14,emit=1);p.lathe([(.2,.03),(.13,.11),(0,.14)],0,-.15,0,PETD,n=14)
        if n=='neon': p.box(1.4,.22,.07,0,0,-.07,PETD,b=.02);p.box(1.28,.045,.04,0,-.05,-.105,'#e4fbff',b=0,emit=1);p.box(1.28,.045,.04,0,.05,-.105,'#e4fbff',b=0,emit=1)
        if n=='cloche': p.lathe([(.36,.0),(.3,.08),(.12,.22),(0,.26)],0,0,0,PETD,n=16);_int(p,[(.355,0),(.12,.17),(0,.17)],16,CRM);p.lathe([(0,-.04),(.09,.03),(.06,.13)],0,0,0,'#ffe2b8',n=12,emit=1)
        if n=='lit_c':
            for x in(-.94,.94): p.box(.06,.86,.62 if x<0 else .5,x,0,0,PETD)
            p.box(1.9,.86,.09,0,0,.32,PET);p.box(1.86,.82,.15,0,0,.41,CRM,CLOTH,b=.05);p.box(.38,.6,.12,-.7,0,.55,WHT,CLOTH,b=.05)
        if n in('couv_a','couv_b','couv_c'): p.box(1.2,.9,.1,.32,0,.5,{'couv_a':OCR,'couv_b':'#8b9d7a','couv_c':PETL}[n],CLOTH,b=.045);p.box(.3,.88,.07,-.2,0,.59,CRM,CLOTH,b=.03)
        if n=='wc_c': p.lathe([(.17,0),(.14,.2),(.25,.42),(0,.34)],c=STL,n=14);p.box(.42,.16,.42,0,.3,.42,STL,b=.05)
        if n=='lav_c': p.lathe([(.05,.6),(.27,.84),(0,.76)],0,0,0,WHT,n=14);p.tube([(0,.2,.84),(0,.2,1.02),(0,.06,1.0)],.018,STL,m=3);p.box(.42,.03,.5,0,.24,1.2,'#a9c8c0',b=0);p.box(.05,.05,.65,0,.12,0,STL,b=0)
        if n=='tab_c': p.box(.9,.5,.05,0,0,.74,WOD,WOOD,b=.02);p.tube([(-.38,-.2,0),(-.38,.2,.74)],.02,PETD,m=4);p.tube([(.38,-.2,0),(.38,.2,.74)],.02,PETD,m=4);p.cyl(.17,.05,.1,-.5,.42,OCR,n=14);p.cyl(.03,.42,.1,-.5,0,PETD,n=8)
        if n=='etag_c':
            p.box(1.0,.24,.04,0,-.12,0,WOD,WOOD,b=0)
            for i,(w,h,c) in enumerate(((.06,.24,OCR),(.05,.28,CRM),(.07,.22,PETL),(.05,.26,RED),(.12,.12,STL),(.06,.25,'#8b9d7a'))): p.box(w,.17,h,-.42+i*.09+(.18 if i>3 else 0),-.12,.04,c,CLOTH,b=0)
        if n=='radio': p.box(.3,.12,.2,0,0,0,OCRD,b=.02);p.cyl(.06,.02,-.07,-.07,.1,DRK,axis='y',n=12);p.tube([(.12,0,.2),(.2,0,.5)],.006,STL,m=3)
        if n=='etabli':
            p.box(2.0,.8,.08,0,0,.82,WOD,WOOD,b=.02);p.box(1.8,.6,.05,0,0,.22,WOD,WOOD,b=0)
            for x in(-.9,.9): p.box(.09,.7,.82,x,0,0,PETD,b=0)
            p.box(.18,.26,.16,-.7,-.25,.9,OCR,b=.02);p.cyl(.02,.3,-.7,-.42,1.0,STL,axis='x',n=8);p.box(.4,.14,.06,.3,.1,.9,RED,b=0,rot=(0,0,20));p.cyl(.05,.16,.7,.2,.9,YEL,n=10)
        if n=='perceuse': p.box(.6,.7,.12,0,0,0,DRK,b=.02);p.cyl(.07,1.9,0,.18,0,STL,n=12);p.box(.5,.5,.06,0,-.08,.95,STL,b=.02);p.box(.34,.7,.42,0,-.05,1.55,PET,b=.08);p.cyl(.05,.4,0,-.22,1.2,STL,n=10);p.tube([(.18,-.1,1.7),(.5,-.2,1.45)],.018,OCR,m=4)
        if n=='presse': p.box(1.3,1.1,.5,0,0,0,PETD,b=.05);p.box(.28,.9,1.9,-.5,0,.4,PET,b=.05);p.box(.28,.9,1.9,.5,0,.4,PET,b=.05);p.box(1.3,.9,.5,0,0,2.1,PET,b=.08);p.cyl(.62,.14,.78,0,1.9,OCR,axis='x',n=28,b=.03);p.cyl(.2,.9,0,0,1.2,STL,n=16);p.box(.8,.7,.12,0,0,.55,STL,b=.02)
        if n=='scie': p.box(1.6,1.0,.8,0,0,0,PETL,b=.05);p.box(1.8,1.2,.05,0,0,.82,STL,b=.01);p.cyl(.24,.02,0,0,.85,WHT,axis='y',n=22,b=0);p.box(1.8,.05,.1,0,.35,.87,OCR,b=0)
        if n=='hub': p.lathe([(0,-.09),(.16,-.03)],c='#fff0d0',n=14,emit=1);p.lathe([(.16,-.03),(.2,0)],c=PETD,n=14)
        K._md[n]=p.data();return K._md[n]
    def porte(k,id,v,o,z,type='libre',cote=1,**kw):
        """entité porte au milieu du seuil d'une ouverture de voie"""
        x,y=v.P(o['u'],0);n=v.N(o['u'])*cote;k.ent('porte',x,y,z+o['zb'],round(math.degrees(math.atan2(n[0],-n[1])),1),id=id,w=o['w'],h=round(o['zt']-o['zb'],2),type=type,**kw)
    def cap(k,dx,dy): return round(math.degrees(math.atan2(dx,-dy))%360,1)     # direction Blender -> yaw three
    def spot(k,type,x,y,z=0,vers=None,a=None,**kw):
        """vers=(x,y) regardé, ou a = angle Blender du regard"""
        yaw=0
        if vers is not None: yaw=k.cap(vers[0]-x,vers[1]-y)
        elif a is not None: yaw=k.cap(math.cos(math.radians(a)),math.sin(math.radians(a)))
        n=sum(1 for e in k.ents if e['k']=='spot' and e.get('type')==type);id=kw.pop('id',f'{k.nom[7:] or "p"}_{type}_{n}');k.ent('spot',x,y,z,yaw,id=id,type=type,**kw)
    def ntri(k): return {l:sum(len(a) for a in k.g[l].pos)//3 for l in k.LOTS}|{'verre':sum(len(a[0]) for a in k.verre)//3}
    flou=0;gain=1.;gain_nuit=1.75;MORC=dict(ext=2,int=3,gros=1,petit=3,verre=1)     # MORC : nombre de morceaux (appels de dessin) par sous-lot
    def plaque(k,poly,z): k.occ.append(np.array([(x,y,z) for x,y in tris(poly)],'f4'))
    def cuire(k,res=1024,spp=16,vspp=24):
        """cuisson de pack.Pack.cuire + débruitage OIDN des cartes et lissage des lumières par sommet"""
        import bpy;bl=pack.bl;k.res=res;k.deplier(res);sc=bl.reset();sc.render.threads=int(os.environ.get('TH','2'));ob={}
        for l in k.LOTS:
            if not k.g[l].pos: continue
            d=k.g[l].data();lm=l in('ext','int');ob[l]=bl.mesh(l,d[0],d[1],np.asarray(d[2]),{'UV1':k.UV[l]} if lm else None,bl.mat(1.2,'m'+l))
        for q in k.occ: bl.mesh('occ',q,np.tile([0,0,1.],(len(q),1)),np.tile([.25,.25,.2,0],(len(q),1)),None,bl.mat(0,'mo'))
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];Ls=[]
        for l in k.lamp:
            c=tuple(pack.hexc(l['c']));e=l['e']*(k.gain_nuit if l['n'] else k.gain)
            Ls.append(bl.light('SPOT',(l['x'],l['y'],l['z']),e*3.2,c,l['r'],angle=l['s'],blend=.55) if l['s'] else bl.light('POINT',(l['x'],l['y'],l['z']),e*1.5,c,l['r']))
        cy=sc.cycles;cy.max_bounces=5;cy.diffuse_bounces=4;cy.use_adaptive_sampling=False;cy.sample_clamp_indirect=3;cy.caustics_reflective=False;cy.caustics_refractive=False
        img=bpy.data.images.new('lm',res,res,float_buffer=True,alpha=True)
        for l in('ext','int'):
            if l in ob: nt=ob[l].active_material.node_tree;n=nt.nodes.new('ShaderNodeTexImage');n.image=img;nt.nodes.active=n
        def do(L,fl,n,tg):
            bpy.ops.object.select_all(action='DESELECT')
            for l in L: ob[l].select_set(True);bpy.context.view_layer.objects.active=ob[l]
            cy.samples=n;bpy.ops.object.bake(type='DIFFUSE',pass_filter=fl,target=tg,margin=0,use_clear=True)
        def grab(): a=np.empty(res*res*4,'f4');img.pixels.foreach_get(a);return a.reshape(res,res,4)[::-1].copy()
        S=[l for l in('ext','int') if l in ob];V=[l for l in('gros','petit') if l in ob];k.VC={};k.B={};grp={}
        for l in V:
            for n in('Lamp','Ciel'): ob[l].data.color_attributes.new(n,'FLOAT_COLOR','CORNER')
            d=k.g[l].data();_,grp[l]=np.unique(np.c_[np.round(np.asarray(d[0]).reshape(-1,3)*200),np.round(np.asarray(d[1]).reshape(-1,3)*4)].astype('i8'),axis=0,return_inverse=True);grp[l]=grp[l].ravel()
        for ps in('Lamp','Ciel'):
            t=time.time();sky=ps=='Ciel';bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1 if sky else 0
            for o in Ls: o.hide_render=sky
            for o in ob.values(): o.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0 if sky else 1.2
            if S:
                do(S,{'DIRECT'},spp,'IMAGE_TEXTURES');D=grab();do(S,{'INDIRECT'},spp,'IMAGE_TEXTURES');I=grab();m=D[...,3]>.5
                ix=distance_transform_edt(~m,return_distances=False,return_indices=True);f=lambda a:debruite(np.clip(a[...,:3][ix[0],ix[1]],0,60))
                I=f(I)
                if k.flou: w_=np.maximum(gaussian_filter(m.astype('f4'),k.flou),1e-4);I=np.stack([gaussian_filter(np.where(m,I[...,j],0),k.flou)/w_ for j in range(3)],-1)
                L=np.minimum(f(D),12)+I;k.B[ps]=L[ix[0],ix[1]]
            t1=time.time()
            for l in V:
                me=ob[l].data;a=me.color_attributes[ps];me.color_attributes.active_color=a;me.attributes.active_color=a;me.color_attributes.render_color_index=me.color_attributes.find(ps)
                do([l],{'DIRECT','INDIRECT'},vspp,'VERTEX_COLORS');v=np.empty(len(me.loops)*4,'f4');me.color_attributes[ps].data.foreach_get('color',v);v=np.minimum(v.reshape(-1,4)[:,:3],12);g=grp[l];n=np.bincount(g)
                k.VC[l,ps]=(np.stack([np.bincount(g,v[:,j])/n for j in range(3)],-1)[g]).astype('f4')
            print('  cuisson',ps,'cartes %.0fs sommets %.0fs'%(t1-t,time.time()-t1))
    def deplier(k,res):
        """dépliage xatlas ajusté pour remplir exactement une page res x res"""
        import xatlas
        k.UV={};L_=[l for l in('ext','int') if k.g[l].pos];T=[];t0=time.time()
        for l in L_:
            p=np.concatenate(k.g[l].pos).astype('f4');q=np.round(p*500).astype('i8');_,f,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);tri=inv.ravel().reshape(-1,3).astype('u4');ok=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2]);T.append((l,len(tri),ok,p[f],tri[ok]))
        def essai(d):
            at=xatlas.Atlas()
            for _,_,_,vp,tr in T: at.add_mesh(vp,tr)
            co=xatlas.ChartOptions();co.max_iterations=1;co.max_cost=2.5;co.normal_deviation_weight=1.5;co.max_chart_area=900.;po=xatlas.PackOptions();po.resolution=res if d is None else 0;po.padding=3 if res>1500 else 2;po.bilinear=True;po.bruteForce=False
            if d: po.texels_per_unit=d
            at.generate(co,po);return at
        at=essai(None);d=at.texels_per_unit*res/max(at.width,at.height,1);best=None;lo,hi=0,1e9
        for _ in range(9):
            at=essai(d);m=max(at.width,at.height)
            if at.atlas_count==1 and m<=res: best=at;lo=d;d=min(d*max(1.02,res/m*.985),(lo+hi)/2)
            else: hi=d;d=(lo+hi)/2 if lo else d*min(.93,res/m*.99)
            if lo and hi/lo<1.03: break
        at=best;W_=np.array([at.width,at.height])/res
        for i,(l,n,ok,_,_) in enumerate(T): _,ind,uv=at[i];u=np.zeros((n,3,2),'f4');u[ok]=(uv*W_)[ind];k.UV[l]=u.reshape(-1,2)
        print('  atlas %dx%d dans %d, %.1f texels/m, %.0fs'%(at.width,at.height,res,at.texels_per_unit,time.time()-t0),flush=True)
    def zone_sect(k,id,nom,r0,r1,a0,a1,z0,z1,int_,amb,pas=10,cx=0,cy=0):
        """zone en arc : suite de boîtes serrées qui portent le même id"""
        n=max(1,round(abs(a1-a0)/pas))
        for i in range(n):
            q=[pol(r,a0+(a1-a0)*(i+f)/n,cx,cy) for r in(r0,r1) for f in(0,.5,1)];x=sorted(p[0] for p in q);y=sorted(p[1] for p in q);k.zone(id,nom,(x[0]+x[1])/2,(y[0]+y[1])/2,(x[-1]+x[-2])/2,(y[-1]+y[-2])/2,z0,z1,int_,amb)
    def export(k):
        n=k.nom;k.nom=n+'~';super().export();add_verre(k);fusionne(OUT+k.nom,k.MORC);k.nom=n
        for x in('.bin','_lm.webp','.json'):
            if os.path.exists(OUT+n+'~'+x): os.replace(OUT+n+'~'+x,OUT+n+x)
def add_verre(k):
    """lot supplémentaire facultatif « verre » (même format que gros/petit, à dessiner en transparent). Un moteur qui l'ignore voit des baies ouvertes."""
    f=OUT+k.nom;J=json.load(open(f+'.json'))
    if k.verre:
        blob=bytearray(open(f+'.bin','rb').read());pos,nor,col,lay=[np.concatenate([a[i] for a in k.verre]) for i in range(4)];n=len(pos);A=np.zeros(n,dtype=[('p','<f4',3),('n','i1',3),('l','u1'),('c','u1',4),('u','<i2',2),('e','u1',4)])
        A['p']=np.round(np.stack([pos[:,0],pos[:,2],-pos[:,1]],1),3);A['n']=np.round(np.stack([nor[:,0],nor[:,2],-nor[:,1]],1)*127);A['l']=lay;A['c'][:,:3]=np.round(np.sqrt(np.clip(col[:,:3],0,1))*255);A['e'][:]=(60,60,60,255)
        c=A['p'].reshape(-1,3,3).mean(1);cell=np.floor(c[:,0]/32).astype(int)*1000+np.floor(c[:,2]/32).astype(int);od=np.argsort(cell,kind='stable');A=A.reshape(-1,3)[od].ravel();cell=cell[od];_,first,inv=np.unique(A.view('V28'),return_index=True,return_inverse=True);inv=inv.ravel();tri=inv.reshape(-1,3);A=A[first];cut=np.flatnonzero(np.diff(cell))+1;ch=[]
        for a,b in zip(np.r_[0,cut],np.r_[cut,len(tri)]):
            q=A['p'][tri[a:b]].reshape(-1,3);lo,hi=q.min(0),q.max(0);ch.append([int(a)*3,int(b-a)*3,*[round(float(w),2) for w in (lo+hi)/2],round(float(np.linalg.norm(hi-lo)/2),2)])
        while len(blob)%4: blob.append(0)
        v=len(blob);blob.extend(A.tobytes());i=len(blob);blob.extend(tri.astype('<u4').ravel().tobytes());J['lots']['verre']=dict(n=len(A),v=v,i=i,ni=int(tri.size),stride=28,chunks=ch);open(f+'.bin.tmp','wb').write(blob);os.replace(f+'.bin.tmp',f+'.bin')
    json.dump(J,open(f+'.json.tmp','w'),separators=(',',':'),ensure_ascii=False);os.replace(f+'.json.tmp',f+'.json')
def fusionne(f,MORC):
    """regroupe les triangles en peu de morceaux compacts (k-moyennes) : un morceau = un appel de dessin"""
    from scipy.cluster.vq import kmeans2
    J=json.load(open(f+'.json'));B=bytearray(open(f+'.bin','rb').read())
    for l,S in J['lots'].items():
        nb=MORC.get(l,1);T=np.frombuffer(B,'<u4',S['ni'],S['i']).reshape(-1,3).copy();p=np.ndarray((S['n'],3),'<f4',B,S['v'],(28,4)).copy();c=p[T].mean(1)
        if nb>1:
            u=c*[1,.6,1];g=np.random.default_rng(2).choice(len(u),min(len(u),6000),False);best=None
            for sd in range(6):
                C_,_=kmeans2(u[g],nb,minit='++',seed=sd);q=((u[:,None]-C_)**2).sum(-1);e=q.min(1).mean()
                if best is None or e<best[0]: best=(e,q.argmin(1))
            lab=best[1]
        else: lab=np.zeros(len(T),int)
        o=np.argsort(lab,kind='stable');T=T[o];lab=lab[o];cut=np.flatnonzero(np.diff(lab))+1;ch=[]
        for a,b in zip(np.r_[0,cut],np.r_[cut,len(T)]):
            q=p[T[a:b]].reshape(-1,3);m=(q.min(0)+q.max(0))/2;ch.append([int(a)*3,int(b-a)*3,*[round(float(w),2) for w in m],round(float(np.linalg.norm(q-m,axis=1).max())+.02,2)])
        B[S['i']:S['i']+S['ni']*4]=T.astype('<u4').tobytes();S['chunks']=ch
    open(f+'.bin.tmp','wb').write(B);os.replace(f+'.bin.tmp',f+'.bin');json.dump(J,open(f+'.json.tmp','w'),separators=(',',':'),ensure_ascii=False);os.replace(f+'.json.tmp',f+'.json')
def brut(k):
    """export sans cuisson (aperçu géométrique) dans un dossier à part"""
    k.res=4;k.UV={};k.VC={}
    for l in('ext','int'):
        if k.g[l].pos: k.UV[l]=np.zeros((sum(len(a) for a in k.g[l].pos),2),'f4')
    for l in('gros','petit'):
        if k.g[l].pos: n=sum(len(a) for a in k.g[l].pos);k.VC[l,'Lamp']=np.full((n,3),.25);k.VC[l,'Ciel']=np.full((n,3),.8)
    k.B=dict(Lamp=np.full((4,4,3),.25),Ciel=np.full((4,4,3),.8))
