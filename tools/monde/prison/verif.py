"""verif.py [dossier] : triangles, sols, dégagement et accès de tous les spots (remplissage 0,5 m, rayon 0,35, hauteur 1,9)."""
import json,glob,sys,os,math,numpy as np;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
D=sys.argv[1] if len(sys.argv)>1 else os.path.dirname(os.path.abspath(__file__))+'/../../../monde/assets/pack';F=sorted(f for f in glob.glob(D+'/prison_*.json') if '~' not in f);J={os.path.basename(f)[7:-5]:json.load(open(f)) for f in F}
if 'essai' in J: J.pop('essai')
B=[];C=[];R=[];tt={}
for n,j in J.items():
    t={l:o['ni']//3 for l,o in j['lots'].items()};
    for l in t: tt[l]=tt.get(l,0)+t[l]
    print(n,t,{c:len(v) for c,v in j['col'].items()},'ent',len(j['ent']),'lampes',len(j['lamp']));B+=j['col']['box'];C+=j['col']['cyl'];R+=j['col']['ramp']
print('TOTAL',tt,'=',sum(tt.values()),' ext+gros',tt.get('ext',0)+tt.get('gros',0),' collisions',len(B)+len(C)+len(R))
S=.5;X0=-118;N=472;r=.35
def cells(cx,cz,ext):
    a=np.arange(max(0,math.ceil((cx-ext-X0)/S)),min(N-1,math.floor((cx+ext-X0)/S))+1);b=np.arange(max(0,math.ceil((cz-ext-X0)/S)),min(N-1,math.floor((cz+ext-X0)/S))+1);i,j=np.meshgrid(a,b,indexing='ij');return i.ravel(),j.ravel()
sup=[];blk=[]
def loc(o,x,z): A=math.radians(o[6]);c,s=math.cos(A),math.sin(A);dx,dz=x-o[0],z-o[1];return c*dx-s*dz,s*dx+c*dz
def rect_d(u,w,hx,hz): return np.hypot(np.maximum(np.abs(u)-hx,0),np.maximum(np.abs(w)-hz,0))
for o in B:
    e=math.hypot(o[2],o[3])+r;i,j=cells(o[0],o[1],e);x,z=i*S+X0,j*S+X0;u,w=loc(o,x,z);d=rect_d(u,w,o[2],o[3]);k=i*N+j;m=d<=1e-6;sup.append((k[m],np.full(m.sum(),o[5])));m=d<r;blk.append((k[m],np.full(m.sum(),o[4]),np.full(m.sum(),o[5])))
for o in C:
    i,j=cells(o[0],o[1],o[2]+r);x,z=i*S+X0,j*S+X0;d=np.hypot(x-o[0],z-o[1]);k=i*N+j;m=d<=o[2];sup.append((k[m],np.full(m.sum(),o[4])));m=d<o[2]+r;blk.append((k[m],np.full(m.sum(),o[3]),np.full(m.sum(),o[4])))
def zr(o,w): return o[4]+(o[5]-o[4])*np.clip((w+o[3])/(2*o[3]),0,1)
for o in R:
    e=math.hypot(o[2],o[3])+r;i,j=cells(o[0],o[1],e);x,z=i*S+X0,j*S+X0;u,w=loc(o,x,z);d=rect_d(u,w,o[2],o[3]);k=i*N+j;m=d<=1e-6;h=zr(o,w);sup.append((k[m],h[m]));m=d<r;blk.append((k[m],np.full(m.sum(),o[4]),h[m]))
sk,sz=[np.concatenate(a) for a in zip(*sup)];bk,b0,b1=[np.concatenate(a) for a in zip(*blk)]
q=np.unique(np.stack([sk,np.round(sz*50).astype(int)],1),axis=0);sk,sz=q[:,0],q[:,1]/50
o=np.argsort(bk,kind='stable');bk,b0,b1=bk[o],b0[o],b1[o];lo=np.searchsorted(bk,sk,'left');hi=np.searchsorted(bk,sk,'right');n=hi-lo;ix=np.repeat(np.arange(len(sk)),n);pj=np.arange(n.sum())-np.repeat(np.cumsum(n)-n,n)+np.repeat(lo,n)
bad=(b1[pj]>sz[ix]+.5)&(b0[pj]<sz[ix]+1.9);free=np.bincount(ix,bad,len(sk))==0;sk,sz=sk[free],sz[free]
# garder la plus haute surface dans un paquet de 0,35 m
o=np.lexsort((sz,sk));sk,sz=sk[o],sz[o];keep=np.r_[(sk[1:]!=sk[:-1])|(sz[1:]-sz[:-1]>.3),True];sk,sz=sk[keep],sz[keep];M=len(sk)
I=[];K=[]
for di,dj in((1,0),(0,1),(1,1),(1,-1)):
    k2=sk+di*N+dj;a=np.searchsorted(sk,k2,'left');b=np.searchsorted(sk,k2,'right')
    for s in range(8):
        m=(a+s)<b;w=np.flatnonzero(m);t=a[w]+s;g=np.abs(sz[w]-sz[t])<=.5;I.append(w[g]);K.append(t[g])
I=np.concatenate(I);K=np.concatenate(K);nc,lab=connected_components(coo_matrix((np.ones(len(I)),(I,K)),shape=(M,M)),False)
x,z=(sk//N)*S+X0,(sk%N)*S+X0
def near(e):
    d=np.hypot(x-e['x'],z-e['z']);m=(d<.72)&(np.abs(sz-e['y'])<.6);w=np.flatnonzero(m);return w[np.argmin(d[w])] if len(w) else -1
def exact(e):
    """sol sous le point et 1,9 m libres"""
    px,pz,py=e['x'],e['z'],e['y'];g=-99;ob=[]
    for o in B:
        if abs(o[0]-px)>o[2]+o[3]+1: continue
        u,w=loc(o,px,pz);d=float(rect_d(np.array(u),np.array(w),o[2],o[3]))
        if d==0 and o[5]<py+.5: g=max(g,o[5])
        if d<r and o[5]>py+.46 and o[4]<py+1.9: ob.append(('box',o))
    for o in C:
        d=math.hypot(o[0]-px,o[1]-pz)
        if d<=o[2] and o[4]<py+.5: g=max(g,o[4])
        if d<o[2]+r and o[4]>py+.46 and o[3]<py+1.9: ob.append(('cyl',o))
    for o in R:
        if math.hypot(o[0]-px,o[1]-pz)>o[2]+o[3]+1: continue
        u,w=loc(o,px,pz);d=float(rect_d(np.array(u),np.array(w),o[2],o[3]));h=float(zr(o,w))
        if d==0 and h<py+.5: g=max(g,h)
        if d<r and h>py+.46 and o[4]<py+1.9: ob.append(('ramp',o))
    return g,ob
cnt={};nb={};res=[];main=None
sp=[(n,e) for n,j in J.items() for e in j['ent']]
for n,e in sp: cnt[e['k']]=cnt.get(e['k'],0)+1;nb[e.get('type')]=nb.get(e.get('type'),0)+(e['k']=='spot')
print('ENT',cnt);print('SPOTS',{a:b for a,b in nb.items() if b})
ids=[e['id'] for n,e in sp if e.get('id')];dup={a for a in ids if ids.count(a)>1};print('identifiants en double',dup)
L=[near(e) for _,e in sp];lb=[lab[w] for w in L if w>=0];main=max(set(lb),key=lb.count);print('composante principale',(lab==main).sum(),'cases sur',M)
for (n,e),w in zip(sp,L):
    if e.get('type')=='objet': continue
    if e['k'] in('spot','porte','caisse','baril'):
        g,ob=exact(e)
        if e['k']!='porte' and (abs(g-e['y'])>.12 or ob): print('  SPOT',n,e['k'],e.get('id'),(e['x'],e['y'],e['z']),'sol',round(g,2),'gêne',[(a,o_[:7]) for a,o_ in ob[:2]])
        if w<0: print('  SANS CASE',n,e['k'],e.get('id'),(e['x'],e['y'],e['z']))
        elif lab[w]!=main: print('  ISOLÉ',n,e['k'],e.get('id'),(e['x'],e['y'],e['z']),'île de',(lab==lab[w]).sum())
    if e['k'] in('patrouille','course'):
        for p in e['pts']:
            w=near(dict(x=p[0],y=p[1],z=p[2]))
            if e['k']=='course':
                g,ob=exact(dict(x=p[0],y=p[1],z=p[2]))
                if abs(g-p[1])>.06 or ob: print('  COURSE',e['id'],p,'sol',round(g,2),len(ob),'gênes')
            if w<0 or lab[w]!=main and e['k']=='patrouille': print('  POINT',n,e['id'],p,'sans case' if w<0 else 'isolé')
# fuites : cases accessibles en dessous du sol prévu (trous) et bords
m=(lab==main)&(sz<-7.2);print('cases sous -7,2 :',m.sum(),'; sous -8,6 :',((lab==main)&(sz<-8.6)).sum())
if len(sys.argv)>2:
    from PIL import Image
    for nm,a,b in(('ss',-9,-5),('rdc',-1,1.5),('n1',3,6),('n2',7,9.3),('toit',9.4,16),('haut',18,45)):
        im=np.zeros((N,N,3),'u1');s=(sz>a)&(sz<b);im[sk[s]%N,sk[s]//N]=np.where((lab[s]==main)[:,None],[90,200,170],[230,80,60]);Image.fromarray(im).resize((944,944),0).save(sys.argv[2]+'/col_'+nm+'.png')

print('morceaux',{n:{l:len(o['chunks']) for l,o in j['lots'].items()} for n,j in J.items()});print('courses',{e['id']:len(e['pts']) for _,e in sp if e['k']=='course'})
