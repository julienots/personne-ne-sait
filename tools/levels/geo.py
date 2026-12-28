"""Petit modeleur procédural : pièces chanfreinées, couleurs par sommet, normales pondérées."""
import bpy, bmesh, math, numpy as np
from mathutils import Matrix, Vector, Euler

def hexc(h):
    h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**2.2

CONC,TILE,CHECK,WTILE,PEEL,METAL,PLATE,BRICK,CLOTH,WOOD=range(10)

class P:
    """Accumulateur de pièces : listes de triangles à sommets dédoublés (pos, normale, couleur+émission, couche)."""
    def __init__(s): s.pos=[];s.nor=[];s.col=[];s.lay=[]
    def _add(s,bm,c,layer,M=None,emit=0,wear=1.18,faces_wear=None,smooth=45,grad=True):
        if M is not None: bm.transform(M)
        bm.normal_update(); bm.faces.ensure_lookup_table()
        col=hexc(c) if isinstance(c,str) else np.array(c)
        wf=set(faces_wear or [])
        cosl=math.cos(math.radians(smooth))
        zs=[v.co.z for v in bm.verts]; z0,z1=min(zs),max(zs)
        area={f:f.calc_area() for f in bm.faces}
        P_=[];N_=[];C_=[]
        for f in bm.faces:
            vs=f.verts[:]
            cn=[]
            for v in vs:
                n=Vector((0,0,0))
                for g in v.link_faces:
                    if g.normal.dot(f.normal)>cosl: n+=g.normal*area[g]
                cn.append(n.normalized() if n.length>0 else f.normal)
            k=wear if f in wf else 1
            for i in range(1,len(vs)-1):
                for j in (0,i,i+1):
                    P_.append(vs[j].co[:]);N_.append(cn[j][:])
                    g=1 if (not grad or emit) else .82+.18*min(1,(vs[j].co.z-z0)/max(.25,(z1-z0)*.5))
                    C_.append((*np.minimum(col*k*g,1),emit))
        n=len(P_)
        s.pos.append(np.array(P_));s.nor.append(np.array(N_));s.col.append(np.array(C_));s.lay.append(np.full(n,layer))
        bm.free(); return s
    @staticmethod
    def _M(x,y,z,rot,sc=(1,1,1)):
        return Matrix.Translation((x,y,z))@Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()@Matrix.Diagonal((*sc,1))
    def box(s,sx,sy,sz,x=0,y=0,z=0,c='#888888',layer=METAL,b=.03,rot=(0,0,0),seg=2,emit=0,taper=1):
        bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:
            t=taper if v.co.z>0 else 1
            v.co=Vector((v.co.x*sx*t,v.co.y*sy*t,(v.co.z+.5)*sz))
        w=[]
        b=min(b,.45*min(sx*min(1,taper),sy*min(1,taper),sz))
        if b>0: w=bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES')['faces']
        return s._add(bm,c,layer,P._M(x,y,z,rot),emit,faces_wear=w)
    def cyl(s,r,h,x=0,y=0,z=0,c='#888888',layer=METAL,b=.02,n=18,r2=None,axis='z',rot=(0,0,0),emit=0,seg=2,caps=True):
        bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=caps,segments=n,radius1=r,radius2=r if r2 is None else r2,depth=h)
        w=[]
        if b>0 and caps:
            ed=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-5]
            w=bmesh.ops.bevel(bm,geom=ed,offset=min(b,h*.45,r*.45),segments=seg,profile=.5,affect='EDGES')['faces']
        A={'z':Matrix.Translation((0,0,h/2)),'x':Euler((0,math.pi/2,0)).to_matrix().to_4x4(),'y':Euler((math.pi/2,0,0)).to_matrix().to_4x4()}[axis]
        return s._add(bm,c,layer,P._M(x,y,z,rot)@A,emit,faces_wear=w,smooth=50)
    def sph(s,r,x=0,y=0,z=0,c='#888888',layer=METAL,sc=(1,1,1),n=16,emit=0,half=False,rot=(0,0,0)):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=max(6,n//2),radius=r)
        if half: bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,0),plane_no=(0,0,-1),clear_outer=True)
        return s._add(bm,c,layer,P._M(x,y,z,rot,sc),emit,smooth=80)
    def tor(s,R,r,x=0,y=0,z=0,c='#888888',layer=METAL,rot=(0,0,0),n=24,m=8,emit=0,a0=0,a1=360):
        pts=[]
        full=a1-a0>=360; k=n if full else n+1
        for i in range(k):
            a=math.radians(a0+(a1-a0)*i/n); pts.append((R*math.cos(a),R*math.sin(a),0))
        return s.tube(pts,r,c,layer,m,closed=full,emit=emit,M=P._M(x,y,z,rot))
    def tube(s,pts,r,c='#888888',layer=METAL,m=8,closed=False,emit=0,M=None,bend=0):
        pts=[Vector(p) for p in pts]
        if bend and len(pts)>2:
            q=[pts[0]]
            for a,b,d in zip(pts,pts[1:],pts[2:]):
                u=(a-b);v=(d-b);k=min(bend,u.length*.49,v.length*.49);p0=b+u.normalized()*k;p1=b+v.normalized()*k
                for i in range(6):
                    t=i/5;q.append(p0*(1-t)**2+b*2*t*(1-t)+p1*t*t)
            q.append(pts[-1]);pts=q
        bm=bmesh.new();rings=[];N=len(pts);up=None
        for i,p in enumerate(pts):
            a=pts[i-1] if (i>0 or closed) else p; b=pts[(i+1)%N] if (i<N-1 or closed) else p
            t=(b-a).normalized()
            if up is None: up=Vector((0,0,1)) if abs(t.z)<.9 else Vector((1,0,0))
            sd=t.cross(up).normalized(); up=sd.cross(t).normalized()
            rr=r[i] if hasattr(r,'__len__') else r
            rings.append([bm.verts.new(p+(sd*math.cos(2*math.pi*j/m)+up*math.sin(2*math.pi*j/m))*rr) for j in range(m)])
        for i in range(N if closed else N-1):
            A,B=rings[i],rings[(i+1)%N]
            for j in range(m): bm.faces.new((A[j],A[(j+1)%m],B[(j+1)%m],B[j]))
        if not closed: bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        return s._add(bm,c,layer,M,emit,smooth=60)
    def lathe(s,prof,x=0,y=0,z=0,c='#888888',layer=METAL,n=24,emit=0,rot=(0,0,0),smooth=40):
        bm=bmesh.new();rings=[]
        for r,h in prof:
            rings.append([bm.verts.new((0,0,h))] if r<=1e-4 else [bm.verts.new((r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n),h)) for j in range(n)])
        for A,B in zip(rings,rings[1:]):
            for j in range(n):
                k=(j+1)%n
                if len(A)==1 and len(B)==1: continue
                if len(A)==1: bm.faces.new((A[0],B[k],B[j]))
                elif len(B)==1: bm.faces.new((A[j],A[k],B[0]))
                else: bm.faces.new((A[j],A[k],B[k],B[j]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        # forme ouverte : le recalcul peut choisir l'intérieur ; la paroi la plus grande doit regarder dehors
        if sum(f.calc_area()*(f.normal.x*f.calc_center_median().x+f.normal.y*f.calc_center_median().y) for f in bm.faces)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
        return s._add(bm,c,layer,P._M(x,y,z,rot),emit,smooth=smooth)
    def slab(s,poly,z0,z1,c,layer,b=.03,emit=0,ctop=None,laytop=None):
        """Extrusion d'un polygone shapely, arête haute chanfreinée."""
        import shapely, shapely.geometry as sg
        from shapely.geometry.polygon import orient
        polys=[poly] if poly.geom_type=='Polygon' else list(poly.geoms)
        for p in polys:
            p=orient(p.simplify(.004)); 
            if p.area<1e-3: continue
            ring=lambda q:[np.array(q.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in q.interiors]
            pos=[];nor=[];col=[]
            c0=hexc(c);ct=hexc(ctop or c)
            for R in ring(p):
                n=len(R);d=np.roll(R,-1,0)-R;L=np.linalg.norm(d,axis=1,keepdims=True);d/=np.maximum(L,1e-9)
                fn=np.stack([d[:,1],-d[:,0]],1)
                pn=np.roll(fn,1,0); dot=(fn*pn).sum(1)
                sm=fn+pn; sm/=np.maximum(np.linalg.norm(sm,axis=1,keepdims=True),1e-9)
                nA=np.where((dot>.75)[:,None],sm,fn); nB=np.where((np.roll(dot,-1)>.75)[:,None],np.roll(sm,-1,0),fn)
                off=sm/np.maximum((sm*fn).sum(1,keepdims=True),.5)
                Rin=R-off*b
                for i in range(n):
                    j=(i+1)%n;a,e=R[i],R[j];a2,e2=Rin[i],Rin[j]
                    q=[(*a,z0),(*e,z0),(*e,z1-b),(*a,z1-b)];qn=[(*nA[i],0),(*nB[i],0),(*nB[i],0),(*nA[i],0)]
                    lo=.8 if z1-z0>.4 else .95
                    qc=[c0*lo,c0*lo,c0,c0]
                    for t in ((0,1,2),(0,2,3)):
                        for k in t: pos.append(q[k]);nor.append(qn[k]);col.append((*qc[k],emit))
                    if b>0:
                        q=[(*a,z1-b),(*e,z1-b),(*e2,z1),(*a2,z1)]
                        h=.7071;qn=[(nA[i][0]*h,nA[i][1]*h,h),(nB[i][0]*h,nB[i][1]*h,h),(nB[i][0]*h,nB[i][1]*h,h),(nA[i][0]*h,nA[i][1]*h,h)]
                        for t in ((0,1,2),(0,2,3)):
                            for k in t: pos.append(q[k]);nor.append(qn[k]);col.append((*np.minimum(c0*1.25,1),emit))
            s.pos.append(np.array(pos));s.nor.append(np.array(nor));s.col.append(np.array(col));s.lay.append(np.full(len(pos),layer))
            top=p.buffer(-b,join_style=2) if b>0 else p
            tp=[]
            for q in ([top] if top.geom_type=='Polygon' else top.geoms):
                if q.is_empty or q.area<1e-4: continue
                for t in shapely.constrained_delaunay_triangles(q).geoms:
                    tt=np.array(orient(t).exterior.coords)[:3]; tp+= [(*v,z1) for v in tt]
            if tp:
                s.pos.append(np.array(tp));s.nor.append(np.tile([0,0,1.],(len(tp),1)));s.col.append(np.tile([*ct,emit],(len(tp),1)));s.lay.append(np.full(len(tp),layer if laytop is None else laytop))
        return s
    def data(s): return [np.concatenate(a) for a in (s.pos,s.nor,s.col,s.lay)]
