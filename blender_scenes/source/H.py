"""Beyond the lion gate. Autumn afternoon in the upper city."""
from stage import *
from minsk import metal
from weather import ivy,beads
from h27.people import walker
S.frame_end=156
C.adaptive_threshold=.016
C.adaptive_min_samples=6
R.motion_blur_shutter=.472
C.max_bounces=5
C.diffuse_bounces=2
rng=random.Random(196)
U=rng.uniform
cam=camera(48.5,2.171)
cam.data.shift_y=.089
for f in shutter_frames():
    u=(f-1)/(S.frame_end-1)
    move=1-(1-u)**4*(1+4*u)
    glide=u*u*(3-2*u)
    x=-1.672+2.963*move+.391*u
    y=.961*u+2.017*glide
    z=1.283+.139*glide+.041*u+.016*sin(pi*u)
    yaw=.013-.015*glide
    look=Vector((x,y,z))
    rack=.5+.5*math.tanh((u-.218)*16.05)
    lens(cam,f,look,look+Vector((yaw,1,0)),1/((1-rack)/max(.51,2.7-y)+rack/(16.64+2.51*u)))
environment('venice_dawn_1',.324,2.01)
sun=D.lights.new('Cloudbreak','SUN')
sun.energy=2.871
sun.angle=.152
sun.color=(1,.719,.452)
aim(obj('Early sun',sun,(-51,66,33)),ZERO)
light('Cool sky',(-2,9,18),(.612,.783,1.),2514,(22,32),(0,15,0))
light('Honey-coloured wall',(-7,-3,5),(1,.72,.476),731,(3.65,6),(-1.75,3,1.61)).visible_glossy=False
light('Reflection of the garden',(-5.626,-.774,4.23),(1,.764,.519),221,(1.76,3.169),(-1.794,2.78,1.461)).data.shape='ELLIPSE'
light('Backlight on the cloaks',(-2,35,6),(1,.723,.489),1461,(5,3),(-1,26,1.2))
group('02 | The great house')
distance=70.3
width=55.55
back=plate('Orangery',assets/'plates'/'Orangery.png',distance,width,-.018,610/809,1)
t=back.data.materials[0].node_tree
e=t.nodes.get('Emission')
p=e.inputs[0].links[0].from_socket
bright=vec(t,'MULTIPLY',p,p)
combined=vec(t,'ADD',vec(t,'SCALE',p,.989),vec(t,'SCALE',vec(t,'MULTIPLY',bright,bright),3.05))
connect(t,e.inputs[0],vec(t,'ADD',combined,(.0046,.0061,.0072)))
road=textured('Wet granite','seaworn_stone_tiles',3.832,(.683,.573,.448),.526,0,.025,.418)
t=road.node_tree
b=shader(road)
p=coord(t)
d=noise(t,p,.48,6,.654,.21)
wet=bias(t,d,13.4,-6.33,True)
connect(t,b.inputs['Coat Roughness'],bias(t,wet,-.29,.339))
connect(t,b.inputs['Coat Weight'],bias(t,wet,.64,.239))
box('Courtyard',(0,30,-.154),(75,91,.308),road)
group('03 | Lion gate')
black=metal('Wrought iron','182226',.376,.76)
shader(black).inputs['Coat Roughness'].default_value=.268
gilt=metal('Fire gilding','c79848',.28,.929)
oxide=metal('Bronze in shadow','724520',.433,.731)
marble=textured('Oolitic limestone','old_sandstone_02',2.413,(.802,.817,.794),.519,0,.009,.163)
x=-1.794
y=2.871
z=1.46
for i in range(-6,4):
    xi=x+.151*i
    box('Square stock',(xi,y,1.439),(.034,.034,2.878),black,.004)
    for h in (1.085,1.91):
        cylinder('Collar',(xi,y,h),.032,.038,gilt,n=8,lip=.002)
for h in (1.096,1.935):
    box('Crosshead',(x-.222,y,h),(1.527,.053,.041),black,.006)
box('Lock stile',(x+.512,y,1.39),(.094,.083,2.783),black,.007)
box('Fillet',(x+.514,y-.044,1.39),(.031,.011,2.782),gilt,.005)
for radius,thick,deep,mat in [(.325,.044,0,black),(.299,.042,.017,gilt),(.291,.032,.026,black),(.263,.042,.025,oxide),(.252,.044,.031,black)]:
    cylinder('Medallion',(x,y-deep-.045,z),radius,thick,mat,n=144,rot=(pi/2,0,0),lip=.005)
for i in range(52):
    a=tau*i/52
    cylinder('Chasing',(x+.279*cos(a),y-.084,z+.279*sin(a)),.0079,.011,gilt,n=14,rot=(pi/2,0,0),lip=.0039)
lion=library('lion_head')[0]
# The small plinth on the scan is a separate connected component.
bm=bmesh.new()
bm.from_mesh(lion.data)
base={min(bm.verts,key=lambda v:v.co.z)}
island=list(base)
for v in island:
    for edge in v.link_edges:
        pt=edge.other_vert(v)
        if pt not in base:base.add(pt);island.append(pt)
bmesh.ops.delete(bm,geom=island,context='VERTS')
bm.to_mesh(lion.data)
bm.free()
lion.location=(x,y-.142,z-.247)
lion.scale=(1.051,)*3
for s in (-1,1):
    for sign in (-1,1):
        knots=[]
        for k in np.linspace(0,1,81):
            a=1.24+7.83*k
            r=.128*(1-.86*k)
            knots.append((x+s*(.357+r*cos(a)),y-.041,z+sign*(.203+r*sin(a))))
        # Return each scroll to the square upright, where the smith riveted it.
        a=Vector(knots[0])
        stop=Vector((x+.453*s,y-.033,a.z-.012*sign))
        rod('Scroll',[stop,a.lerp(stop,.53)+Vector((0,0,.003*sign))]+knots,.013,black)
        cylinder('Keeper',stop,.018,.026,oxide,n=32,rot=(pi/2,0,0),lip=.004)
        cylinder('Round head',stop+Vector((0,-.014,0)),.009,.011,gilt,n=24,rot=(pi/2,0,0),lip=.004)
        cylinder('Rosette',knots[-1],.025,.028,gilt,n=24,rot=(pi/2,0,0),lip=.01)
dew=[]
for i in range(468):
    a=U(0,tau); r=U(.172,.318)
    d=.045 if r>.303 else .085 if r>.287 else .06 if r>.265 else .077
    rad=U(.00065,.0038)
    dew.append(((x+r*cos(a),y-d-rad*.21,z+r*sin(a)),(rad,rad*.73,rad*U(1.1,2.1))))
for i in range(360):
    rad=U(.0006,.0036)
    dew.append(((x+.151*rng.randint(-6,3)+U(-.013,.013),y-.016,U(.94,2)),(rad,rad*.89,rad*U(1.2,2.2))))
beads('After the rain',dew)
ivy([(x-1.045,y-.151,.991,1.133,.279,.081),(x-.823,y-.079,1.96,.719,.386,.097),(x-.701,y-.101,1.065,-.542,.251,.091)])
group('04 | The visitors')
walker('Visitor',(-5.131,25.72,0),.931,1.112,.185,height=1.688,coat='5d2126',trim='210e18',skirt='591e25',umbrella='2d1820',glance=-.366,gait='35_01')
walker('Escort',(-4.086,24.958,0),.931,1.109,.681,height=1.822,coat='1e2428',trim='1b171b',glance=.476,gait='07_01')
walker('Footman',(6.113,66.19,0),-1.632,0,.218,height=1.789,coat='33242a',hat='bowler')
walker('Page',(10.826,65.65,0),-2.486,0,.733,height=1.729,coat='33242a',hat='bowler')
walker('Delivery',(-13.992,51.4,0),.371,1.216,.116,height=1.709,coat='514334',hat='cap',load=True,gait='08_01')

group('05 | The fountain and the lion masks')
pool=obj('Tazza',p=(6.614,18.46,0))
basalt=textured('Leaded limestone','old_sandstone_02',2.68,(.362,.382,.396),.613,0,.022,.157)
for stone in (basalt,marble):
    t=stone.node_tree
    b=shader(stone)
    p=coord(t)
    grain=noise(t,vec(t,'MULTIPLY',p,(2.61,2.61,.89)),4.3,5,.674,.131)
    edge=noise(t,p,22.4,4,.65)
    weather=bias(t,add(t,grain,mul(t,edge,.53)),3.88,-2.63,True)
    colour=b.inputs['Base Color'].links[0].from_socket
    connect(t,b.inputs['Base Color'],mix(t,weather,colour,'333528'))
    connect(t,b.inputs['Coat Roughness'],bias(t,grain,.41,.062))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,grain,mul(t,edge,.438)),Distance=.019,Strength=.718).outputs[0])
bronze=metal('Weathered bell bronze','4a4d39',.386,.687)
revolve('Base course',ZERO,[(0,0),(2.91,0),(2.91,.12),(2.89,.14),(2.79,.14),(2.78,.22),(2.61,.23),
    (2.592,.279),(2.573,.34),(2.579,.515),(2.65,.536),(2.662,.571),(2.64,.615),(2.43,.615),
    (2.396,.59),(2.369,.29),(0,.29)],basalt,pool,192)
revolve('Coping',ZERO,[(2.42,.565),(2.656,.565),(2.68,.593),(2.689,.633),(2.674,.662),
    (2.641,.673),(2.391,.673),(2.354,.643),(2.349,.567),(2.42,.565)],marble,pool,192)
revolve('Stem',ZERO,[(0,.47),(.621,.47),(.616,.691),(.581,.748),(.423,.786),(.381,.889),(.39,.923),
    (.345,.956),(.246,1.073),(.229,1.25),(.253,1.324),(.302,1.366),(.33,1.46),(.436,1.476),(.44,1.503),(.534,1.522),(.52,1.571),(0,1.592)],basalt,pool,96)
revolve('Lower shell',ZERO,[(.27,1.48),(.524,1.569),(.781,1.625),(.976,1.696),(1.13,1.779),(1.213,1.883),(1.276,1.905),(1.298,1.934),
    (1.282,1.957),(1.188,1.968),(1.148,1.909),(.976,1.827),(.747,1.762),(.219,1.719),(0,1.71)],marble,pool,160)
revolve('Upper shell',ZERO,[(0,1.75),(.292,1.75),(.258,2.018),(.192,2.14),(.171,2.39),(.281,2.451),
    (.487,2.487),(.654,2.579),(.704,2.667),(.736,2.692),(.727,2.718),(.652,2.733),(.632,2.659),(.383,2.562),(.271,2.544),(0,2.53)],bronze,pool,120)
revolve('Crown',ZERO,[(0,2.524),(.145,2.524),(.14,2.789),(.078,2.867),(.15,2.953),(.182,3.047),(.165,3.142),(.057,3.261),(0,3.27)],gilt,pool,64)
for j in range(12):
    a=tau*j/12+.07
    mask=obj('Mask',lion.data,(2.603*cos(a),2.603*sin(a),.275),pool)
    mask.scale=(.559,)*3
    mask.rotation_euler.z=a+pi/2
    cylinder('Spout',(1.253*cos(a),1.253*sin(a),1.901),.051,.167,bronze,pool,24,(0,pi/2,a))
    cylinder('Spout ring',(1.331*cos(a),1.331*sin(a),1.901),.062,.026,gilt,pool,36,(0,pi/2,a))
    for k in range(3):
        b=a+k*tau/36
        rod('Flute',[(r*cos(b),r*sin(b),h) for r,h in [(.417,1.527),(.603,1.579),(.834,1.642),(.971,1.698),(1.158,1.81),(1.204,1.894)]],.028,marble,pool)
water=plain('Black mirror','142223',.062,.019,.64)
b=shader(water)
t=water.node_tree
drift=animated(t,0,1.18)
q=coord(t)
surf=noise(t,vec(t,'ADD',q,xyz(t,drift,0,mul(t,drift,.37))),8,4,.61)
connect(t,b.inputs['Normal'],node(t,'Bump',Height=surf,Distance=.028,Strength=.71).outputs[0])
for r,z in [(2.4,.537),(1.186,1.928),(.67,2.696)]:
    cylinder('Pool',(0,0,z),r,.031,water,pool,128)
jet,t,out=material('Entrained air')
fres=node(t,'Fresnel',IOR=1.333).outputs[0]
glint=node(t,'BsdfAnisotropic',Color=(.942,.975,1.),Roughness=.082)
g=node(t,'MixShader')
connect(t,g.inputs[0],bias(t,fres,.694,.24))
connect(t,g.inputs[1],node(t,'BsdfTransparent',Color=(.934,.949,.95)).outputs[0])
connect(t,g.inputs[2],glint.outputs[0])
connect(t,out.inputs[0],g.outputs[0])
# Each stream has a ballistic mean path, waves propagating from the mouth and spray downstream.
gen=np.random.default_rng(542)
events=[]
for n,z0,z1,r0,speed,vz,radius in [(12,1.901,.529,1.338,1.143,.311,.029),(10,2.701,1.91,.72,.791,.091,.019),(9,3.245,2.658,.026,.7,1.725,.015)]:
    for j in range(n):
        a=tau*j/n+.07
        duration=(vz+sqrt(vz**2+19.62*(z0-z1)))/9.81
        ts=np.linspace(0,duration,58)
        flow=speed*U(.922,1.068)
        dist=r0+flow*ts
        h=z0+vz*ts-4.905*ts**2
        centre=np.stack([dist*cos(a),dist*sin(a),h],axis=1)
        tube=rod('Run',centre,radius,jet,pool)
        tube.data.bevel_resolution=1
        tube.visible_shadow=False
        for i,point in enumerate(tube.data.splines[0].points):point.radius=(1-.845*(i/57)**.936)*(1+.114*sin(i*1.147+a))
        for birth in np.arange(-.83,S.frame_end/24+.29,.0048):
            # A coherent thread breaks up as it falls.
            moment=duration*(.117+.68*U(0,1)**.667)
            origin=centre[round(moment*57/duration)] + gen.normal(0,radius*.277,3)
            velocity=np.array([flow*cos(a),flow*sin(a),vz-9.81*moment])+gen.normal(0,.082,3)
            events.append((*origin,*velocity,birth+U(-.002,.002),duration-moment,U(.0037,.0119)))
            # Secondary splash emitted on impact with the basin.
            v=U(.34,1.99)
            origin=centre[-1]+gen.normal(0,.046,3)
            events.append((*origin,U(-.91,.91),U(-.91,.91),v,birth,2*v/9.81,U(.0014,.006)))
        for idx in range(2):
            if idx==0:tube.shape_key_add(name='Jet')
            w=tube.shape_key_add(name='Vibration',from_mix=False)
            w.slider_min=-1
            bias0=U(0,tau)
            for i,v in enumerate(w.data):
                v.co.x+=radius*.411*(i/57)**1.541*sin(bias0+i*.77+idx*1.57)
                v.co.y+=radius*.349*(i/57)**1.412*cos(bias0+i*.54+idx*1.57)
            for f in range(-4,S.frame_end+6,2):key(w,'value',sin(.673*f+a*6+idx*pi/2+.22*cos(f*.3)),f)
from drops import spray
spray('Broken streams',pool,events,jet)
