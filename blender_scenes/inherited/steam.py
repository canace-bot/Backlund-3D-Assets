"""Volumes travel with the source. Noise is advected in the slipstream, not attached to the hull."""
from stage import *

def haze(t,out,density,albedo,anisotropy=.2):
    v=node(t,'VolumePrincipled',Color=albedo,Density=density,Anisotropy=anisotropy,Density_Attribute='')
    connect(t,out.inputs['Volume'],v.outputs[0])

def plume(parent,p,speed,radius=1,opacity=1,white=False):
    ref=obj('Exhaust',p=p,parent=parent)
    ref.scale=(radius,)*3
    m,t,out=material('Steam' if white else 'Bituminous smoke')
    m.cycles.volume_step_rate=1.35
    pos=coord(t,ref)
    x,y,z=node(t,'SeparateXYZ',Vector=pos).outputs
    d=mathnode(t,'MAXIMUM',mul(t,x,-1),0)
    rise=add(t,mul(t,d,.163),mul(t,mathnode(t,'SQRT',d),.78))
    rad=bias(t,d,.138,.74)
    motion=animated(t,0,-(S.frame_end-1)*speed/(radius*24))
    uvw=xyz(t,mathnode(t,'SUBTRACT',x,motion),add(t,y,p[0]*2.35),add(t,z,mul(t,motion,.18)))
    # Broad curls and small, entrained filaments run at different speeds.
    warp=node(t,'TexNoise',Vector=uvw,Scale=.24,Detail=4,Roughness=.61,Distortion=.64).outputs[1]
    jitter=vec(t,'SCALE',vec(t,'SUBTRACT',warp,(.5,.5,.5)),mul(t,rad,2.1))
    centre=xyz(t,mathnode(t,'MAXIMUM',x,0),add(t,y,mul(t,d,-.054)),mathnode(t,'SUBTRACT',z,rise))
    dist=node(t,'VectorMath')
    dist.operation='LENGTH'
    connect(t,dist.inputs[0],vec(t,'ADD',centre,jitter))
    q=mathnode(t,'DIVIDE',dist.outputs[1],rad)
    falloff=bias(t,mul(t,q,q),-.62,1,True)
    n=noise(t,vec(t,'ADD',uvw,jitter),.81,4,.63,.37)
    wisps=bias(t,n,3.5,-1.1,True)
    fade=bias(t,d,-1/54,1,True)
    density=mul(t,mul(t,falloff,wisps),mul(t,mul(t,fade,fade),mathnode(t,'DIVIDE',.69*opacity,rad)))
    haze(t,out,density,(.78,.81,.82) if white else (.159,.147,.148),.26)
    pl=box('Turbulent plume',(-26,1.4,8.18),(56,22,17.1),m,parent=ref)
    for v in pl.data.vertices:
        if v.co.x>0:
            v.co.y*=.36
            v.co.z=v.co.z*.39-6.15
        else:v.co.z+=4.9
    return pl

