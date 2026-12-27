import bpy, sys, json, math, base64, os, numpy as np, shapely
from shapely.geometry import Polygon,Point,LineString,MultiPolygon,box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity
import geo, props, dyn, bl
from geo import *
H=2.6; T=.4
def circ(x,y,r): return Point(x,y).buffer(r,quad_segs=20)
def rr(x0,y0,x1,y1,r=.8):
    b=box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1)); return b.buffer(-r).buffer(r,quad_segs=8) if r>0 else b
def arc(cx,cy,r0,r1,a0,a1,n=64):
    A=[math.radians(a0+(a1-a0)*i/n) for i in range(n+1)]
    return Polygon([(cx+r1*math.cos(a),cy+r1*math.sin(a)) for a in A]+[(cx+r0*math.cos(a),cy+r0*math.sin(a)) for a in A[::-1]]).buffer(0)
def ring(cx,cy,r0,r1): return circ(cx,cy,r1).difference(circ(cx,cy,r0))
def path(pts,w): return LineString(smooth(pts)).buffer(w/2,cap_style=2,join_style=1)
def smooth(p,k=8):
    p=[np.array(q,float) for q in p]
    if len(p)<3: return p
    q=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]];o=[]
    for i in range(1,len(q)-2):
        for j in range(k):
            t=j/k;o.append(.5*((2*q[i])+(-q[i-1]+q[i+1])*t+(2*q[i-1]-5*q[i]+4*q[i+1]-q[i+2])*t*t+(-q[i-1]+3*q[i]-3*q[i+1]+q[i+2])*t**3))
    return o+[p[-1]]
def rot(d,a,x,y,z=0):
    c,s=math.cos(a),math.sin(a);R=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    return d[0]@R.T+[x,y,z],d[1]@R.T,d[2],d[3]
_cache={}
def pdata(n):
    if n not in _cache: _cache[n]=props.make(n)
    return _cache[n]
class Level:
    def __init__(s,name,title,amb=(.05,.09,.1),wallH=H,**meta):
        s.name=name;s.meta=dict(title=title,**meta);s.rooms=[];s.gaps=[];s.inner=[];s.P=[];s.feet=[];s.lights=[];s.ent=[];s.dec=[];s.amb=amb;s.wallH=wallH;s.zones=[]
    def room(s,poly,floor=CONC,fc='#5f7672',low='#2f5c5b',high='#7f9a92',line='#c8672e',wl=PEEL,name=None):
        s.rooms.append(dict(p=poly,floor=floor,fc=fc,low=low,high=high,line=line,wl=wl)); 
        if name: s.zones.append(dict(name=name,x=poly.centroid.x,y=poly.centroid.y,poly=[[round(a,2),round(b,2)] for a,b in poly.simplify(.3).exterior.coords]))
        return poly
    def wall(s,pts,t=.3,smoothp=False): s.inner.append(LineString(smooth(pts) if smoothp else pts).buffer(t/2,cap_style=1,quad_segs=6))
    def solid(s,poly): s.inner.append(poly)
    def decal(s,poly,c,layer=CONC): s.dec.append((poly,c,layer))
    def put(s,n,x,y,a=0,foot=True,light=None):
        d,f,h=pdata(n);A=math.radians(a);s.P.append(rot(d,A,x,y))
        if f and foot:
            g=circ(x,y,f[1]) if f[0]=='c' else affinity.translate(affinity.rotate(box(-f[1]/2,-f[2]/2,f[1]/2,f[2]/2),a,origin=(0,0)),x,y)
            s.feet.append((g,h))
        return s
    def row(s,n,x0,y0,x1,y1,k,a=0,**kw):
        for i in range(k):
            t=i/(k-1) if k>1 else .5; s.put(n,x0+(x1-x0)*t,y0+(y1-y0)*t,a,**kw)
    def rad(s,n,cx,cy,r,a0,a1,k,face=0,**kw):
        """k objets sur un arc ; face=0 : devant vers le centre, 180 : vers l'extérieur"""
        for i in range(k):
            a=a0+(a1-a0)*(i/(k-1) if k>1 else .5); s.put(n,cx+r*math.cos(math.radians(a)),cy+r*math.sin(math.radians(a)),a-90+face,**kw)
    def light(s,x,y,z=2.3,e=60,c='#ffb066',r=.18,kind='POINT',**kw): s.lights.append(dict(x=x,y=y,z=z,e=e,c=c,r=r,kind=kind,**kw))
    def onwall(s,n,x,y,e=0,c='#ffb066',off=.02,dz=2.2):
        """accroche au mur le plus proche (après calcul) """
        s.ent.append(dict(k='_wall',n=n,x=x,y=y,e=e,c=c,off=off,dz=dz)); return s
    def lamp(s,x,y,e=70,c='#ffb066'): return s.onwall('lampe_mur',x,y,e,c)
    def neon(s,x,y,e=60,c='#d8fff0'): return s.onwall('neon',x,y,e,c)
    def hang(s,x,y,e=90,c='#ffb878',angle=125): s.put('suspension',x,y); s.light(x,y,2.42,e,c,.12,'SPOT',angle=angle); return s
    def tube(s,x,y,a=0,e=70,c='#d8fff0'): s.put('neon_plafond',x,y,a); s.light(x,y,2.68,e,c,.5,'AREA',a=a); return s
    def E(s,k,x,y,**kw): s.ent.append(dict(k=k,x=x,y=y,**kw)); return s
    def door(s,id,x,y,a=0,w=1.5,lock=None,kind='porte',t=1.0,**kw):
        A=math.radians(a); s.gaps.append(affinity.translate(affinity.rotate(box(-w/2,-t/2,w/2,t/2),a,origin=(0,0)),x,y)); 
        return s.E('door',x,y,id=id,a=a,w=w,lock=lock,kind=kind,**kw)
    def gap(s,x,y,a=0,w=1.8,t=1.2): s.gaps.append(affinity.translate(affinity.rotate(box(-w/2,-t/2,w/2,t/2),a,origin=(0,0)),x,y)); return s
    def guard(s,pts,type='garde',**kw): return s.E('guard',pts[0][0],pts[0][1],type=type,path=pts,**kw)
    # ---------- compilation
    def compile(s):
        rooms=unary_union([r['p'] for r in s.rooms]); walk=unary_union([rooms]+[g for g in s.gaps])
        inner=unary_union(s.inner) if s.inner else Polygon(); walkw=walk.difference(inner)
        if walkw.geom_type!='Polygon': walkw=MultiPolygon([g for g in walkw.geoms if g.area>.5])
        s.walls=walk.buffer(T,quad_segs=8,join_style=1).difference(walkw)
        feet=unary_union([f for f,_ in s.feet]) if s.feet else Polygon()
        s.free=walkw.difference(feet)
        s.floorpoly=walk; s.walkw=walkw
        S=geo.P()   # structure
        q=geo.P()
        uv=[];s.bounds=b=walk.buffer(T).bounds
        # sols
        done=Polygon();fl=[]
        for r in s.rooms: fl.append((r['p'].difference(done),r['fc'],r['floor'],0.));done=done.union(r['p'])
        for g in s.gaps: fl.append((g.difference(done).buffer(.001),'#3a4a4a',PLATE,0.));done=done.union(g)
        for p,c,l in s.dec: fl.append((p.intersection(walkw),c,l,.006))
        tri=[];tc=[];tl=[]
        for p,c,l,z in fl:
            for g in (p.geoms if hasattr(p,'geoms') else [p]):
                if g.geom_type!='Polygon' or g.area<.004: continue
                for t in shapely.constrained_delaunay_triangles(g.simplify(.003)).geoms:
                    tt=np.array(orient(t).exterior.coords)[:3]
                    tri+=[(*v,z) for v in tt];tc+=[(*hexc(c),0)]*3;tl+=[l]*3
        tri=np.array(tri)
        rects=[['floor',b[2]-b[0],b[3]-b[1],None]]
        wq=[] # murs : (a,e,na,ne,z0,z1,color,layer)
        def roomat(pt):
            best=None;bd=1e9
            for r in s.rooms:
                d=r['p'].distance(pt)
                if d<bd: bd=d;best=r
            return best
        caps=[]
        geoms=list(s.walls.geoms) if hasattr(s.walls,'geoms') else [s.walls]
        strips=[]
        hh=s.wallH
        for g in geoms:
            g=orient(g.simplify(.01))
            for R in [np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors]:
                n=len(R);d=np.roll(R,-1,0)-R;L=np.linalg.norm(d,axis=1);d=d/np.maximum(L[:,None],1e-9);fn=np.stack([d[:,1],-d[:,0]],1)
                pn=np.roll(fn,1,0);dot=(fn*pn).sum(1);sm=fn+pn;sm/=np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1e-9)
                nA=np.where((dot>.8)[:,None],sm,fn);nB=np.where((np.roll(dot,-1)>.8)[:,None],np.roll(sm,-1,0),fn)
                run=[]
                for i in range(n):
                    if L[i]<1e-4: continue
                    a,e=R[i],R[(i+1)%n];mid=(a+e)/2;out=mid+fn[i]*.05
                    inside=walkw.buffer(.02).contains(Point(out))
                    vis=fn[i][1]<.25
                    if inside and vis:
                        r=roomat(Point(out)); run.append((a,e,nA[i],nB[i],L[i],r))
                    else:
                        if run: strips.append(run);run=[]
                        if vis and not inside: strips.append([(a,e,nA[i],nB[i],L[i],None)])
                if run: strips.append(run)
        # découpe des bandes trop longues
        ST=[]
        for r in strips:
            cur=[];l=0
            for q0 in r:
                if l+q0[4]>9 and cur: ST.append((cur,l));cur=[];l=0
                cur.append(q0);l+=q0[4]
            if cur: ST.append((cur,l))
        for i,(r,l) in enumerate(ST): rects.append([i,l,hh if r[0][5] else .3,None])
        # paquetage étagères
        G=.12
        W0=max(rects[0][1]+.5,math.sqrt(sum((a[1]+G)*(a[2]+G) for a in rects))*1.03)
        for _ in range(60):
            x,y,sh=0,0,0;ok=True
            fw,fh=rects[0][1]+G,rects[0][2]+G; rects[0][3]=(0,0)
            free=[(fw,0,W0-fw,fh),(0,fh,W0,W0-fh)]
            idx=0;fx,fy,fW,fH=free[0];cx,cy=0,0
            for k in sorted(range(1,len(rects)),key=lambda k:(-rects[k][2],-rects[k][1])):
                w,h_=rects[k][1]+G,rects[k][2]+G
                while True:
                    if idx>=2: ok=False;break
                    fx,fy,fW,fH=free[idx]
                    if w<=fW and cy+h_<=fH:
                        if cx+w<=fW: rects[k][3]=(fx+cx,fy+cy);cx+=w;sh=max(sh,h_);break
                        else: cx=0;cy+=sh if sh else h_;sh=0;continue
                    idx+=1;cx=cy=sh=0
                if not ok: break
            if ok: break
            W0*=1.04
        s.lmsize=W0; ofs={r[0]:r[3] for r in rects}
        UV=lambda u,v:(u/W0,v/W0)
        pos=[*tri];nor=[(0,0,1.)]*len(tri);col=tc;lay=tl;uv1=[UV(p[0]-b[0]+G/2,p[1]-b[1]+G/2) for p in tri]
        uv0=[(p[0]*.5,p[1]*.5) if l!=CHECK else (p[0]*.36,p[1]*.36) for p,l in zip(tri,tl)]
        def bands(r):
            if r is None: return [(0,.3,'#16282a',CONC)]
            return [(0,.13,'#16282a',METAL),(.13,1.08,r['low'],r['wl']),(1.08,1.15,r['line'],METAL),(1.15,hh,r['high'],r['wl'] if r['wl'] in(WTILE,BRICK) else CONC)]
        for i,(r,l) in enumerate(ST):
            ox,oy=ofs[i];u=0
            for a,e,na,ne,L,rm in r:
                for z0,z1,c,la in bands(rm):
                    c=hexc(c)
                    Q=[((*a,z0),(*na,0),u,z0),((*e,z0),(*ne,0),u+L,z0),((*e,z1),(*ne,0),u+L,z1),((*a,z1),(*na,0),u,z1)]
                    for k in(0,1,2,0,2,3):
                        p_,n_,uu,vv=Q[k];pos.append(p_);nor.append(n_);col.append((*c,0));lay.append(la);uv1.append(UV(ox+uu+G/2,oy+vv+G/2));sc=.5 if la!=WTILE else .8;uv0.append(((a[0]+a[1]+(uu-u))*sc,vv*sc))
                u+=L
        s.struct=[np.array(a,float) for a in(pos,nor,col,lay,uv0,uv1)]
        # dessus de murs (sombres, sans lightmap) : seulement là où un mur visible est dessous
        vis=unary_union([LineString([a,e]).buffer(T+.02,cap_style=2) for r in strips for a,e,_,_,_,rm in r if rm]) if strips else Polygon()
        cap=s.walls.intersection(vis).buffer(-.004)
        if inner.area: cap=cap.union(inner.intersection(walk))
        cp=geo.P()
        for g in(cap.geoms if hasattr(cap,'geoms') else [cap]):
            if g.geom_type=='Polygon' and g.area>.01:
                tp=[(*v,hh) for t in shapely.constrained_delaunay_triangles(g).geoms for v in np.array(orient(t).exterior.coords)[:3]]
                cp.pos.append(np.array(tp));cp.nor.append(np.tile([0,0,1.],(len(tp),1)));cp.col.append(np.tile([*hexc('#0a1c1f'),0],(len(tp),1)));cp.lay.append(np.full(len(tp),METAL))
        if cp.pos: s.P.append(cp.data())
        # accroches murales
        lines=[LineString(r.coords) for g in (walkw.geoms if hasattr(walkw,'geoms') else [walkw]) for r in [g.exterior,*g.interiors]]
        ent=[]
        for e in s.ent:
            if e['k']!='_wall': ent.append(e);continue
            pt=Point(e['x'],e['y']);ln=min(lines,key=lambda l:l.distance(pt));d=ln.project(pt);p0=ln.interpolate(d);p1=ln.interpolate(d+.05);p2=ln.interpolate(max(0,d-.05))
            t=np.array([p1.x-p2.x,p1.y-p2.y]);t/=np.linalg.norm(t)+1e-9;n=np.array([-t[1],t[0]])
            if not walkw.contains(Point(p0.x+n[0]*.1,p0.y+n[1]*.1)): n=-n
            a=math.atan2(n[1],n[0])+math.pi/2
            s.P.append(rot(pdata(e['n'])[0],a,p0.x+n[0]*e['off'],p0.y+n[1]*e['off']))
            if e['e']: s.light(p0.x+n[0]*.38,p0.y+n[1]*.38,e['dz'],e['e'],e['c'],.14)
        s.ent=ent
        # cadres de portes
        for e in s.ent:
            if e['k']=='door' and e['kind'] in('porte','grille','laser'):
                f=geo.P();w=e['w']
                for sx in(-1,1): f.box(.16,.62,2.4,sx*(w/2+.04),0,0,'#1d3b3d',METAL,b=.03); f.box(.06,.66,2.2,sx*(w/2-.03),0,0,'#c8672e' if e.get('lock') else '#4d8480',METAL,b=.01)
                f.box(w+.3,.5,.2,0,0,2.38,'#1d3b3d',METAL,b=.03)
                s.P.append(rot(f.data(),math.radians(e['a']),e['x'],e['y']))
        return s
    def props_arrays(s):
        return [np.concatenate([p[i] for p in s.P]) for i in range(4)] if s.P else None
    def plan(s,fn):
        from PIL import Image,ImageDraw
        k=22;b=s.bounds;w,h=int((b[2]-b[0])*k)+40,int((b[3]-b[1])*k)+40;im=Image.new('RGB',(w,h),'#0a1518');d=ImageDraw.Draw(im)
        X=lambda x,y:((x-b[0])*k+20,h-20-(y-b[1])*k)
        def pg(g,c):
            for q in(g.geoms if hasattr(g,'geoms') else [g]):
                if q.geom_type=='Polygon': d.polygon([X(*p) for p in q.exterior.coords],fill=c); [d.polygon([X(*p) for p in i.coords],fill='#0a1518') for i in q.interiors]
        pg(s.floorpoly,'#3a5552')
        for i in s.inner: pg(i,'#0a1518')
        for f,hh in s.feet: pg(f,'#a87547' if hh<1.3 else '#6d4a2a')
        for l in s.lights: d.ellipse([X(l['x'],l['y'])[0]-4,X(l['x'],l['y'])[1]-4,X(l['x'],l['y'])[0]+4,X(l['x'],l['y'])[1]+4],fill=l['c'])
        C=dict(guard='#e23d3d',door='#f08a3c',shard='#58f5c6',camera='#ff4fa0',spawn='#ffffff',exit='#ffffff')
        for e in s.ent:
            x,y=X(e['x'],e['y'])
            if e['k']=='guard' and len(e['path'])>1: d.line([X(p[0],p[1]) for p in e['path']],fill='#e23d3d',width=2)
            d.ellipse([x-5,y-5,x+5,y+5],outline=C.get(e['k'],'#ffe08a'),width=2); d.text((x+6,y-6),e['k']+(':'+str(e.get('id') or e.get('type') or '') if e['k'] in('door','guard','item','switch','trig') else ''),fill=C.get(e['k'],'#ffe08a'))
            if not s.free.buffer(.02).contains(Point(e['x'],e['y'])) and e['k'] not in('door','camera','light','cam','switch','trig','fx'): d.rectangle([x-9,y-9,x+9,y+9],outline='#ff0000',width=2); print(s.name,'HORS SOL',e['k'],e['x'],e['y'])
            if e['k']=='guard':
                for p in e['path']:
                    if not s.free.buffer(-.25).contains(Point(p[0],p[1])): print(s.name,'patrouille bloquée',p)
        im.save(fn)
