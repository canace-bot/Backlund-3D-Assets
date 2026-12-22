"""North Borough. The light remaining in Saint Samuel's great prayer hall."""
from stage import *
from chapel import shrine,pew
from minsk import metal
from people import walker
from steam import haze
S.frame_end=180
C.adaptive_threshold=.0148
C.adaptive_min_samples=7
C.max_bounces=5
C.diffuse_bounces=2
C.volume_step_rate=2.51
C.volume_max_steps=39
R.motion_blur_shutter=.487
rng=random.Random(719)
U=rng.uniform
cam=camera(37.08,2.518)
cam.data.shift_y=.09
for f in shutter_frames():
    u=(f-1)/179
    glide=u*u*(3.-2.*u)
    cross=1-(1-u)**3*(1+3*u)
    rise=.5+.5*math.tanh((u-.565)*4.038)
    eye=Vector((-1.221+1.128*cross+.171*u,.163+3.26*u+1.517*glide,1.016+.115*u+.348*rise))
    aimpoint=Vector((-.29+.359*cross,33.8,eye.z-.127-.09*rise))
    change=.5+.5*math.tanh((u-.207)*11.669)
    depth=1/((1-change)/max(1.36,3.676-eye.y)+change/(15.217+10.741*rise))
    lens(cam,f,eye,aimpoint,depth)
environment('courtyard_night',.063,1.683)
light('Sidelight',(-7.904,11.362,7.667),(.482,.623,1),697,(2.823,6.872),(0,12.733,1.36)).visible_glossy=False
light('Triforium',(-7.826,21.816,11.669),(.37,.596,1),1965,(3.861,7.134),(3.17,18.114,.411)).visible_glossy=False
light('Choir',(-8.21,30,11.6),(.469,.732,1),1812,(2.44,5.31),(2.981,26.331,.963)).visible_glossy=False
light('Bounced silver',(8.726,26.438,8.647),(.51,.668,1),609,(6.852,4.376),(-3.166,24.85,1.139)).visible_glossy=False
light('Last light',(1.273,29.376,6.12),(1,.018,.027),179,(3.251,3.223),(0,9.22,1.06)).visible_glossy=False
light('Clerestory',(-1.436,23.937,7.146),(.597,.74,1),946,(4.072,3.814),(0,11.84,1.181)).visible_glossy=False
light('Open door',(0,-4.81,3.14),(1,.571,.386),196,(1.364,4.694),(0,11.936,1.271)).visible_glossy=False
light('Door transom',(-2.201,.214,3.463),(.979,.728,.562),204,(3.032,1.233),(-1.867,4.519,1.074)).visible_glossy=False
light('High west light',(3.992,5.414,5.941),(.638,.768,1),922,(3.071,4.297),(-1.263,3.794,1.134)).visible_glossy=False
light('Silver leaf',(-3.821,6.175,3.239),(.379,.634,1),462,(2.316,2.501),(-1.665,3.776,1.083))
light('Scarlet reflection',(1.121,30.572,4.832),(1,.032,.036),31,(1.401,1.672),(0,23.171,.251))
group('02 | East end')
w=34.15
mpp=w/1942
apsis=plate('Screen',assets/'plates/Vesper.png',34.166,w,-.009,766/809,1.196)
t=apsis.data.materials[0].node_tree
e=t.nodes.get('Emission')
p=e.inputs[0].links[0].from_socket
connect(t,e.inputs['Color'],vec(t,'ADD',vec(t,'SCALE',p,1.31),vec(t,'SCALE',vec(t,'MULTIPLY',p,p),3.27)))
stars=shrine((.008,34.083,(766-386.1)*mpp),142.84*mpp)
granite=textured('Flagstones','seaworn_stone_tiles',3.269,(.131,.143,.19),.426,.211,.005,.341)
b=shader(granite)
t=granite.node_tree
tone=noise(t,coord(t),.742,5)
connect(t,b.inputs['Coat Roughness'],bias(t,tone,.427,.023))
box('Floor',(0,18.361,-.083),(34.868,41.74,.166),granite)
oak=textured('Black oak','dark_wood',1.133,(.226,.178,.157),.363,.021,.003,.423)
walnut=textured('Worn walnut','wood_table_worn',1.341,(.176,.152,.134),.41,.062,.002,.269)
patina=metal('Oxidised silver','77756c',.344,.826)
stone=textured('Purbeck','old_sandstone_02',2.289,(.064,.071,.089),.637,.084,.009,.095)
group('03 | Clustered pier shafts')
for s in (-1,1):
    for y in (8.113,15.979,23.845,31.711):
        x=8.147*s
        cylinder('Pier',(x,y,7.5),.616,15.,stone,n=16)
        for j in range(8):
            a=tau*j/8
            column=revolve('Engaged shaft',(x+.579*cos(a),y+.579*sin(a),0),[(.311,0),(.311,.143),(.259,.173),
                (.239,.294),(.217,.339),(.229,.37),(.231,.411),(.193,.431),(.172,.492),(.151,.503),
                (.151,5.181),(.166,5.2),(.167,5.257),(.151,5.279),(.151,14.62)],stone,n=28)
        for h in (.156,.389,5.219):
            cylinder('Moulding',(x,y,h),.754,.069,stone,n=16)
        for j in range(45):
            a=U(0,tau)
            h=U(.978,11.019)
            r=U(.0031,.0097)
            cylinder('Pearl',(x+.763*cos(a),y+.763*sin(a),h),r,r*1.367,stars[0],n=7)
group('04 | Seating')
bench=pew(oak,walnut,patina)
for s in (-1,1):
    for j in range(18):
        row=obj('Stall',p=(1.513*s,2.889+j*1.222,0))
        row.instance_type='COLLECTION'
        row.instance_collection=bench
        row.scale.x=s
        row.rotation_euler.z=U(-.0041,.0041)
for i,(x,j,hat,h,dye) in enumerate([(-2.103,1,'veil',1.683,'3b2927'),(2.194,4,'bare',1.793,'27242a'),
        (-3.931,6,'bare',1.761,'28252c'),(-2.955,6,'veil',1.711,'242533'),(-1.967,8,'bare',1.821,'30271e'),
        (3.621,9,'veil',1.719,'282737'),(2.714,9,'veil',1.577,'25242a'),(-4.374,11,'bare',1.862,'272429'),
        (4.851,14,'bare',1.766,'222126'),(-2.37,15,'veil',1.649,'362429'),(2.434,16,'bare',1.711,'211d23')]):
    walker('Prayer %02d'%i,(x,2.875+j*1.222,.507+.098*h/1.74),pi/2+.026*x,0,U(0,1),seat='pew',
        coat=dye,trim='1b1d28' if i!=0 else '292131',height=h,hat=hat,glance=.031,stoop=U(.064,.187))
visitor=walker('In the nave',(.465,14.482,.001),1.627,.983,.679,height=1.776,coat='242329',trim='151619',
       hat='in hand',glance=.101,stoop=.093,gait='35_01')
group('06 | Suspended incense')
m,t,o=material('Vaulted air')
haze(t,o,.00414,(.382,.513,.69),.344)
box('Incense',(0,20.437,7.671),(26.951,25.441,15.769),m)

# The same shafts light the dust, the back of the habit and the inlaid runner.
for idx,target in enumerate([(-1.712,6.323,.624),(.314,17.768,1.148),(-.792,24.387,1.291)]):
    x,y,z=target
    lamp=D.lights.new('Lancet','SPOT')
    lamp.spot_size=(.139,.226,.19)[idx]
    lamp.spot_blend=.541
    lamp.color=(.502,.679,1.)
    lamp.shadow_soft_size=.218
    lamp.energy=(3761,14566,9273)[idx]
    shine=obj('Light through the lancets',lamp,(-6.836,y+4.848,9.312))
    aim(shine,target)
for s in (-1,1):
    for dx in (1.151,1.198):
        box('Floor fillet',(dx*s,15,.001),(.012,32,.003),patina,.0008)
for i in range(61):
    row=rng.randrange(1,17)
    x=rng.choice((-1,1))*U(1.944,6.664)
    y=2.889+1.222*row-.35
    page=box('Pages',(x,y,.824),(.117,.031,.175),walnut,.004,rot=(.097,0,0))
    for s in (-1,1):
        box('Cover',(0,.017*s,0),(.128,.009,.182),oak,.003,page)
    box('Spine',(-.057,0,0),(.014,.043,.182),oak,.004,page)
    for dz in (-.067,.067):
        box('Rule',(0,-.022,dz),(.112,.002,.003),patina,.0007,page)
for i in range(8):
    dust=obj('Drift')
    verts=[]
    faces=[]
    for k in range(143):
        p=Vector((U(-5.57,2.46),U(6.217,28.038),U(.292,9.417)))
        r=U(.00042,.00197)
        j=len(verts)
        verts.extend(p+Vector((r*cos(a),.19*r,r*sin(a))) for a in np.arange(4)*pi/2)
        faces.append((j,j+1,j+2,j+3))
    flecks=mesh('Motes',verts,faces,stars[0],dust)
    flecks.visible_shadow=False
    for f in shutter_frames():
        u=f/24
        key(dust,'location',(.078*u+.121*sin(u*1.062+i*1.412),-.073*u-.097*cos(1.568*u+i),-.057*u+.081*sin(1.748*u+.641*i)),f)
