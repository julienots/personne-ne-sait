import sys,os,time,json,base64; sys.path.insert(0,'.')
import bpy,numpy as np,bl,geo
from lib import *
import levels
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,distance_transform_edt
OUT='../../game/assets/levels/'; os.makedirs(OUT,exist_ok=True)
LMK=4.0
def bake(s,res=1536,sd=24,si=40,pv=64):
    sc=bl.reset(); sc.render.threads=int(os.environ.get('TH','4'))
    st=s.struct;pr=s.props_arrays()
    m=bl.mat(1.2,'ms');m2=bl.mat(1.2,'mp')
    o=bl.mesh('struct',st[0],st[1],np.asarray(st[2]),{'UV1':st[5]},m)
    q=bl.mesh('props',pr[0],pr[1],pr[2],None,m2)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background'];bg.inputs[0].default_value=(*s.amb,1);bg.inputs[1].default_value=1
    for l in s.lights:
        c=tuple(hexc(l['c'])); 
        if l['kind']=='SPOT': bl.light('SPOT',(l['x'],l['y'],l['z']),l['e']*3.2,c,l['r'],angle=l.get('angle',120),blend=.55)
        elif l['kind']=='AREA': bl.light('AREA',(l['x'],l['y'],l['z']),l['e']*(1.6 if l['z']<4 else 1),c,l['r'] if l['z']>=4 else 1.3,rot=(0,0,math.radians(l.get('a',0))),sy=None if l['z']>=4 else .25)
        elif l['kind']=='SUN': bl.light('SUN',(0,0,30),l['e'],c,l['r'],rot=(math.radians(l['rx']),math.radians(l['ry']),0))
        else: bl.light('POINT',(l['x'],l['y'],l['z']),l['e']*1.5,c,l['r'])
    sc.cycles.max_bounces=4;sc.cycles.diffuse_bounces=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.sample_clamp_indirect=3;sc.cycles.caustics_reflective=False;sc.cycles.caustics_refractive=False
    img=bpy.data.images.new('lm',res,res,float_buffer=True,alpha=True)
    n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=img;m.node_tree.nodes.active=n
    def do(ob,fl,spp,target='IMAGE_TEXTURES'):
        bpy.ops.object.select_all(action='DESELECT');ob.select_set(True);bpy.context.view_layer.objects.active=ob
        sc.cycles.samples=spp
        bpy.ops.object.bake(type='DIFFUSE',pass_filter=fl,target=target,margin=0,use_clear=True)
    def grab():
        a=np.empty(res*res*4,'f4');img.pixels.foreach_get(a);return a.reshape(res,res,4)[::-1].copy()
    t=time.time()
    do(o,{'DIRECT'},sd);D=grab();do(o,{'INDIRECT'},si);I=grab()
    mask=D[...,3]>.5
    def mg(a,sig):
        w=gaussian_filter(mask.astype('f4'),sig);return np.stack([gaussian_filter(np.where(mask,a[...,k],0),sig)/np.maximum(w,1e-4) for k in range(3)],-1)
    L=np.minimum(mg(D,.7),12)+mg(I,3.0)
    idx=distance_transform_edt(~mask,return_distances=False,return_indices=True);L=L[idx[0],idx[1]]
    t1=time.time()
    me=q.data;a=me.color_attributes.new('Bk','FLOAT_COLOR','CORNER');me.color_attributes.active_color=a;me.attributes.active_color=a
    try: me.color_attributes.render_color_index=me.color_attributes.find('Bk')
    except Exception as e: pass
    do(q,{'DIRECT','INDIRECT'},pv,'VERTEX_COLORS')
    v=np.empty(len(me.loops)*4,'f4');me.color_attributes['Bk'].data.foreach_get('color',v);V=v.reshape(-1,4)[:,:3].copy()
    print('  bake lm %.0fs props %.0fs'%(t1-t,time.time()-t1),'moy',L.mean(),V.mean())
    return L,V
def export(s,L,V):
    n=s.name;res=L.shape[0]
    enc=np.sqrt(np.clip(L/LMK,0,1));Image.fromarray((enc*255+.5).astype('uint8')).save(OUT+n+'_lm.webp',quality=90,method=5)
    b=s.bounds;ctr=((b[0]+b[2])/2,(b[1]+b[3])/2);SC=32767/max(b[2]-b[0]+4,b[3]-b[1]+4)*2/2
    blob=bytearray();
    def put(a):
        while len(blob)%4: blob.append(0)
        o=len(blob);blob.extend(a.tobytes());return o
    def pack(pos,nor,col,lay,uv0,ext,kind):
        # repère three : x, z->y, -y->z
        P3=np.stack([pos[:,0]-ctr[0],pos[:,2],-(pos[:,1]-ctr[1])],1);N3=np.stack([nor[:,0],nor[:,2],-nor[:,1]],1)
        A=np.zeros(len(pos),dtype=[('p','<i2',4),('n','i1',4),('c','u1',4),('u','<i2',2),('e','<u2',2) if kind=='s' else ('e','u1',4)])
        A['p'][:,:3]=np.round(P3*SC);A['p'][:,3]=lay;A['n'][:,:3]=np.round(N3*127);A['c'][:,:3]=np.round(np.sqrt(np.clip(col[:,:3],0,1))*255);A['c'][:,3]=np.round(np.clip(col[:,3],0,1)*255)
        A['u']=np.clip(np.round(uv0*256),-32767,32767)
        if kind=='s': A['e']=np.round(np.clip(ext,0,1)*65535);key=A
        else: key=A
        raw=key.view('u1').reshape(len(A),-1);h=np.ascontiguousarray(raw).view([('',raw.dtype)]*raw.shape[1]).ravel()
        _,first,inv=np.unique(h,return_index=True,return_inverse=True);inv=inv.ravel()
        A=A[first]
        if kind=='p':
            cnt=np.bincount(inv);c=np.stack([np.bincount(inv,ext[:,k])/cnt for k in range(3)],1);A['e'][:,:3]=np.round(np.sqrt(np.clip(c/LMK,0,1))*255)
        tri=inv.reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
        p=A['p'][:,:3].astype(float)/SC;c=p[tri].mean(1);cell=np.floor(c[:,0]/11).astype(int)*1000+np.floor(c[:,2]/11).astype(int);od=np.argsort(cell,kind='stable');tri=tri[od];cell=cell[od]
        ch=[];st=0
        for i in range(1,len(tri)+1):
            if i==len(tri) or cell[i]!=cell[st]:
                q=p[tri[st:i]].reshape(-1,3);lo,hi=q.min(0),q.max(0);ch.append([st*3,(i-st)*3,*np.round((lo+hi)/2,2).tolist(),round(float(np.linalg.norm(hi-lo)/2),2)]);st=i
        return dict(n=len(A),v=put(A),i=put(tri.astype('<u4').ravel()),ni=int(tri.size),stride=A.dtype.itemsize,chunks=ch)
    st=s.struct;pr=s.props_arrays()
    S=pack(st[0],st[1],st[2],st[3],st[4],st[5],'s')
    ax=np.abs(pr[1]).argmax(1);u=np.where(ax[:,None]==2,pr[0][:,:2],np.where(ax[:,None]==0,pr[0][:,1:],pr[0][:,[0,2]]))*.5
    P_=pack(pr[0],pr[1],pr[2],pr[3],u,V,'p')
    # grille de lumière (0,5 m) échantillonnée au sol
    gs=.5;gw,gh=int((b[2]-b[0])/gs)+2,int((b[3]-b[1])/gs)+2;G=np.zeros((gh,gw,3));ok=np.zeros((gh,gw),bool);fr=s.walkw
    import shapely as sh
    X,Y=np.meshgrid(b[0]+np.arange(gw)*gs,b[1]+np.arange(gh)*gs);ok=sh.contains_xy(fr,X,Y)
    acc=np.zeros((gh,gw,3))
    for dx,dy in((0,0),(.2,.2),(-.2,.2),(.2,-.2),(-.2,-.2)):
        px=((X+dx-b[0]+.06)/s.lmsize*res).astype(int).clip(0,res-1);py=(res-1-((Y+dy-b[1]+.06)/s.lmsize*res)).astype(int).clip(0,res-1);acc+=L[py,px]/5
    ii=distance_transform_edt(~ok,return_distances=False,return_indices=True);G=acc[ii[0],ii[1]]
    # navigation (0,25 m)
    ns=.25;nw,nh=int((b[2]-b[0])/ns)+2,int((b[3]-b[1])/ns)+2;nav=s.free.buffer(-.34);X,Y=np.meshgrid(b[0]+np.arange(nw)*ns,b[1]+np.arange(nh)*ns);bits=np.packbits(sh.contains_xy(nav,X,Y).astype('u1').ravel())
    # segments de collision
    segs=[];feet=[(f.buffer(.03),h) for f,h in s.feet];fb=s.free.simplify(.02)
    for g in(fb.geoms if hasattr(fb,'geoms') else [fb]):
        for r in[g.exterior,*g.interiors]:
            c=np.array(r.coords)
            for a,e in zip(c,c[1:]):
                mid=Point((a+e)/2);t=0
                for f,h in feet:
                    if f.contains(mid): t=1 if h>=1.45 else 2;break
                segs+=[round(float(a[0]-ctr[0]),2),round(float(-(a[1]-ctr[1])),2),round(float(e[0]-ctr[0]),2),round(float(-(e[1]-ctr[1])),2),t]
    def cv(e):
        e=dict(e);e['x'],e['z']=round(e['x']-ctr[0],3),round(-(e.pop('y')-ctr[1]),3)
        for k in('path','pts'):
            if k in e: e[k]=[[round(p[0]-ctr[0],2),round(-(p[1]-ctr[1]),2)] for p in e[k]]
        if 'x0' in e: e['x0']-=ctr[0];e['x1']-=ctr[0]
        return e
    for z in s.zones: z['poly']=[[round(p[0]-ctr[0],2),round(-(p[1]-ctr[1]),2)] for p in z['poly']];z['x']=z['x']-ctr[0];z['z']=-(z.pop('y')-ctr[1])
    J=dict(name=n,**s.meta,scale=SC,struct=S,props=P_,wallH=s.wallH,bounds=[round(b[0]-ctr[0],2),round(-(b[3]-ctr[1]),2),round(b[2]-ctr[0],2),round(-(b[1]-ctr[1]),2)],
      grid=dict(s=gs,w=gw,h=gh,x=b[0]-ctr[0],z=-(b[1]-ctr[1]),d=base64.b64encode((np.sqrt(np.clip(G/LMK,0,1))*255).astype('u1').tobytes()).decode()),
      nav=dict(s=ns,w=nw,h=nh,x=b[0]-ctr[0],z=-(b[1]-ctr[1]),d=base64.b64encode(bits.tobytes()).decode()),
      segs=segs,ent=[cv(e) for e in s.ent],zones=s.zones,lights=[[round(l['x']-ctr[0],2),l['z'],round(-(l['y']-ctr[1]),2),l['e'],l['c']] for l in s.lights if l['kind']!='SUN'])
    json.dump(J,open(OUT+n+'.json','w'),separators=(',',':'),ensure_ascii=False,default=float);open(OUT+n+'.bin','wb').write(blob)
    print('  export',n,S['n'],P_['n'],len(blob)//1024,'Ko lm',os.path.getsize(OUT+n+'_lm.webp')//1024,'Ko')
if __name__=='__main__':
    res=int(os.environ.get('RES','1536'));q=float(os.environ.get('Q','1'))
    for n in sys.argv[1:]:
        s=levels.L[n]().compile()
        if not s.P: s.put('baril',99,99)
        L,V=bake(s,res,max(4,int(20*q)),max(4,int(32*q)),max(8,int(48*q)));export(s,L,V)
        if os.environ.get('SHOT'):
            c=[e for e in s.ent if e['k']=='spawn'][0];x,y=[float(v) for v in os.environ.get('AT',f"{c['x']},{c['y']}").split(',')]
            bl.cam((x,y-9.2,13.2),(x,y+.6,.6),lens=46);bpy.context.scene.view_settings.view_transform='AgX';bl.render(os.environ['SHOT']+n+'.png',1100,560,24)
