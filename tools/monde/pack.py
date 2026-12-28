"""pack.py : outil commun. Accumule des morceaux (repère BLENDER : X est, Y nord, Z haut), cuit la lumière (Cycles) et exporte un lot au format du CAHIER_MONDE_OUVERT.md.
  k=Pack('prison'); k.ext.box(...); k.put('int',P,x,y,z,a); k.prop('petit','banc',x,y,z,a); k.solid(...); k.lampe(...); k.ent(...); k.cuire(); k.export()
Toutes les méthodes prennent des coordonnées Blender ; la conversion vers three (x, z=-Y) se fait à l'export. Yaw : même angle dans les deux repères."""
import sys,os,time,json,math; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/../levels']
import bpy,numpy as np,bl,geo,props
from geo import *
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
OUT=H+'/../../monde/assets/pack/'; os.makedirs(OUT,exist_ok=True); LMK=4.0
HERBE,ROCHE,TERRE,ECORCE,TUILE,PLANCHE,NEIGE,ROUTE=10,11,12,13,14,15,16,17
_pc={}
def pdata(n):
    if n not in _pc: _pc[n]=props.make(n)   # (données, empreinte, hauteur)
    return _pc[n]
def placer(d,x,y,z=0,a=0,sc=1):
    A=math.radians(a);c,s=math.cos(A),math.sin(A);R=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    return d[0]*sc@R.T+[x,y,z],d[1]@R.T,d[2],d[3]
class Pack:
    LOTS=('ext','int','gros','petit')
    def __init__(k,nom): k.nom=nom;k.g={l:P() for l in k.LOTS};k.ext,k.int,k.gros,k.petit=[k.g[l] for l in k.LOTS];k.col=dict(box=[],cyl=[],ramp=[]);k.zones=[];k.lamp=[];k.ents=[];k.occ=[];k.B={}
    def put(k,lot,p,x=0,y=0,z=0,a=0,sc=1):
        d=placer(p.data() if isinstance(p,P) else p,x,y,z,a,sc);g=k.g[lot]
        g.pos.append(d[0]);g.nor.append(d[1]);g.col.append(d[2]);g.lay.append(d[3])
    def prop(k,lot,n,x,y,z=0,a=0,sc=1,solide=True,fl=None):
        """pose un décor de props.py + sa collision (la caméra ignore les petits)"""
        d,f,h=pdata(n);k.put(lot,d,x,y,z,a,sc)
        if f and solide:
            F=fl if fl is not None else (2 if h<1.3 else 0)
            if f[0]=='c': k.cyl(x,y,f[1]*sc,z,z+h*sc,F)
            else: k.box(x,y,f[1]/2*sc,f[2]/2*sc,z,z+h*sc,a,F)
    # collisions (demi-tailles)
    def box(k,x,y,hx,hy,z0,z1,a=0,fl=0): k.col['box'].append([x,-y,hx,hy,z0,z1,a%360,fl])
    def cyl(k,x,y,r,z0,z1,fl=0): k.col['cyl'].append([x,-y,r,z0,z1,fl])
    def rampe(k,x0,y0,x1,y1,l,z0,z1,fl=0):
        """rampe de largeur l montant de (x0,y0,z0) à (x1,y1,z1)"""
        dx,dz=x1-x0,-(y1-y0);k.col['ramp'].append([(x0+x1)/2,-(y0+y1)/2,l/2,math.hypot(dx,dz)/2,z0,z1,math.degrees(math.atan2(dx,dz))%360,fl])
    # raccourcis géométrie + collision
    def solid(k,lot,sx,sy,sz,x,y,z,c,layer=CONC,a=0,b=.05,fl=0,**kw): k.g[lot].box(sx,sy,sz,x,y,z,c,layer,b=b,rot=(0,0,a),**kw);k.box(x,y,sx/2,sy/2,z,z+sz,a,fl)
    def mur(k,lot,x0,y0,x1,y1,z0,z1,t,c,layer=CONC,fl=0,b=.04):
        L=math.hypot(x1-x0,y1-y0);k.solid(lot,L,t,z1-z0,(x0+x1)/2,(y0+y1)/2,z0,c,layer,math.degrees(math.atan2(y1-y0,x1-x0)),b,fl)
    def arc_col(k,cx,cy,r0,r1,a0,a1,z0,z1,fl=0,pas=6):
        """collision d'un mur courbe : segments de `pas` degrés"""
        n=max(1,math.ceil(abs(a1-a0)/pas));da=(a1-a0)/n;rm=(r0+r1)/2
        for i in range(n):
            a=math.radians(a0+da*(i+.5));k.box(cx+rm*math.cos(a),cy+rm*math.sin(a),(r1-r0)/2,r1*math.tan(math.radians(abs(da))/2)+.01,z0,z1,math.degrees(a),fl)
    def lampe(k,x,y,z,force=60,c='#ffb066',nuit=0,r=.18,spot=None):
        """lampe précalculée ; nuit=1 : allumée la nuit seulement (dehors). spot=(angle) éclaire vers le bas"""
        k.lamp.append(dict(x=x,y=y,z=z,e=force,c=c,n=nuit,r=r,s=spot))
    def zone(k,id,nom,x0,y0,x1,y1,z0=-5,z1=60,int_=0,amb=None): k.zones.append(dict(id=id,nom=nom,x0=min(x0,x1),z0=min(-y0,-y1),x1=max(x0,x1),z1=max(-y0,-y1),y0=z0,y1=z1,int=int_,amb=amb))
    def ent(k,kind,x,y,z=0,yaw=0,**kw): k.ents.append(dict(k=kind,x=round(x,2),y=round(z,2),z=round(-y,2),yaw=yaw,**kw))
    def masque(k,pos,nor=None): k.occ.append(np.asarray(pos))  # triangles qui font de l'ombre sans être exportés (terrain...)
    # ---- dépliage + cuisson
    def deplier(k,res):
        import xatlas
        k.UV={};L=[l for l in('ext','int') if k.g[l].pos];at=xatlas.Atlas();T=[]
        for l in L:
            p=np.concatenate(k.g[l].pos).astype('f4');q=np.round(p*500).astype('i8');_,f,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();tri=inv.reshape(-1,3).astype('u4');vp=p[f]
            ok=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2]);T.append((l,len(tri),ok));at.add_mesh(vp,tri[ok])
        co=xatlas.ChartOptions();co.max_iterations=1;co.max_cost=2.5;co.normal_deviation_weight=1.5;po=xatlas.PackOptions();po.resolution=res;po.padding=2;po.bilinear=True;po.bruteForce=False
        t=time.time();at.generate(co,po)
        if at.atlas_count>1:
            d=at.texels_per_unit
            for _ in range(12):
                d*=.93;po=xatlas.PackOptions();po.resolution=res;po.padding=2;po.bilinear=True;po.texels_per_unit=d;at=xatlas.Atlas()
                for (l,n,ok) in T:
                    p=np.concatenate(k.g[l].pos).astype('f4');q=np.round(p*500).astype('i8');_,f,inv=np.unique(q,axis=0,return_index=True,return_inverse=True);at.add_mesh(p[f],inv.ravel().reshape(-1,3).astype('u4')[ok])
                at.generate(co,po)
                if at.atlas_count==1: break
        for i,(l,n,ok) in enumerate(T):
            _,ind,uv=at[i];u=np.zeros((n,3,2),'f4');u[ok]=uv[ind];k.UV[l]=u.reshape(-1,2)
        print('  atlas %dx%d, %.1f texels/m, %.0fs'%(at.width,at.height,at.texels_per_unit,time.time()-t))
    def cuire(k,res=1024,spp=24,vspp=32):
        """res : lightmap ; spp/vspp : qualité (24/32 brouillon, 64/64 final)"""
        k.res=res;k.deplier(res);sc=bl.reset();sc.render.threads=int(os.environ.get('TH','2'));ob={}
        for l in k.LOTS:
            if not k.g[l].pos: continue
            d=k.g[l].data();lm=l in('ext','int');ob[l]=bl.mesh(l,d[0],d[1],np.asarray(d[2]),{'UV1':k.UV[l]} if lm else None,bl.mat(1.2,'m'+l))
        for q in k.occ: bl.mesh('occ',q,np.tile([0,0,1.],(len(q),1)),np.tile([.25,.25,.2,0],(len(q),1)),None,bl.mat(0,'mo'))
        w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
        Ls=[]
        for l in k.lamp:
            c=tuple(hexc(l['c']));Ls.append(bl.light('SPOT',(l['x'],l['y'],l['z']),l['e']*3.2,c,l['r'],angle=l['s'],blend=.55) if l['s'] else bl.light('POINT',(l['x'],l['y'],l['z']),l['e']*1.5,c,l['r']))
        cy=sc.cycles;cy.max_bounces=4;cy.diffuse_bounces=3;cy.use_adaptive_sampling=False;cy.sample_clamp_indirect=3;cy.caustics_reflective=False;cy.caustics_refractive=False
        img=bpy.data.images.new('lm',res,res,float_buffer=True,alpha=True)
        for l in('ext','int'):
            if l in ob: nt=ob[l].active_material.node_tree;n=nt.nodes.new('ShaderNodeTexImage');n.image=img;nt.nodes.active=n
        def do(L,fl,n,tg,clear=True):
            bpy.ops.object.select_all(action='DESELECT')
            for l in L: ob[l].select_set(True);bpy.context.view_layer.objects.active=ob[l]
            cy.samples=n;bpy.ops.object.bake(type='DIFFUSE',pass_filter=fl,target=tg,margin=0,use_clear=clear)
        def grab(): a=np.empty(res*res*4,'f4');img.pixels.foreach_get(a);return a.reshape(res,res,4)[::-1].copy()
        S=[l for l in('ext','int') if l in ob];V=[l for l in('gros','petit') if l in ob];k.VC={}
        for l in V:
            for n in('Lamp','Ciel'): ob[l].data.color_attributes.new(n,'FLOAT_COLOR','CORNER')
        for ps in('Lamp','Ciel'):
            t=time.time();sky=ps=='Ciel';bg.inputs[0].default_value=(1,1,1,1);bg.inputs[1].default_value=1 if sky else 0
            for o in Ls: o.hide_render=sky
            for o in ob.values(): o.active_material.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0 if sky else 1.2
            if S:
                do(S,{'DIRECT'},spp,'IMAGE_TEXTURES');D=grab();do(S,{'INDIRECT'},max(8,int(spp*(1 if not sky else .5))),'IMAGE_TEXTURES');I=grab();m=D[...,3]>.5
                def mg(a,sig): w_=gaussian_filter(m.astype('f4'),sig);return np.stack([gaussian_filter(np.where(m,a[...,j],0),sig)/np.maximum(w_,1e-4) for j in range(3)],-1)
                L=np.minimum(mg(D,.6 if not sky else .9),12)+mg(I,2.0);ix=distance_transform_edt(~m,return_distances=False,return_indices=True);k.B[ps]=L[ix[0],ix[1]]
            for l in V:
                me=ob[l].data;a=me.color_attributes[ps];me.color_attributes.active_color=a;me.attributes.active_color=a;me.color_attributes.render_color_index=me.color_attributes.find(ps)
                do([l],{'DIRECT','INDIRECT'},vspp,'VERTEX_COLORS');v=np.empty(len(me.loops)*4,'f4');me.color_attributes[ps].data.foreach_get('color',v);k.VC[l,ps]=v.reshape(-1,4)[:,:3].copy()
            print('  cuisson',ps,'%.0fs'%(time.time()-t))
    def export(k):
        blob=bytearray();J=dict(lots={})
        def put(a):
            while len(blob)%4: blob.append(0)
            o=len(blob);blob.extend(a.tobytes());return o
        for l in k.LOTS:
            if not k.g[l].pos: continue
            pos,nor,col,lay=k.g[l].data();lm=l in('ext','int');n=len(pos)
            A=np.zeros(n,dtype=[('p','<f4',3),('n','i1',3),('l','u1'),('c','u1',4),('u','<i2',2),('e','<u2',2) if lm else ('e','u1',4)])
            A['p']=np.round(np.stack([pos[:,0],pos[:,2],-pos[:,1]],1),3);A['n']=np.round(np.stack([nor[:,0],nor[:,2],-nor[:,1]],1)*127);A['l']=lay
            A['c'][:,:3]=np.round(np.sqrt(np.clip(col[:,:3],0,1))*255);A['c'][:,3]=np.round(np.clip(col[:,3],0,1)*255)
            # uv de matière par triangle (projection sur l'axe dominant), recalée pour tenir sur 16 bits
            fn=np.cross(pos[1::3]-pos[::3],pos[2::3]-pos[::3]);ax=np.repeat(np.abs(fn).argmax(1),3);u=np.where(ax[:,None]==2,pos[:,:2],np.where(ax[:,None]==0,pos[:,1:],pos[:,[0,2]]))*.5
            off=np.floor(np.repeat(u[::3],3,0)/32)*32;A['u']=np.round((u-off)*256).clip(-32767,32767)
            if lm: uv=k.UV[l].copy();uv[:,1]=1-uv[:,1];A['e']=np.round(np.clip(uv,0,1)*65535)
            raw=A.view('u1').reshape(n,-1);h=np.ascontiguousarray(raw).view([('',raw.dtype)]*raw.shape[1]).ravel();_,first,inv=np.unique(h,return_index=True,return_inverse=True);inv=inv.ravel();A=A[first]
            if not lm:
                cnt=np.bincount(inv)
                for j in range(3): A['e'][:,j]=np.round(np.sqrt(np.clip(np.bincount(inv,k.VC[l,'Lamp'][:,j])/cnt/LMK,0,1))*255)
                A['e'][:,3]=np.round(np.clip(np.bincount(inv,k.VC[l,'Ciel'].mean(1))/cnt,0,1)*255)
            tri=inv.reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])];p=A['p'];c=p[tri].mean(1);cell=np.floor(c[:,0]/32).astype(int)*100000+np.floor(c[:,2]/32).astype(int)*100+(np.floor(c[:,1]/16).astype(int)+20);od=np.argsort(cell,kind='stable');tri=tri[od];cell=cell[od]
            cut=np.flatnonzero(np.diff(cell))+1;ch=[]
            for a,b in zip(np.r_[0,cut],np.r_[cut,len(tri)]):
                q=p[tri[a:b]].reshape(-1,3);lo,hi=q.min(0),q.max(0);ch.append([int(a)*3,int(b-a)*3,*[round(float(v),2) for v in (lo+hi)/2],round(float(np.linalg.norm(hi-lo)/2),2)])
            J['lots'][l]=dict(n=len(A),v=put(A),i=put(tri.astype('<u4').ravel()),ni=int(tri.size),stride=28,chunks=ch)
        R=lambda a:[round(float(v),3) if i<len(a)-1 else int(v) for i,v in enumerate(a)]
        J['col']={c:[R(a) for a in v] for c,v in k.col.items()};J['zones']=k.zones;J['lamp']=[[round(l['x'],2),round(l['z'],2),round(-l['y'],2),l['e'],l['c'],l['n']] for l in k.lamp];J['ent']=k.ents
        json.dump(J,open(OUT+k.nom+'.json','w'),separators=(',',':'),ensure_ascii=False,default=float);open(OUT+k.nom+'.bin','wb').write(blob)
        if 'Lamp' in k.B:
            L=np.sqrt(np.clip(k.B['Lamp']/LMK,0,1));a=np.clip(k.B['Ciel'].mean(-1,keepdims=True),0,1);Image.fromarray((np.concatenate([L,a],-1)*255+.5).astype('u1'),'RGBA').save(OUT+k.nom+'_lm.webp',quality=92,method=5,exact=True)
        print('  export',k.nom,{l:(J['lots'][l]['n'],J['lots'][l]['ni']//3,len(J['lots'][l]['chunks'])) for l in J['lots']},len(blob)//1024,'Ko')
