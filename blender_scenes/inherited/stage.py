"""Shared Cycles stage for the Backlund inserts. Metres, +Z up, camera towards +Y."""
import bpy, bmesh
import sys, math, random
import numpy as np
from math import pi, tau, sin, cos, sqrt, exp, atan2, radians
from mathutils import Vector, Matrix, Euler
from pathlib import Path
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
ph=assets/'PolyHaven'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
S=bpy.context.scene
D=bpy.data
R=S.render
R.engine='CYCLES'
R.resolution_percentage=100
R.fps=24
R.use_persistent_data=True
R.image_settings.file_format='PNG'
R.image_settings.color_depth='16'
R.image_settings.color_mode='RGB'
R.image_settings.compression=12
R.use_motion_blur=True
R.motion_blur_shutter=.48
S.unit_settings.system='METRIC'
S.view_settings.view_transform='AgX'
S.view_settings.look='AgX - Medium High Contrast'
C=S.cycles
C.device='GPU'
C.use_denoising=True
C.denoiser='OPENIMAGEDENOISE'
C.denoising_use_gpu=True
C.denoising_input_passes='RGB_ALBEDO_NORMAL'
C.denoising_prefilter='ACCURATE'
C.use_adaptive_sampling=True
C.adaptive_threshold=.012
C.adaptive_min_samples=8
C.max_bounces=6
C.diffuse_bounces=2
C.glossy_bounces=3
C.transmission_bounces=4
C.volume_bounces=0
C.sample_clamp_indirect=4
C.blur_glossy=.65
C.caustics_reflective=False
C.caustics_refractive=False
C.use_animated_seed=False
C.volume_step_rate=1.0
R.filter_size=1.33
S.world=D.worlds.new('Sky')
S.world.use_nodes=True
ZERO=(0,0,0)

def group(name):
    global collection
    collection=D.collections.new(name)
    S.collection.children.link(collection)
group('01 | Camera and lighting')
def obj(name,data=None,p=ZERO,parent=None):
    o=D.objects.new(name,data)
    collection.objects.link(o)
    o.location=p
    o.parent=parent
    if data is None:o.empty_display_size=.14
    return o

def mesh(name,v,f,mat=None,parent=None,p=ZERO,smooth=False):
    m=D.meshes.new(name)
    m.from_pydata(v,[],f)
    if mat:m.materials.append(mat)
    if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    m.update()
    return obj(name,m,p,parent)

def bevel(o,r,segments=3):
    mod=o.modifiers.new('Rounded edges','BEVEL')
    mod.width=r
    mod.segments=segments
    mod.limit_method='ANGLE'
    mod.harden_normals=True
    return o

def box(name,p,size,mat,edge=0,parent=None,rot=ZERO):
    x,y,z=np.array(size)*.5
    o=mesh(name,[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],
            [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,parent,p)
    o.rotation_euler=rot
    if edge:bevel(o,edge)
    return o

def grid(nx,ny):
    i=(np.arange(ny-1)[:,None]*nx+np.arange(nx-1)).reshape(-1)
    return np.stack([i,i+1,i+nx+1,i+nx],axis=1)

def revolve(name,p,profile,mat,parent=None,n=64,rot=ZERO):
    a=np.arange(n)*tau/n
    r,z=np.array(profile).T
    v=np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),z[:,None]+np.zeros(n)],axis=-1)
    i=np.arange((len(r)-1)*n)
    j=np.where(i%n==n-1,i-n+1,i+1)
    o=mesh(name,v.reshape(-1,3),np.stack([i,j,j+n,i+n],axis=1),mat,parent,p,True)
    o.rotation_euler=rot
    return o
def cylinder(name,p,r,h,mat,parent=None,n=48,rot=ZERO,lip=.001):
    b=min(lip,h*.18,r*.3)
    z=h*.5
    return revolve(name,p,[(0,-z),(r-b,-z),(r,-z+b),(r,z-b),(r-b,z),(0,z)],mat,parent,n,rot)
def rod(name,points,r,mat,parent=None,cyclic=False):
    cur=D.curves.new(name,'CURVE')
    cur.dimensions='3D'
    cur.bevel_depth=r
    cur.bevel_resolution=2
    cur.use_fill_caps=True
    sp=cur.splines.new('POLY')
    sp.points.add(len(points)-1)
    for q,v in zip(sp.points,points):q.co=(*v,1)
    sp.use_cyclic_u=cyclic
    cur.materials.append(mat)
    return obj(name,cur,ZERO,parent)

def lettering(name,body,p,height,mat,parent=None,font='GARA.TTF',rot=(pi/2,0,0),depth=.001):
    tx=D.curves.new(name,'FONT')
    tx.font=D.fonts.load('C:/Windows/Fonts/'+font,check_existing=True)
    tx.body=body
    tx.align_x='CENTER'
    tx.align_y='CENTER'
    tx.size=height
    tx.extrude=depth
    tx.bevel_depth=depth*.28
    tx.materials.append(mat)
    o=obj(name,tx,p,parent)
    o.rotation_euler=rot
    return o

def library(name,select=None):
    with D.libraries.load(str(ph/name/(name+'.blend')),link=False) as (fr,to):
        to.objects=[t for t in fr.objects if not select or select(t)]
    for o in to.objects:collection.objects.link(o)
    return to.objects

def key(o,attr,value,f):
    setattr(o,attr,value)
    o.keyframe_insert(data_path=attr,frame=f)
def shutter_frames():
    # Keep both cuts clear of Blender's eased end tangents during shutter integration.
    return range(-4,S.frame_end+6)
def uniform_motion():
    # Blender's Python key insertion can ignore the user's graph-editor default.
    for action in D.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        pts=curve.keyframe_points
                        if len(pts)==2:
                            pts[0].interpolation='LINEAR'
                            curve.update()

def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(mm,stop,far=3000):
    d=D.cameras.new('Spherical prime')
    d.lens=mm
    d.sensor_width=36
    d.clip_start=.01
    d.clip_end=far
    d.dof.use_dof=True
    d.dof.aperture_fstop=stop
    d.dof.aperture_blades=9
    d.dof.aperture_ratio=1.1
    S.camera=obj('Camera',d)
    return S.camera
def lens(cam,f,p,target,focus):
    key(cam,'location',p,f)
    aim(cam,target)
    cam.keyframe_insert(data_path='rotation_euler',frame=f)
    key(cam.data.dof,'focus_distance',focus,f)

def light(name,p,color,power,size,target=None,parent=None):
    l=D.lights.new(name,'AREA' if target is not None else 'POINT')
    o=obj(name,l,p,parent)
    l.color=color
    l.energy=power
    if target is not None:
        l.shape='RECTANGLE'
        l.size,l.size_y=size if isinstance(size,tuple) else (size,size)
        aim(o,target)
    else:l.shadow_soft_size=size
    return o

def environment(name,power,angle=0):
    t=S.world.node_tree
    bg=t.nodes.get('Background')
    tex=node(t,'TexEnvironment')
    tex.image=D.images.load(str(ph/(name+'.exr')),check_existing=True)
    m=node(t,'Mapping',Vector=node(t,'TexCoord').outputs['Generated'],Rotation=(0,0,angle))
    connect(t,tex.inputs[0],m.outputs[0])
    connect(t,bg.inputs[0],tex.outputs[0])
    bg.inputs[1].default_value=power

def linear(c):
    if isinstance(c,str):return tuple((i/255.)**2.2 for i in bytes.fromhex(c))
    return c
def connect(t,dst,v):
    if isinstance(v,bpy.types.NodeSocket):
        t.links.new(v,dst)
    else:
        if dst.type=='RGBA' and isinstance(v,str):v=linear(v)
        if dst.type=='RGBA' and len(v)==3:v=(*v,1)
        dst.default_value=v
def node(t,kind,**values):
    a=t.nodes.new("ShaderNode"+kind)
    for k,v in values.items():connect(t,a.inputs[k.replace('_',' ')],v)
    return a
def mathnode(t,op,a,b=0,c=0,clamp=False):
    m=node(t,'Math')
    m.operation=op
    m.use_clamp=clamp
    for i,v in enumerate((a,b,c)):connect(t,m.inputs[i],v)
    return m.outputs[0]
def mul(t,a,b):return mathnode(t,'MULTIPLY',a,b)
def add(t,a,b):return mathnode(t,'ADD',a,b)
def bias(t,a,k,v,clamp=False):return mathnode(t,'MULTIPLY_ADD',a,k,v,clamp)
def vec(t,op,a,b):
    n=node(t,'VectorMath')
    n.operation=op
    connect(t,n.inputs[0],a)
    connect(t,n.inputs['Scale' if op=='SCALE' else 1],b)
    return n.outputs[0]
def xyz(t,x,y,z):return node(t,'CombineXYZ',X=x,Y=y,Z=z).outputs[0]
def noise(t,p,scale,detail=3,rough=.58,dist=0):
    return node(t,'TexNoise',Vector=p,Scale=scale,Detail=detail,Roughness=rough,Distortion=dist).outputs[0]
def mix(t,f,a,b,op='MIX'):
    m=node(t,'MixRGB')
    m.blend_type=op
    for i,v in enumerate((f,a,b)):connect(t,m.inputs[i],v)
    return m.outputs[0]
def coord(t,ob=None):
    tex=node(t,'TexCoord')
    if ob:tex.object=ob
    return tex.outputs['Object']
def animated(t,v0,v1,nf=None):
    a=node(t,'Value').outputs[0]
    key(a,'default_value',v0,1)
    key(a,'default_value',v1,nf or S.frame_end)
    return a
def photo(t,path,p=None,color=True):
    a=node(t,'TexImage')
    a.image=D.images.load(str(path),check_existing=True)
    if not color:a.image.colorspace_settings.name='Non-Color'
    if p is not None:
        connect(t,a.inputs[0],p)
        a.projection='BOX'
        a.projection_blend=.18
    return a.outputs[0]
def material(name):
    mat=D.materials.new(name)
    mat.use_nodes=True
    t=mat.node_tree
    t.nodes.clear()
    out=node(t,'OutputMaterial')
    return mat,t,out
def plain(name,c,r=.5,metal=0,coat=0):
    mat,t,out=material(name)
    b=node(t,'BsdfPrincipled',Base_Color=c,Roughness=r,Metallic=metal,Coat_Weight=coat)
    connect(t,out.inputs['Surface'],b.outputs[0])
    return mat
def shader(m):return m.node_tree.nodes.get('Principled BSDF')
def glow(name,color,power):
    m,t,o=material(name)
    e=node(t,'Emission',Color=color,Strength=power)
    connect(t,o.inputs[0],e.outputs[0])
    m.cycles.emission_sampling='NONE'
    return m
def textured(name,asset,span,tint=(1,1,1),rough=.6,metal=0,bump=.003,coat=0):
    mat=plain(name,'ffffff',rough,metal,coat)
    t=mat.node_tree
    b=shader(mat)
    p=coord(t)
    p=vec(t,'MULTIPLY',p,tuple(1/a for a in span)) if isinstance(span,tuple) else vec(t,'SCALE',p,1/span)
    folder=ph/asset
    d=photo(t,folder/'Diffuse.jpg',p)
    connect(t,b.inputs['Base Color'],mix(t,1,d,tint,'MULTIPLY'))
    r=photo(t,folder/'Rough.jpg',p,False)
    connect(t,b.inputs['Roughness'],bias(t,r,rough*.78,rough*.51,True))
    if bump:
        h=photo(t,folder/'Displacement.jpg',p,False)
        connect(t,b.inputs['Normal'],node(t,'Bump',Height=h,Distance=bump,Strength=.72).outputs[0])
    return mat

def plate(name,path,y,width,z0,visible_fraction,strength):
    img=D.images.load(str(path),check_existing=True)
    height=width*img.size[1]/img.size[0]*visible_fraction
    w=width*.5
    m,t,out=material(name)
    col=photo(t,path)
    e=node(t,'Emission',Color=col,Strength=strength)
    connect(t,out.inputs[0],e.outputs[0])
    m.cycles.emission_sampling='NONE'
    o=mesh(name,[(-w,y,z0),(w,y,z0),(w,y,z0+height),(-w,y,z0+height)],[(0,1,2,3)],m)
    uv=o.data.uv_layers.new()
    for u,xy in zip(uv.data,[(0,1-visible_fraction),(1,1-visible_fraction),(1,1),(0,1)]):u.uv=xy
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_volume_scatter=False
    return o

