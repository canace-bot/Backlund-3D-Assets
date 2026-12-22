"""Tea out of the hold, at the end of the shift."""
from stage import *
from people import walker
from harbour import *
from derrick import crane
from steam import haze
from lane import paving
from weather import beads
S.frame_end=180
C.adaptive_threshold=.016
C.adaptive_min_samples=6
C.max_bounces=5
C.diffuse_bounces=2
C.volume_step_rate=3.58
C.volume_max_steps=36
R.motion_blur_shutter=.463
cam=camera(34.871,3.658)
cam.data.shift_y=.032
for f in shutter_frames():
    u=(f-1)/179
    rise=u*u*(3-2*u)
    move=.342*u+.658*(1-(1-u)**3*(1+3*u))
    eye=Vector((-2.047+4.431*move,-5.41+1.209*u+.893*rise,3.016+.356*u+2.241*rise))
    yaw=.107-.128*move
    target=eye+Vector((yaw,1,.049-.054*rise))
    pull=.5+.5*math.tanh((u-.213)*16.297)
    lens(cam,f,eye,target,1/((1-pull)/max(1.17,-eye.y-2.682)+pull/(19.197-eye.y)))
environment('venice_dawn_1',.187,.871)
light('Evening sky',(-7.34,12.97,17.622),(.612,.748,1),2773,(13.261,17.8),(-3,19.14,2.18)).visible_glossy=False
sun=D.lights.new('Sun through the weather','SUN')
sun.angle=.124
sun.energy=2.652
sun.color=(1,.439,.203)
aim(obj('Behind the docks',sun,(39,136,28.5)),ZERO)
light('Late light',(18.1,46.772,8.867),(1,.365,.156),6447,(7.65,4.679),(3,18,2.876)).visible_glossy=False
light('Through the shed',(-9.217,5.17,6.217),(1,.517,.289),712,(4.019,2.183),(-3,14.19,2.21)).visible_glossy=False
light('Sky on the iron',(-2.481,-3.692,4.813),(.579,.701,1),34,(2.987,1.003),(-1.216,-2.591,2.812))
light('Dock lamp',(-2.619,-3.269,4.431),(1,.45,.229),122,(1.162,.824),(-1.413,-2.64,2.81)).visible_glossy=False
light('Hull bounce',(.19,7.01,2.955),(.436,.594,1),376,(5.3,1.764),(3.623,16.722,1.237)).visible_glossy=False
group('02 | Across the harbour')
back=plate('Bonded warehouses',assets/'plates/Bonded.png',231,344,-.253,582/809,1.076)
t=back.data.materials[0].node_tree
e=t.nodes.get('Emission')
c=e.inputs[0].links[0].from_socket
sq=vec(t,'MULTIPLY',c,c)
c=vec(t,'ADD',vec(t,'SCALE',c,.648),vec(t,'SCALE',vec(t,'MULTIPLY',sq,sq),5.68))
connect(t,e.inputs[0],vec(t,'MULTIPLY',c,(.917,1.065,1.116)))
water(launch())
group('03 | The Plough')
barge=lighter()
group('04 | Timber and dressed stone')
stone=textured('Harbour coping','old_sandstone_02',2.159,(.39,.368,.322),.514,.02,.018,.374)
brick=textured('Masonry','large_sandstone_blocks_01',3.281,(.283,.281,.276),.607,.071,.021,.331)
granite=textured('Quay cobbles','cobblestone_floor_09',2.697,(.397,.393,.377),.407,0,.032,.562)
box('Stone wall',(-12.795,14.241,.681),(23.989,40.132,2.771),brick,.068)
box('Quay',(-13.157,14.241,2.151),(23.728,40.132,.394),granite,.012)
for surface in paving(632,11.84,-5.793,34.298,quay=True):
    surface.location+=Vector((-7.242,0,2.392))
for i in range(36):
    y=-5.246+1.114*i
    box('Coping stone',(-1.023,y,2.222),(.628,1.107,.336),stone,.022)
for y in np.arange(-3.293,33.82,3.611):
    x=-.498
    cylinder('Pile',(x,y,.916),.226,3.594,wood,n=12,lip=.032)
    for h in (.291,1.926,2.349,2.577):
        cylinder('Band',(x,y,h),.238,.092,rust,n=12,lip=.013)
    cylinder('Stud',(x+.238,y,2.375),.042,.091,iron,n=6,rot=(0,pi/2,0))
    box('Fender',(-.58,y+1.764,1.827),(.198,3.631,.241),wood,.019)
for y in (-2.64,6.406,12.834,24.613,33.151):
    post=obj('Bitt',p=(-1.443,y,2.389))
    box('Sole',ZERO,(.606,.667,.092),iron,.028,post)
    revolve('Cast bollard',ZERO,[(.217,0),(.221,.102),(.178,.143),(.157,.227),(.145,.491),(.182,.522),(.218,.538),
        (.226,.631),(.199,.692),(.149,.711),(0,.719)],iron,post,64)
    for s in (-1,1):
        for k in (-1,1):cylinder('Nut',(.233*s,.261*k,.073),.041,.091,steel,post,6,lip=.005)
    if y<0:
        wet=random.Random(413)
        drops=[]
        for i in range(467):
            a=wet.random()*tau
            r=.223*sqrt(wet.random())
            dz=np.interp(r,[0,.149,.199,.226],[.719,.711,.692,.631])
            d=wet.uniform(.0012,.0058)
            drops.append(((r*cos(a),r*sin(a),dz+.00042),(d,d,.69*d)))
        beads('Rain clinging to the bollard',drops).parent=post
    for j in range(3):
        phi=tau*j/3
        helix=[]
        turns=np.linspace(0,tau*3.84,417)
        for a in turns:
            h=.142+.0136*a
            tight=np.interp(h,[.142,.227,.491],[.219,.199,.188])
            r=(tight if y<0 else .209)+.021*cos(7.61*a+phi)
            helix.append((r*cos(a),r*sin(a),h+.021*sin(7.61*a+phi)))
        rod('Heavy rope',helix,.023,cord,post)
        if y<0:
            # Counter-twisted yarns on the leading bollard, following each strand's local tangent.
            if not j:
                yarn=[]
                for color in ('75593c','69503a','83694a','785f43'):
                    mat=plain('Wet hemp',color,.631,0,.08)
                    sh=shader(mat)
                    sh.inputs['Sheen Weight'].default_value=.117
                    tree=mat.node_tree
                    wetness=noise(tree,coord(tree),10.6,4,.675,.243)
                    connect(tree,sh.inputs['Base Color'],vec(tree,'SCALE',linear(color),bias(tree,wetness,1.05,.192)))
                    connect(tree,sh.inputs['Roughness'],bias(tree,wetness,.48,.316))
                    grain=noise(tree,coord(tree),723,2,.614)
                    connect(tree,sh.inputs['Normal'],node(tree,'Bump',Height=grain,Distance=.00085,Strength=.64).outputs[0])
                    yarn.append(mat)
            fray=random.Random(j*261)
            a=np.linspace(0,turns[-1],1249)
            spine=np.array([np.interp(a,turns,v) for v in np.array(helix).T]).T
            tangent=np.gradient(spine,axis=0)
            tangent/=np.linalg.norm(tangent,axis=1)[:,None]
            across=np.cross(tangent,(0,0,1))
            across/=np.linalg.norm(across,axis=1)[:,None]
            normal=np.cross(tangent,across)
            for k in range(30):
                phase=tau*k/30-11.2*a+.071*np.sin(5.12*a+.288*k)
                rad=.02191+.00067*np.cos(9.8*a+k)+.00049*np.sin(46.4*a+2.1*k)+fray.uniform(-.00038,.00038)
                twist=(rad*np.cos(phase))[:,None]*across+(rad*np.sin(phase))[:,None]*normal
                thread=rod('Spun yarn',spine+twist,fray.uniform(.00226,.00268),fray.choice(yarn),post)
                thread.data.bevel_resolution=0
            fibres=rod('Loose hemp',[ZERO]*3,.00051,yarn[2],post)
            for u in range(242):
                i=fray.randrange(410)
                a=Vector(helix[i])
                b=Vector(helix[i+2])
                side=Vector((a.x,a.y,fray.uniform(-.181,.176))).normalized()
                end=a.lerp(b,fray.uniform(.211,.83))+side*fray.uniform(.022,.032)
                if u:
                    sp=fibres.data.splines.new('POLY')
                    sp.points.add(2)
                else:sp=fibres.data.splines[0]
                for pt,v in zip(sp.points,[a+side*.02,end,end+(b-a)*.284+Vector((0,0,fray.uniform(-.014,.019)))]):
                    pt.co=(*v,1)
for block in (10.781,18.236,27.677):
    for i in range(3):
        for j in range(4):
            x=-10.348-1.749*i+U(-.061,.061)
            y=block+1.428*j+U(-.054,.054)
            c=seed.randint(0,3)
            for h in range(c):
                chest(None,(x,y,2.916+h*1.043),U(-.077,.077),'TEA' if not j else '')
group('05 | The steam crane')
hook=crane()
group('06 | Longshoremen')
walker('Warehouseman',(-8.313,12.933,2.393),1.61,1.026,.418,height=1.702,hat='cap',coat='342d26',work=True,gait='07_04',load=True)
walker('To the hold',(-3.787,10.947,2.392),1.382,.91,.336,hat='cap',coat='312d2a',trim='51281e',work=True,glance=-.675,offer='watch',gait='35_01')
walker('The ganger',(-1.993,18.582,2.392),-.047,0,.228,hat='cap',coat='443228',work=True,stoop=.038,glance=-.452,offer='signal')
walker('Waybills',(-5.532,14.336,2.392),.839,0,.527,hat='bowler',coat='282b2c',load=True,glance=-.462)
guide=walker('Tag line',(-1.934,-5.671,1.247),1.149,0,.295,coat='56412d',trim='302721',hat='cap',work=True,glance=-.341,offer='line')
guide.parent=barge
hand=walker('Bargeman',(.274,2.845,1.247),-2.033,.684,.721,height=1.796,coat='25302f',hat='cap',work=True,glance=-.286,gait='07_04',offer='watch')
hand.parent=barge
m,t,o=material('Channel fog')
haze(t,o,.00512,(.516,.536,.671),.24)
box('Tussock air',(0,53.661,5.314),(123.2,59.698,12.124),m)

# The two shore lines and the running end paid out by the bargeman.
bow=rod('Bow line',[ZERO]*13,.041,cord)
stern=rod('After spring',[ZERO]*13,.035,cord)
tag=rod('Tag line',[ZERO]*16,.016,cord)
right,left=[p for p in guide.children_recursive if p.name.partition('.')[0]=='Hand']
for f in shutter_frames():
    S.frame_set(f)
    # Line hanging below the straight chord.
    a=hook.matrix_world@Vector((-.723,.935,-2.504))
    b=left.matrix_world@Vector((.01,0,-.066))
    c=right.matrix_world@Vector((.01,0,-.066))
    path=[a.lerp(b,i/12)-Vector((0,0,.087*sin(i*pi/12))) for i in range(13)]
    path.extend((c,c+Vector((.016,-.101,-.291)),barge.matrix_world@Vector((-1.529,-5.917,1.277))))
    for pt,v in zip(tag.data.splines[0].points,path):key(pt,'co',(*v,1),f)
    for line,y,anchor in [(bow,12.834,(-.873,-9.149,1.926)),(stern,24.613,(-2.53,2.537,1.609))]:
        p=Vector((-1.316,y-.129,2.836))
        q=barge.matrix_world@Vector(anchor)
        for j,pt in enumerate(line.data.splines[0].points):
            v=p.lerp(q,j/12)
            v.z-=.134*sin(j*pi/12)
            key(pt,'co',(*v,1),f)

group('07 | Riverbirds')
from rook import build_rook,beat
for i,(x,y,h,r) in enumerate([(62,86,14.974,1.169),(65.81,87.57,14.311,1.036),(79.218,96.846,18.884,.943),(84.02,92.818,16.424,1.094)]):
    bird,wings=build_rook(i,r)
    for f in shutter_frames():
        t=(f-1)/24
        phase=t*(18.39+i*.398)+1.731*i
        roll=.629*sin(.791*t+i*1.187)
        key(bird,'location',(x-7.929*t,y+6.145*sin(.834*t+i),h-.793*t+.817*sin(1.298*t+i)-.061*sin(phase-.216)),f)
        key(bird,'rotation_euler',(roll,.069+.103*cos(t*1.298+i),pi-.571*cos(.834*t+i)),f)
        beat(wings,f,phase,.478+.431*cos(2.492*t+i*1.977))
