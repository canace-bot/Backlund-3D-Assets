"""Hillston. Following a private carriage past the Exchange just after a shower."""
from stage import *
from lane import paving
from steam import haze
from brougham import passing
from people import walker
from minsk import metal,glass
from weather import rain

S.frame_end=168
R.motion_blur_shutter=.451
C.adaptive_threshold=.016
C.adaptive_min_samples=6
C.max_bounces=5
C.volume_step_rate=3.51
cam=camera(43.8,2.58)
cam.data.shift_y=.051
for f in shutter_frames():
    u=(f-1)/167
    move=u*u*(3-2*u)
    eye=Vector((-2.828+5.876*(.51*u+.49*move),-.298+.803*move,1.201-.106*move+.019*sin(tau*u)))
    yaw=-.0343+.0691*move
    target=eye+Vector((yaw,1,.0015*sin(4.25*u)))
    focus=16.561-eye.y+1.592*(2*u-1)**2+6*(.5+.5*math.tanh((u-.915)*21))
    lens(cam,f,eye,target,focus)
environment('venice_dawn_1',.276,1.846)
sun=D.lights.new('After the rain','SUN')
sun.color=(1,.677,.411)
sun.angle=.071
sun.energy=3.154
aim(obj('Light down the lane',sun,(22,73,29)),ZERO)
light('Eastern sky',(-4,8,17),(.553,.742,1),2078,(21,26),(-1,12,1)).visible_glossy=False
light('Between buildings',(3.394,28.391,5.934),(1,.572,.349),4925,(3.81,7.112),(1.381,12.924,.508)).visible_glossy=False
light('Shop windows',(-9,2,3.722),(.751,.828,1),1202,(6.21,6),(-2,15,1.429)).visible_glossy=False
light('Reflection of sky',(4,28,6.94),(1,.692,.391),633,(1.833,7.5),(1,17,.413))
group('02 | Exchange steps and coffee house')
# Stock exchange, street opening and the rounded bank corner at their own depths.
m,t,out=material('Backlit Portland stone')
focal=33.61*1942/37.311
x,y,z=node(t,'SeparateXYZ',Vector=node(t,'NewGeometry').outputs['Position']).outputs
u=bias(t,mathnode(t,'DIVIDE',x,y),focal/1942,.5)
v=bias(t,mathnode(t,'DIVIDE',add(t,z,-1.23),y),focal/809,1-645.47/809)
img=node(t,'TexImage',Vector=xyz(t,u,v,0))
img.image=D.images.load(str(assets/'plates/Exchange.png'))
img.extension='EXTEND'
e=node(t,'Emission',Color=img.outputs['Color'],Strength=1.18)
connect(t,out.inputs[0],e.outputs[0])
m.cycles.emission_sampling='NONE'
elevation=[(0,33.61),(1016,33.61),(1042,34.021),(1076,34.204),(1084,36.281),
    (1106,39.114),(1121,41.023),(1141,44.164),(1165,46.245),(1201,46.88),(1230,45.198),
    (1266,43.839),(1310,41.169),(1364,38.194),(1421,36.142),(1442,35.609),(1473,34.175),
    (1529,33.634),(1623,33.21),(1764,33.081),(1942,33.081)]
points=[]
for pixel,y in elevation:
    for v in (776,0):
        points.append(((pixel-971)*y/focal,y,1.23+(645.47-v)*y/focal))
building=mesh('Temple of commerce',points,grid(2,len(elevation))[:,::-1],m)
building.visible_shadow=False
building.visible_diffuse=False
building.visible_volume_scatter=False
lane=mesh('Street beyond the square',[(-13,33.406,.131),(14,33.406,.131),(14,50,.131),(-13,50,.131)],[(0,1,2,3)],m)
lane.visible_volume_scatter=False
lane.visible_shadow=False
lane.visible_diffuse=False
e=t.nodes.get('Emission')
a=e.inputs[0].links[0].from_socket
b=vec(t,'MULTIPLY',a,a)
connect(t,e.inputs[0],vec(t,'ADD',a,vec(t,'SCALE',vec(t,'MULTIPLY',b,b),5.17)))
# Break up the long sun streak at the far kerb with the shadow of the two street elevations.
group('03 | Lombard paving')
U=random.Random(38).uniform
water=paving(465,29.66,6.43,23.45)
kerb=textured('Pavement edge','old_sandstone_02',1.923,(.133,.146,.169),.448,0,.008,.53)
slab=textured('Paving flags','seaworn_stone_tiles',3.794,(.53,.442,.336),.346,0,.012,.716)
box('Pavement',(0,46.576,.048),(39.661,43.861,.163),slab,.004)
t=slab.node_tree
b=shader(slab)
wet=noise(t,coord(t),1.47,7,.619)
connect(t,b.inputs['Coat Roughness'],bias(t,wet,.459,.096))
connect(t,b.inputs['Coat Weight'],bias(t,wet,-.694,.734))
for side in (-1,1):
    wall=box('Off-camera mass',(7.668+12.73*side,39.58,9.02),(19.233,8,9.583),kerb)
    wall.visible_camera=False
    wall.visible_glossy=False
x=-17
while x<17:
    w=U(.798,1.345)
    box('Kerb',(x+w/2,24.527,.047),(w-.007,.26,.166+U(-.007,.004)),kerb,.014)
    x+=w
passing((-8.782,15.834,0))
group('07 | At the bank')
walker('Broker',(-7.839,27.69,.129),-.038,1.261,.364,coat='25252a',trim='383534',hat='tall',glance=-.653,umbrella='191b1d',gait='08_01')
walker('Clerk',(-8.47,28.442,.129),-.054,1.31,.793,coat='39312b',trim='242025',hat='bowler',glance=-.687,load=True)
walker('Client',(6.448,25.218,.129),3.109,1.136,.728,height=1.647,coat='4d3732',trim='2f2223',skirt='301f1e',umbrella='372527',gait='35_01')
walker('Partner',(1.141,29.752,.129),-.126,0,.774,coat='23252b',hat='bowler',glance=-.418)
walker('Solicitor',(2.036,29.671,.129),3.2,0,.183,coat='312a28',hat='tall',glance=.319,offer=True)
m,t,out=material('Gold dust')
haze(t,out,.00524,(.538,.481,.431),.319)
box('Haze',(0,25,6.392),(42.46,16.737,13.278),m)
rain(152,[(-10.66,7.411,.086),(12.68,24.058,6.281)],(3.761,17.845,2.744),617,6.834)

# Additional business around the edges of the frame.
walker('Accountant',(-14.11,25.342,.129),.009,1.415,.849,height=1.721,coat='252226',trim='212329',hat='tall',gait='08_01',load=True,glance=.245)
walker('Ladies maid',(13.812,28.203,.129),3.176,1.011,.034,height=1.611,coat='353237',trim='1a1921',skirt='282427',hat='bonnet',glance=.352,gait='07_04')
walker('Mistress',(13.916,29.412,.129),3.173,1.054,.679,height=1.719,coat='483133',trim='312825',skirt='403339',hat='bonnet',umbrella='34262b',glance=-.436,gait='35_01')
walker('Entering bank',(-4.591,32.21,.129),3.245,.912,.642,height=1.835,coat='27272a',trim='151619',hat='tall',glance=.573,gait='35_01')
walker('Leaving client',(-3.424,31.967,.129),3.22,.949,.059,height=1.624,coat='362c2b',trim='242220',skirt='343032',glance=-.312,gait='07_04')
walker('Commissionaire',(8.048,31.781,.129),-1.946,0,.673,coat='352a25',trim='524538',hat='tall',glance=.656)
from portraits import close_cast
close_cast(exchange=True)
group('08 | Before the turn into the square')
lamp=library('street_lamp_01')[0]
lamp.data.materials[1]=glass()
lamp.data.materials[2]=glow('Gas mantle',(1,.513,.193),68.371)
for i,(x,y,z) in enumerate([(-6.493,24.797,.129),(7.673,24.803,.129),(-3.717,4.67,.079)]):
    post=lamp if i==0 else obj('Gas lantern',lamp.data)
    post.location=(x,y,z)
    post.rotation_euler.z=.63+i*.47
    light('Gaslight',(x,y-.182,z+3.249),(1,.547,.245),33.451,.129)
    cylinder('Plinth',(x,y,z-.083),.31,.187,kerb,n=12,lip=.021)
# The camera passes one end of an iron bench, below the cabman's line of sight.
railing=metal('Street iron','172126',.363,.727)
for x in (-4.712,-4.168):
    cylinder('Rail post',(x,4.64,.524),.038,.979,railing,n=24,lip=.007)
    for z in (.808,.963,1.016):cylinder('Torus',(x,4.64,z),.059,.048,railing,n=28,lip=.011)
    revolve('Top',(x,4.64,1.024),[(.044,0),(.072,.061),(.077,.079),(.056,.119),(0,.182)],railing,n=32)
for z in (.891,.483):
    cylinder('Back',(-6.182,4.64,z),.043,4.911,railing,n=32,rot=(0,pi/2,0))
