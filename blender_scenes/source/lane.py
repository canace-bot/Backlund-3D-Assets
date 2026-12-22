"""Paved yards. Individually bedded setts and the film of water between them."""
from stage import *

def ripple_surface(name,size):
    m=plain(name,'251f18',.129,0,.231)
    t=m.node_tree
    b=shader(m)
    b.inputs['IOR'].default_value=1.337
    b.inputs['Coat IOR'].default_value=1.334
    p=coord(t)
    drift=animated(t,0,(S.frame_end-1)/24)
    height=mul(t,noise(t,vec(t,'ADD',p,xyz(t,mul(t,drift,.089),0,0)),41,3,.68),.083)
    for span,speed,phase in [(size,1.24,0),(size*1.45,1.72,6.21)]:
        field=node(t,'TexVoronoi',Scale=1/span,Vector=vec(t,'ADD',p,(phase,.19*phase,0)))
        field.voronoi_dimensions='2D'
        d=field.outputs['Distance']
        hue=node(t,'SeparateXYZ',Vector=field.outputs['Color']).outputs[0]
        age=mathnode(t,'FRACT',add(t,bias(t,hue,8.21,.331),mul(t,drift,speed)))
        # Each impact emits a packet of radially travelling capillary waves.
        delta=add(t,d,mul(t,age,-.382))
        amp=bias(t,mul(t,delta,delta),-132.,1.,True)
        amp=mul(t,amp,bias(t,d,-2.46,1.,True))
        amp=mul(t,amp,bias(t,age,11,0,True))
        ring=mathnode(t,'SINE',mul(t,delta,101.))
        height=add(t,height,mul(t,ring,amp))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=height,Distance=.0024,Strength=.519).outputs[0])
    connect(t,b.inputs['Roughness'],bias(t,noise(t,p,1.08,6,.653),.219,-.018))
    return m

def paving(seed,width,begin,end,quay=False):
    rng=np.random.default_rng(seed)
    mat=textured('Soot and porphyry','cobblestone_floor_09',2.81,(.446,.473,.512),.417,0,.0041,.457)
    t=mat.node_tree
    b=shader(mat)
    p=coord(t)
    base=b.inputs['Base Color'].links[0].from_socket
    fine=noise(t,p,94,5,.6)
    patch=noise(t,p,2.58,5,.71,.192)
    dye=node(t,'Attribute')
    dye.attribute_name='Tone'
    connect(t,b.inputs['Base Color'],vec(t,'SCALE',base,mul(t,dye.outputs['Fac'],bias(t,patch,1.308,.32))))
    connect(t,b.inputs['Coat Roughness'],bias(t,add(t,fine,patch),.287,-.14,True))
    connect(t,b.inputs['Coat Weight'],bias(t,fine,1.391,.07,True))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,fine,patch),Distance=.0027,Strength=.618).outputs[0])
    tiles=[]
    y=begin
    while y<end:
        h=rng.uniform(.112,.167)
        x=-width/2-rng.uniform(0,.293)
        while x<width/2:
            w=rng.uniform(.167,.306)
            tiles.append((x+w/2,y+h/2,w/2-.002,h/2-.002))
            x+=w
        y+=h
    x,y,w,h=np.array(tiles).T
    m=len(x)
    z=.005*np.sin(2.13*x+.62*y)+.004*np.cos(3.215*y-1.35*x)+rng.normal(0,.0026,m)
    # Some depressions run across several rows.
    z-=.011*np.exp(-((x-.34+.39*np.sin(1.26*y))**2)/.34)
    rings=[]
    dx,dy=rng.normal(0,.0021,(2,m,1))
    shape=np.array([(-1,-.73),(-.799,-1),(.793,-1),(1,-.699),(1,.72),(.797,1),(-.79,1),(-1,.72)])
    offsets=rng.normal(0,.016,(m,8,2))
    for inset,dz in [(0,-.031),(.0021,-.011),(.0079,-.003),(.0173,0)]:
        rx=(shape[:,0]+offsets[:,:,0])*(w-inset)[:,None]
        ry=(shape[:,1]+offsets[:,:,1])*(h-inset)[:,None]
        rz=z[:,None]+dz+dx*shape[:,0]+dy*shape[:,1]+rng.normal(0,.00142,(m,8))
        rings.append(np.stack([x[:,None]+rx,y[:,None]+ry,rz],axis=2))
    vertices=np.concatenate(rings,axis=1).reshape(-1,3)
    i=np.arange(24)
    j=i+1-8*((i+1)%8==0)
    edges=np.stack([i,j,j+8,i+8],axis=1)
    faces=np.vstack([edges,[[24,25,26,27],[24,27,28,31],[31,28,29,30]]])
    blocks=mesh('Crowns and joints',vertices,(faces+np.arange(m)[:,None,None]*32).reshape(-1,4),mat,smooth=True)
    attr=blocks.data.attributes.new('Tone','FLOAT','POINT')
    attr.data.foreach_set('value',np.repeat(rng.uniform(.532,1.496,m).astype('f'),32))
    water=ripple_surface('Surface water',.561)
    box('Water table',(0,(begin+end)/2,-.059),(width+.12,end-begin,.102),water)
    if quay:return blocks,D.objects["Water table"]
    back=textured('Distant cobbles','cobblestone_floor_09',3.025,(.32,.37,.421),.343,0,.024,.572)
    box('To the end of the row',(0,end+59.927,-.094),(width+6,120,.176),back)
    return water
