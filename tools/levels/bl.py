import bpy, numpy as np, math
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=4
    s.view_settings.view_transform='Standard'
    return s
def mat(emit_k=1.0,name='m'):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']
    a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs['Color'],b.inputs['Base Color'])
    e=nt.nodes.new('ShaderNodeVertexColor'); e.layer_name='Emi'; nt.links.new(e.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit_k
    b.inputs['Roughness'].default_value=.6; b.inputs['Specular IOR Level'].default_value=.3
    return m
def mesh(name,pos,nor,col,uvs=None,m=None):
    n=len(pos); me=bpy.data.meshes.new(name); me.vertices.add(n); me.loops.add(n); me.polygons.add(n//3)
    me.vertices.foreach_set('co',np.asarray(pos,'f4').ravel()); me.loops.foreach_set('vertex_index',np.arange(n,dtype='i4'))
    me.polygons.foreach_set('loop_start',np.arange(0,n,3,dtype='i4'))
    c=me.color_attributes.new('Col','FLOAT_COLOR','CORNER'); q=np.ones((n,4),'f4'); q[:,:3]=col[:,:3]; c.data.foreach_set('color',q.ravel())
    c=me.color_attributes.new('Emi','FLOAT_COLOR','CORNER'); q=np.ones((n,4),'f4'); q[:,:3]=col[:,:3]*col[:,3:4]; c.data.foreach_set('color',q.ravel())
    for un,u in (uvs or {}).items(): l=me.uv_layers.new(name=un); l.data.foreach_set('uv',np.asarray(u,'f4').ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(n//3,bool)); me.normals_split_custom_set(np.asarray(nor,'f4').tolist())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def light(kind,loc,energy,color,size=.2,rot=None,blend=.6,angle=100,sy=None):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=color
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
    elif kind!='SUN': l.shadow_soft_size=size
    else: l.angle=size
    if kind=='SPOT': l.spot_size=math.radians(angle); l.spot_blend=blend
    o=bpy.data.objects.new('l',l); o.location=loc
    if rot: o.rotation_euler=rot
    bpy.context.scene.collection.objects.link(o); return o
def cam(loc,look,lens=50,ortho=None):
    from mathutils import Vector
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera=o; return o
def render(path,w,h,spp=24):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.filepath=path; bpy.ops.render.render(write_still=True)
