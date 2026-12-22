"""Minsk Street. Original ground-floor geometry with iron, joinery and individual fired bricks."""
from cast import *

def glass():
    m,t,out=material('Rippled Victorian glass')
    p=coord(t)
    f=node(t,'Fresnel',IOR=1.53).outputs[0]
    diff=noise(t,p,4,3)
    n=noise(t,vec(t,'MULTIPLY',p,(4,4,.58)),7,4,.57)
    norm=node(t,'Bump',Strength=.53,Distance=.007,Height=add(t,diff,mul(t,n,.087))).outputs[0]
    b=node(t,'BsdfAnisotropic',Color=(.79,.87,.94),Roughness=.046,Normal=norm)
    tran=node(t,'BsdfTransparent',Color=(.717,.753,.79))
    g=node(t,'MixShader')
    connect(t,g.inputs[0],bias(t,f,.82,.142,True))
    connect(t,g.inputs[1],tran.outputs[0])
    connect(t,g.inputs[2],b.outputs[0])
    connect(t,out.inputs[0],g.outputs[0])
    return m

def brick():
    m=plain('Clinker · fired clay','8f4530',.64,0,.33)
    b=shader(m)
    t=m.node_tree
    p=coord(t)
    uv=vec(t,'MULTIPLY',p,(1.61,1.31,1.41))
    fine=photo(t,ph/'white_plaster_rough_01'/'Diffuse.jpg',uv)
    scuff=photo(t,ph/'white_plaster_rough_01'/'Displacement.jpg',uv,False)
    a=node(t,'Attribute')
    a.attribute_name='Pigment'
    pitted=noise(t,p,119,3,.68,.18)
    damp=noise(t,vec(t,'MULTIPLY',p,(1.3,1.5,.54)),2.8,6,.66)
    streak=noise(t,vec(t,'MULTIPLY',p,(4.4,5,.58)),3.14,5,.56,.23)
    tone=bias(t,add(t,damp,mul(t,streak,.45)),1.16,-.22,True)
    d=mix(t,.87,a.outputs['Color'],fine,'MULTIPLY')
    d=vec(t,'MULTIPLY',d,(.85,.986,1.03))
    color=vec(t,'SCALE',d,bias(t,tone,2.65,.56))
    connect(t,b.inputs['Base Color'],color)
    connect(t,b.inputs['Roughness'],bias(t,tone,.44,.175))
    connect(t,b.inputs['Coat Roughness'],bias(t,damp,.36,.079))
    bump=add(t,scuff,mul(t,pitted,.24))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=bump,Distance=.012,Strength=.95).outputs[0])
    return m

def metal(name,c,r,me):
    m=plain(name,c,r,me,.24)
    t=m.node_tree
    b=shader(m)
    p=coord(t)
    state=noise(t,p,12,5,.61,.14)
    rust=photo(t,ph/'rust_coarse_01'/'Diffuse.jpg',vec(t,'SCALE',p,2.9))
    connect(t,b.inputs['Base Color'],mix(t,bias(t,state,3.4,-1.78,True),c,rust))
    connect(t,b.inputs['Roughness'],bias(t,state,.42,r-.18,True))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=noise(t,p,91,5,.57),Distance=.00125,Strength=.77).outputs[0])
    return m

def enamel():
    m=plain('Brunswick green · gloss','172e25',.27,.045,.52)
    b=shader(m)
    t=m.node_tree
    p=coord(t)
    v=vec(t,'MULTIPLY',p,(7,7,.56))
    d=noise(t,v,7.5,4,.59,.33)
    old=noise(t,p,2.81,6,.63)
    connect(t,b.inputs['Base Color'],mix(t,bias(t,add(t,d,old),1.2,-.61,True),'0c1c18','384f32'))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=d,Distance=.00148,Strength=.57).outputs[0])
    connect(t,b.inputs['Coat Roughness'],bias(t,old,.35,.067))
    return m

def pebble():
    m=textured('Yorkstone · wet','white_plaster_rough_01',1.43,(.26,.247,.225),.34,.01,.0025,.51)
    t=m.node_tree
    b=shader(m)
    q=coord(t)
    a=noise(t,q,2.16,4,.54,.61)
    sheen=bias(t,a,6,-2.36,True)
    connect(t,b.inputs['Coat Weight'],bias(t,sheen,.81,.118))
    connect(t,b.inputs['Coat Roughness'],bias(t,sheen,-.19,.242))
    return m

def house_mats():
    return {0:textured('Damp mortar','white_plaster_rough_02',.791,(.473,.41,.352),.88,0,.0053),
        4:glow('Gas light',(1,.57,.248),6.7),7:glow('Coal',(1,.224,.038),2),
        9:plain('Zinc','393939',.24,.65),15:plain('Anthracite','1d1d1e',.6),
        19:pebble(),31:finish('Leaf',.61,.005,.12,.57,.24),
        32:metal('Wet wrought iron','252626',.258,.71),
        33:finish('Polished oak',.46,.06,.09,.67,.41),
        34:finish('Painted window frame',.48,.03,.17,.63,.44,8),
        35:brick(),37:textured('Limestone','white_plaster_rough_02',1.78,(.5,.464,.415),.59,0,.003,.10),
        38:glass(),39:metal('Oxidised brass','bd8544',.32,.88),
        40:enamel(),41:glow('Fanlight',(1,.57,.246),.31),42:glow('Gas upstairs',(1,.527,.24),1.3)}

def street_plate(distance,power):
    o=plate('Other side of Minsk Street',assets/'Minsk.png',distance,40,-1.84,1,power)
    o.scale.x=-1
    return o

