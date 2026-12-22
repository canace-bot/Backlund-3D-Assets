"""A private carriage on the rain-slick road outside the Exchange. +X forward."""
from stage import *
from minsk import metal,glass
from horse import hitch,shoeing
from people import walker
from drops import spray
from mathutils.bvhtree import BVHTree
import json

def travel(t):
    return 3.11111111*(t+.020*sin(1.86*t)+.024*sin(.783*t))

def passing(start):
    group('04 | One horse and its traces')
    coach=obj('Brougham')
    origin=Vector(start)
    for f in shutter_frames():key(coach,'location',origin+Vector((travel((f-1)/24),0,0)),f)
    brass=metal('Tarnished brass','bd9054',.239,.813)
    steel=metal('Damp iron','454445',.307,.882)
    black=metal('Lacquered wrought iron','181b1e',.219,.582)
    leather=textured('Waxed hide','brown_leather',.584,(.147,.113,.094),.436,.018,.003,.239)
    saddle=textured('Straps','brown_leather',.48,(.346,.24,.132),.426,0,.004,.078)
    wood=textured('Oiled spokes','dark_wood',.619,(.521,.253,.174),.364,0,.002,.483)
    lacquer=plain('Claret coach panels','3e1714',.293,.276,.614)
    varnish=plain('Hand lining','d2a055',.282,.771,.291)
    front=(pi/2,0,0)
    bits=hitch(coach,travel,saddle,brass,steel)
    cylinder('Mouthpiece',(0,-1.224,1.666),.009,.177,steel,bits[0].parent,20,(0,pi/2,0))
    for s in (-1,1):
        # Traces lead to the splinter bar. The bent shafts taper towards the shoulder.
        rod('Shaft',[(-2.258,.562*s,.631),(-1.669,.509*s,.804),(-1.312,.473*s,.926),
             (-.897,.449*s,1.035),(-.238,.429*s,1.141),(.448,.419*s,1.164)],.034,wood,coach)
        rod('Trace',[(.626,.391*s,1.136),(-1.817,.683*s,.588)],.024,leather,coach)
        for x,z in [(-.733,1.061),(-.136,1.142),(.334,1.161)]:
            cylinder('Band',(x,.429*s,z),.038,.041,brass,coach,32,(0,1.44,0))
        rod('Tug',[(-.109,.319*s,1.471),(-.123,.455*s,1.153),(-.112,.431*s,1.086),(-.158,.264*s,.977)],.026,leather,coach)
        rod('Check strap',[(-.628,.367*s,1.293),(-.387,.457*s,1.096),(-.426,.354*s,1.029)],.017,saddle,coach)

    group('05 | Four sprung wheels')
    setts=D.objects['Crowns and joints'].data
    road=BVHTree.FromPolygons([v.co for v in setts.vertices],[p.vertices[:] for p in setts.polygons])
    def contact(x,y,radius):
        peaks=[-.008]
        for dx in np.linspace(-.122,.122,13):
            for dy in (-.016,.016):
                loc=origin+Vector((x+dx,y+dy,.106))
                floor=road.ray_cast(loc,(0,0,-1),.221)[0]
                if floor:peaks.append(floor.z-dx*dx/(2*radius))
        return max(peaks)

    shoe=np.array(json.loads((root/'checks'/'hoof_reference.json').read_text())['Trot'])
    strikes=shoeing(D.objects['Armature'],travel,contact,shoe)
    cabin=obj('Coach box',parent=coach)
    heights={}
    rng=random.Random(486)
    U=rng.uniform
    spray_row=[]
    for x,r,number in [(-2.213,.513,12),(-4.181,.673,14)]:
        cylinder('Axle',(x,0,r),.054,1.873,steel,coach,36,front,.007)
        for s in (-1,1):
            y=s*.881
            wheel=obj('Wheel',parent=coach)
            datum=obj('Dish',parent=wheel)
            datum.rotation_euler=front
            revolve('Tyre',ZERO,[(r-.029,-.029),(r-.002,-.029),(r,-.023),(r,.024),(r-.003,.029),(r-.027,.029),(r-.029,-.029)],steel,datum,116)
            revolve('Felloe',ZERO,[(r-.071,-.023),(r-.062,-.027),(r-.021,-.025),(r-.021,.025),
                                  (r-.061,.027),(r-.071,.023),(r-.071,-.023)],wood,datum,116)
            for side in (-1,1):
                rod('Rim coach line',[((r-.056)*cos(a),(r-.056)*sin(a),.027*side) for a in np.linspace(0,tau,112)],.0024,varnish,datum,True)
            for j in range(number):
                spoke=obj('Spoke',parent=datum)
                spoke.rotation_euler.z=tau*j/number
                length=r-.091
                revolve('Ash',(.034,0,-s*.034),[(.024,0),(.028,.045),(.023,length*.341),(.016,length*.824),(.018,length)],wood,spoke,14,(0,pi/2-s*.071,0)).scale.y=.791
                cylinder('Rivet',(r-.041,0,0),.009,.059,steel,spoke,14)
            revolve('Nave',ZERO,[(0,-.153),(.057,-.153),(.08,-.119),(.101,-.053),(.101,.064),(.077,.13),(.052,.156),(0,.156)],wood,datum,48)
            for k in (-1,1):cylinder('Boss band',(0,0,.083*k),.097,.039,black,datum,48,lip=.006)
            cylinder('Oil cap',(0,0,-s*.148),.068,.081,brass,datum,24,lip=.011)
            cylinder('Octagonal nut',(0,0,-s*.194),.042,.035,steel,datum,8,lip=.005)
            for k in range(3):
                span=.491-k*.059
                for q in (-1,1):
                    rod('Leaf spring',[(x+span*u,.571*s,r+.123+q*(.108*(1-u*u)-k*.011)) for u in np.linspace(-1,1,29)],.0124,black,coach)
            box('Axle strap',(x,.572*s,r+.066),(.11,.127,.17),steel,.009,coach)
            samples=[]
            for f in shutter_frames():
                t=(f-1)/24
                d=travel(t)
                floor=contact(d+x,y,r)
                samples.append(floor)
                key(wheel,'location',(x,y,r+floor),f)
                key(wheel,'rotation_euler',(0,d/r+.371*s,0),f)
                for k in range(9 if floor<-.003 else 3):
                    sec=t+U(-.019,.019)
                    v=U(.114,1.29)
                    spray_row.append((origin.x+x+travel(sec)+U(-.096,.068),origin.y+y,.004,
                        U(-.387,.936),s*U(.08,.967),v,sec,2*v/9.81,U(.0019,.0067)))
            heights[x,s]=np.array(samples)
    # Approximate the two leaf springs as a damped response with a small delay.
    a,b,c,d=[np.convolve(h,[.06,.169,.271,.23,.149,.091,.03],mode='same') for h in heights.values()]
    for i,f in enumerate(shutter_frames()):
        t=(f-1)/24
        pitch=(c[i]+d[i]-a[i]-b[i])*.254+.0026*sin(17.42*t+.819)
        roll=(b[i]+d[i]-a[i]-c[i])*.279+.0039*sin(3.15*t+.17)
        heave=(a[i]+b[i]+c[i]+d[i])*.25+.0034*cos(17.34*t)
        key(cabin,'location',(0,0,heave-3.181*pitch),f)
        key(cabin,'rotation_euler',(roll,pitch,0),f)

    group('06 | Claret and coach gold')
    def panel(name,edge,y,w,mat,r=.009):
        n=len(edge)
        verts=[(x,y+offset,z) for offset in (-w/2,w/2) for x,z in edge]
        faces=[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)]
        faces+=[tuple(range(n)),tuple(reversed(range(n,n*2)))]
        return bevel(mesh(name,verts,faces,mat,cabin),r)
    pane=glass()
    t=pane.node_tree
    # Thin carriage windows. Reduce the two reflections from each pane.
    t.nodes.get('Bump').inputs['Distance'].default_value=.00115
    mixglass=next(n for n in t.nodes if n.type=='MIX_SHADER')
    fresnel=next(n for n in t.nodes if n.type=='FRESNEL').outputs[0]
    connect(t,mixglass.inputs[0],bias(t,fresnel,.654,.019,True))
    cloth=textured('Upholstery','quatrefoil_jacquard_fabric',.517,(.352,.094,.058),.685,0,.002)
    # Wheel arches and the low kink at the door divide the body panels.
    belt=[(-4.52,1.476),(-4.467,1.244),(-4.353,1.094),(-4.099,.984),(-3.802,.882),(-3.733,.809),
          (-3.683,.74),(-3.59,.681),(-3.186,.681),(-3.102,.728),(-3.043,.916),(-2.702,1.042),(-2.593,1.476)]
    roof=[(-4.676,2.149),(-4.262,2.213),(-3.801,2.251),(-3.261,2.261),(-2.792,2.229),(-2.503,2.187)]
    panel('Crown',roof+[(x,z+.082+.025*sin((x+4.676)*1.445)) for x,z in reversed(roof)],0,1.459,black,.02)
    panel('Frame',[(-4.401,.948),(-3.928,.817),(-3.797,.688),(-3.714,.626),(-2.966,.626),(-2.79,.791),(-2.004,.815),(-1.722,.924),(-1.712,.976),(-2.722,.991),(-3.028,.814),(-3.708,.772),(-4.147,.968)],0,1.075,black)
    box('Rear wall',(-4.465,0,1.709),(.086,1.307,1.076),black,.026,cabin,(0,-.189,0))
    box('Apron',(-2.669,0,1.324),(.119,1.287,.657),black,.011,cabin,(0,.054,0))
    box('Rear cushion',(-4.064,0,1.101),(.612,1.273,.184),cloth,.069,cabin)
    box('Seat back',(-4.344,0,1.54),(.217,1.212,.762),cloth,.094,cabin,(0,-.146,0))
    box('Front light',(-2.603,0,1.819),(.014,1.271,.69),pane,.003,cabin,(0,.022,0))
    box('Floor',(-3.393,0,.684),(.801,1.306,.037),wood,.007,cabin)
    for s in (-1,1):
        y=.652*s
        panel('Boat panel',belt,y,.098,lacquer)
        rod('Beading',[(x,.714*s,z) for x,z in belt],.016,black,cabin)
        rod('Belt rail',[(-4.52,.705*s,1.466),(-2.594,.705*s,1.466)],.033,black,cabin)
        for z in (1.433,1.474):
            rod('Gold line',[(-4.504,.739*s,z),(-2.586,.739*s,z)],.0046,varnish,cabin)
        rod('Roof rail',[(x,.724*s,z) for x,z in roof],.031,leather,cabin)
        rod('Gold shoulder',[(x,.755*s,z+.016) for x,z in roof],.0045,brass,cabin)
        for x,bend,h in [(-4.476,-.133,2.16),(-3.863,-.026,2.263),(-3.016,.006,2.26),(-2.639,.05,2.179)]:
            panel('Window pillar',[(x-.052,1.438),(x+.048,1.438),(x+bend+.046,h),(x+bend-.052,h)],y,.101,black)
            rod('Window bead',[(x-.035,y+s*.053,1.457),(x+bend-.033,y+s*.053,h-.016)],.0046,brass,cabin)
        panel('Quarter light',[(-4.49,1.452),(-3.841,1.452),(-3.849,2.251),(-4.591,2.164)],y,.012,pane,.003)
        panel('Drop glass',[(-3.846,1.454),(-2.998,1.454),(-3.014,2.262),(-3.889,2.27)],y,.014,pane,.002)
        panel('Side light',[(-3.037,1.452),(-2.612,1.452),(-2.589,2.212),(-3.011,2.244)],y,.011,pane,.002)
        door=[(-3.822,1.398),(-3.792,.956),(-3.714,.829),(-3.636,.775),(-3.204,.775),(-3.142,.806),(-3.082,.934),(-3.052,1.398)]
        panel('Door inset',door,y+s*.043,.048,lacquer)
        for l,mat,r in [(1,black,.014),(.939,brass,.0047)]:
            rod('Door lining',[(-3.432+(x+3.432)*l,y+.077*s,1.093+(z-1.093)*l) for x,z in door],r,mat,cabin,True)
        for z in (.966,1.324):
            cylinder('Hinge',(-3.821,.726*s,z),.017,.101,brass,cabin,18)
        cylinder('Knob',(-3.145,.752*s,1.351),.027,.107,brass,cabin,28,front)
        box('Handle',(-3.196,.807*s,1.351),(.174,.036,.025),brass,.011,cabin)
        for j in range(7):
            a=tau*j/7
            cylinder('Star',(-3.438+.061*cos(a),.736*s,1.119+.068*sin(a)),.011,.009,brass,cabin,8,front)
        rod('Cypher',[(-3.429+.092*sin(2*a),.737*s,1.119+.103*cos(a)) for a in np.linspace(0,tau,55)],.004,brass,cabin,True)
        for x in (-3.442,-3.136):
            rod('Step hanger',[(x,.529*s,.692),(x,.634*s,.434),(x,.949*s,.405)],.023,black,cabin)
        box('Step',(-3.259,.813*s,.44),(.459,.423,.043),wood,.012,cabin)
        for y0 in np.arange(.657,1.025,.048):
            box('Tread',(-3.269,y0*s,.469),(.419,.016,.012),steel,.004,cabin)
        for x,r in [(-4.181,.783),(-2.213,.612)]:
            a0=.431 if x<-3 else .288
            a1=pi-.298 if x<-3 else pi-.761
            z0=r-.114
            v=[(x+r*cos(a),b*s,z0+r*sin(a)) for a in np.linspace(a0,a1,47) for b in (.748,.998)]
            blade=mesh('Mudguard',v,grid(2,47),black,cabin,smooth=True)
            blade.modifiers.new('Iron thickness','SOLIDIFY').thickness=.013
            rod('Bead',v[1::2],.0086,brass,cabin)
            for a in (a0+.139,a1-.14):
                rod('Stay',[(x,.681*s,z0),(x+r*cos(a),.782*s,z0+r*sin(a))],.014,black,cabin)

    box('Box seat support',(-2.335,0,1.255),(.506,1.183,.539),black,.061,cabin)
    box('Seat cushion',(-2.295,0,1.478),(.558,1.226,.177),leather,.06,cabin)
    box('Foot board',(-1.735,0,1.026),(.511,1.194,.046),wood,.012,cabin)
    box('Dash',(-1.512,0,1.303),(.056,1.259,.552),black,.023,cabin,(0,-.081,0))
    rod('Dash bow',[(-1.54,.633*s,1.573) for s in (-1,1)],.021,leather,cabin)
    emitter=glow('Oil flame',(1,.429,.152),12.749)
    for s in (-1,1):
        y=s*.784
        rod('Lamp brass',[(-2.611,.512*s,1.379),(-2.556,y,1.397),(-2.556,y,1.657)],.026,black,cabin)
        for z in (1.597,1.856):
            box('Coach lamp mount',(-2.556,y,z),(.2,.2,.043),brass,.008,cabin)
        box('Lamp light',(-2.556,y,1.723),(.144,.144,.248),emitter,.012,cabin)
        for u in (-1,1):
            for v in (-1,1):
                cylinder('Glazing bar',(-2.556+.076*u,y+.076*v,1.719),.011,.254,black,cabin,14)
        revolve('Lamp roof',(-2.556,y,1.877),[(.147,0),(.116,.053),(.056,.079),(.043,.117),(.061,.128),(.038,.14),(0,.146)],black,cabin,28)
        light('Coach candle',(-2.527,y+.129*s,1.712),(1,.443,.183),3.81,.142,parent=cabin)
    driver=walker('Cabman',(-2.295,0,1.658),0,0,.335,seat='box',coat='252427',trim='39302c',hat='tall',glance=.191,stoop=.146)
    driver.parent=cabin
    traveller=walker('Passenger',(-4.021,-.24,1.276),0,0,.931,seat='cab',coat='392a22',trim='201d1e',hat='bowler',glance=-.451,height=1.683)
    traveller.parent=cabin

    hands=sorted([o for o in driver.children_recursive if o.name.partition('.')[0]=='Hand'],key=lambda o:o.name)
    reins=[rod('Rein',[ZERO]*17,.0095,leather,coach) for _ in bits]
    # In the carriage coordinate system a flexible rein runs from the bit to the closed fingers.
    for f in shutter_frames():
        S.frame_set(f)
        inv=coach.matrix_world.inverted()
        for s,bit,hand,line in zip((-1,1),bits,hands,reins):
            p=inv@bit.matrix_world.translation
            q=inv@hand.matrix_world@Vector((0,-.016*s,-.076))
            for u,point in zip(np.linspace(0,1,17),line.data.splines[0].points):
                v=p.lerp(q,u)
                v.y+=s*.238*sin(pi*u)**.819
                v.z-=sin(pi*u)*(.087+.021*sin(1.32*f-u*6.4))
                key(point,'co',(*v,1),f)

    # Record and splash each actual strike of the animated horseshoes.
    impacts=[]
    for t,j,dx,dy in strikes:
        x=origin.x+dx
        y=origin.y+dy
        impacts.append([round(t,5),int(j),round(x,5),round(y,5)])
        for k in range(49):
            a=U(0,tau)
            v=U(.319,1.881)
            l=U(.098,1.049)
            spray_row.append((x+.06*cos(a),y+.06*sin(a),.006,l*cos(a)-.45,l*sin(a),v,t+U(0,.021),2*v/9.81,U(.0018,.0075)))
    (root/'checks'/'K_hooves.json').write_text(json.dumps(impacts,indent=1))
    beads=plain('Road spray','635f57',.109,.591,.651)
    spray('Splashed water',None,spray_row,beads)
