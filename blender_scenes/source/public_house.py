"""Iron Gate Street. Architectural relief, glass, lead, and inward-opening pub door."""
from stage import *
from minsk import metal,glass
from people import walker
from weather import beads

unit=.00662
front=13.551
def X(x):return (x-971)*unit
def Z(y):return (690-y)*unit
black=metal('Lampblack','20211f',.462,.49)
bronze=metal('Buffed brass','ad7937',.321,.728)
oak=textured('Tar varnish','dark_wood',1.118,(.207,.191,.159),.397,.051,.007,.329)
board=textured('Oak counter','wood_table_worn',1.653,(.427,.313,.211),.434,0,.006,.261)
flame=glow('Paraffin mantle',(1,.411,.108),6.142)
lit=(1,.41,.13)
def tavern():
    group('02 | Iron Gate Street · the Bravehearts Bar')
    m,t,out=material('Iron Gate Street · coloured plaster and glass')
    x,y,z=node(t,'SeparateXYZ',Vector=node(t,'NewGeometry').outputs['Position']).outputs
    uv=xyz(t,bias(t,x,1/(unit*1942),.5),bias(t,z,1/(unit*809),1-690/809),0)
    img=node(t,'TexImage',Vector=uv)
    img.image=D.images.load(str(assets/'plates/IronGate.png'))
    img.extension='EXTEND'
    base=img.outputs['Color']
    sq=vec(t,'MULTIPLY',base,base)
    emission=vec(t,'ADD',vec(t,'MULTIPLY',base,(1.067,1.21,1.413)),vec(t,'SCALE',vec(t,'MULTIPLY',sq,sq),6.43))
    shader=node(t,'BsdfPrincipled',Base_Color=base,Roughness=.51,Metallic=.074,Specular_IOR_Level=.246,Emission_Color=emission,Emission_Strength=.887)
    grime=noise(t,coord(t),24,5,.677)
    connect(t,shader.inputs['Normal'],node(t,'Bump',Height=add(t,base,mul(t,grime,.227)),Distance=.008,Strength=.882).outputs[0])
    connect(t,out.inputs[0],shader.outputs[0])
    m.cycles.emission_sampling='NONE'
    # Set out the recess of each bay and return, with a physical opening between the barley twists.
    profile=[(0,.057),(191,.057),(196,-.024),(278,-.024),(288,-.173),(307,-.194),(368,-.194),(385,-.133),
             (401,.007),(935,.007),(945,-.134),(1004,-.129),(1017,.072),(1017,.273),(1209,.273),(1209,.082),(1221,-.117),
             (1281,-.128),(1303,.007),(1586,.007),(1602,-.138),(1618,-.189),(1681,-.189),(1702,-.082),
             (1719,.016),(1798,.016),(1812,.391),(1942,.391)]
    for i,((a,d),(b,e)) in enumerate(zip(profile,profile[1:])):
        h=299 if a==1017 and b==1209 else 696
        points=[(X(x),front+y,Z(z)) for x,y,z in [(a,d,h),(b,e,h),(b,e,0),(a,d,0)]]
        mesh('Entrance reveal' if h==299 else 'Shop bay',points,[(0,1,2,3)],m)
    def rail(name,a,b,top,bottom,depth,thickness):
        return box(name,(X((a+b)/2),front+depth,Z((top+bottom)/2)),((b-a)*unit,thickness,(bottom-top)*unit),m,.004)
    for x in (224,1774):
        cylinder('Drainpipe',(X(x),front-.079,2.261),.082,4.638,black,n=32)
        for k in (1.552,2.562,4.047):
            cylinder('Socket',(X(x),front-.079,k),.097,.168,black,n=28,lip=.017)
            box('Wall bracket',(X(x),front-.069,k),(.262,.096,.064),black,.014)
    for a,b in ((386,946),(1291,1594)):
        for y,w,r in ((546,15,.077),(536,10,.117),(660,13,.081),(684,11,.139)):
            rail('Glazed tile sill',a,b,y-w/2,y+w/2,-r/2,r+.037)
    for mid in (338,974,1259,1652):
        width=55 if mid in (338,1652) else 39
        for y,w in ((224,1.07),(249,.94),(508,.862),(532,1.034),(642,.942),(661,1.077),(684,1.04)):
            rail('Column moulding',mid-width*w,mid+width*w,y-4,y+5,-.186,.156)
        if width==39:
            for d in range(4):
                line=[]
                for k in range(121):
                    a=tau*d/4+k*.103
                    line.append((X(mid)+.096*cos(a),front-.071+.096*sin(a),Z(257+2.091*k)))
                rod('Barley sugar',line,.063,m)
    rail('Sign',397,1595,93,198,-.121,.229)
    for z,w,d in [(54,12,.332),(85,16,.307),(197,7,.279),(210,6,.232)]:
        rail('Drip rail',285,1709,z-w/2,z+w/2,-d/2,d)
    gilt=metal('Water gilding','d8ac58',.379,.793)
    b=gilt.node_tree.nodes.get('Principled BSDF')
    connect(gilt.node_tree,b.inputs['Emission Color'],(.382,.182,.052))
    b.inputs['Emission Strength'].default_value=.242
    text=lettering('Fascia','BRAVEHEARTS   BAR',(X(995),front-.268,Z(143)),.506,gilt,font='GARABD.TTF',depth=.009)
    text.data.space_character=1.304
    for pos in (503,1489):
        x=X(pos)
        z=Z(143)
        for j in (-1,1):
            line=[(x+j*.253*(1-sin(a))-.086*j,front-.268,z+.064*sin(2*a)) for a in np.linspace(0,pi,45)]
            rod('Sign scroll',line,.0078,gilt)
        cylinder('Button',(x,front-.277,z),.041,.02,gilt,n=8,rot=(pi/2,0,0))
    light('Bounced from signs',(X(998),front-1.27,3.199),(1,.646,.309),48,(6.721,.324),(X(995),front,3.72)).visible_glossy=False
    glazing=glass()
    rng=random.Random(694)
    drops=[]
    for a,b,lines in [(409,931,[476,542,608,669,731,789,857]),(1317,1576,[1386,1442,1510])]:
        box('Blown glass',(X((a+b)/2),front-.001,Z(369)),((b-a)*unit,.007,1.946),glazing)
        for x in lines:rail('Mullion',x-2.61,x+2.61,216,524,-.041,.089)
        for y in (281,357,437,520):rail('Transom',a,b,y-2.162,y+2.162,-.048,.102)
        for _ in range(1634):
            x=X(rng.uniform(a,b))
            z=Z(rng.uniform(217,518))
            r=rng.uniform(.00091,.0063)
            drops.append(((x,front-.0051,z),(r,r*.831,r*rng.uniform(.963,1.821))))
    beads('On the windowpanes',drops)
    for x,width in [(523,.694),(632,.754),(821,.805),(1362,.539),(1448,.676)]:
        l=light('Alehouse lamp',(X(x),front-.113,Z(418)),lit,62,(width,1.216),(X(x),10.632,.511))
        l.data.specular_factor=.178
        for f in range(-5,S.frame_end+7,3):key(l.data,'energy',65.5+1.385*sin(.772*f+x)+1.228*cos(.315*f+x),f)
    # Panelled oak with a delayed, weighted closer.
    hinge=obj('Self-closing door',p=(X(1017),front+.214,.007))
    w=X(1209)-X(1017)
    h=Z(299)-.009
    box('Oak door',(w/2,0,h/2),(w,.114,h),oak,.01,hinge)
    for s in (-1,1):
        for x in (w*.26,w*.74):
            for y1,y2 in ((320,370),(389,505),(542,639)):
                z=Z((y1+y2)/2)
                r=(y2-y1)*unit/2
                box('Fielded panel',(x,.062*s,z),(.412,.027,2*r),oak,.011,hinge)
                for k in (-1,1):
                    box('Bead',(x+k*.211,.079*s,z),(.025,.03,2*r+.018),black,.007,hinge)
                    box('Bead',(x,.079*s,z+r*k),(.449,.03,.028),black,.007,hinge)
        cylinder('Escutcheon',(w-.12,.066*s,1.115),.057,.027,bronze,hinge,32,(pi/2,0,0))
        cylinder('Neck',(w-.12,.104*s,1.115),.024,.081,bronze,hinge,24,(pi/2,0,0))
        cylinder('Knob',(w-.12,.153*s,1.115),.043,.051,bronze,hinge,32,(pi/2,0,0),lip=.022)
        box('Kick plate',(w/2,.062*s,.133),(w-.1,.015,.173),bronze,.009,hinge)
    for z in (.218,1.137,2.348):cylinder('Hinge',(-.007,.049,z),.029,.176,bronze,hinge,24)
    for x in (X(1017),X(1209)):
        box('Reveal',(x,front+.228,h/2),(.062,.337,h),oak,.014)
    lightspill=light('Door spill',(X(1115),front+.038,2.329),lit,74,(.946,.393),(X(1115),9,.18))
    lightspill.data.specular_factor=.078
    for f in shutter_frames():
        u=(f-1)/24
        q=min(1,max(0,(u-4.755)/1.346))
        angle=1.556-.026*sin(1.341*u)-.009*cos(1.012*u)
        swing=angle*(1-q*q*(2.71-1.71*q))
        bounce=max(0,u-6.101)
        key(hinge,'rotation_euler',(0,0,swing+.032*sin(bounce*31)*exp(-13*bounce)),f)
        key(lightspill.data,'energy',83*(1-q*q),f)

    group('03 | Beyond the threshold')
    box('Lintel',(X(1113),front+.214,h+.069),(w+.24,.501,.145),oak,.012)
    box('Threshold',(.953,13.794,-.029),(1.331,.311,.068),board,.009)
    box('Saloon floor',(0,17.713,-.084),(15.221,8.079,.168),board)
    box('Ceiling',(0,17.713,3.438),(15.221,8.079,.172),oak)
    wall=textured('Nicotine','white_plaster_rough_02',1.486,(.516,.291,.108),.83,0,.007)
    box('Saloon',(0,19.883,1.588),(13.246,.199,3.757),wall)
    for x in (-1.693,.914,3.468):
        box('Standard',(x,19.697,1.689),(.156,.193,3.611),oak,.012)
    box('Counter',(1.313,18.343,.531),(7.152,.444,1.113),oak,.032)
    box('Table',(1.313,18.332,1.101),(7.289,.698,.067),board,.013)
    for j in range(4):
        z=1.054+j*.498
        box('Shelf',(1.093,19.564,z),(7.298,.419,.067),board,.012)
        for i in range(27):
            x=-1.536+i*.174+rng.uniform(-.031,.031)
            r=rng.uniform(.032,.062)
            revolve('Bottle',(x,19.486,z+.034),[(0,0),(r,0),(r,3.218*r),(.017,4.389*r),(.016,5.376*r),(0,5.429*r)],black,None,14)
            if i%4:cylinder('Glass label',(x,19.486,z+.034+1.663*r),r+.002,1.438*r,board,n=14)
    for x in (-.529,1.768,3.042):
        cylinder('Cord',(x,18.319,3.012),.007,.792,black,n=12)
        revolve('Shade',(x,18.319,2.539),[(.231,-.071),(.213,-.031),(.043,.158),(.046,.216)],bronze)
        cylinder('Mantle',(x,18.319,2.404),.084,.253,flame,n=24,lip=.043)
        light('Beer hall',(x,18.301,2.328),lit,69,.178)
    light('Room behind',(.291,18.611,2.194),(1,.383,.106),111,(1.817,1.154),(.811,15.443,1.)).visible_glossy=False
    for x,y,a in ((.111,16.748,.937),(2.423,17.358,1.937),(3.221,17.379,2.213)):
        walker('Regular',(x,y,0),a,0,.736*x,coat='442b1f',hat='cap',work=True,glance=.718,stoop=.132)
    walker('Barman',(5.038,19.01,0),pi,1.135,.258,hat='bare',coat='574433',gait='07_04',load=True)
    for x in (-4.432,3.826):
        z=2.114
        for j in range(3):
            cylinder('Shade trim',(x,front-.495,z+.174*(j-1)),.136,.05,black,n=6,lip=.011)
        cylinder('Lantern',(x,front-.495,z),.111,.337,flame,n=6)
        for j in range(6):cylinder('Lead',(x+.122*cos(j*tau/6),front-.495+.122*sin(j*tau/6),z),.009,.344,black,n=10)
        rod('Bracket',[(x,front-.196,z+.392),(x,front-.495,z+.392),(x,front-.495,z+.19)],.021,black)
        light('Front lamps',(x,front-.643,z),lit,18,.149).visible_glossy=False
    door=walker('Door attendant',(1.992,13.034,.001),-2.455,0,.689,height=1.947,coat='221e24',trim='2f271e',hat='cap',work=True,stoop=.018,glance=-.546,offer='gate')
    door.scale.y*=1.136
    for piece in door.children_recursive:
        if piece.name.partition('.')[0] in ('Trousers','Turn-up'):
            piece.data.materials[0]=D.materials['Cloth 16141a']
    # A customer disappears behind the door. The closer takes hold after the coat has cleared the jamb.
    walker('Iron Gate customer',(.104,9.331,.001),1.372,1.122,.316,height=1.692,coat='252524',trim='32231d',hat='bowler',stoop=.052,glance=-.448,gait='07_01',offer='overcoat')
    walker('Newsboy',(-2.398,10.097,.001),-.053,1.425,.842,height=1.708,coat='463e36',trim='312321',hat='cap',work=True,stoop=.102,gait='08_01',load=True,glance=.682)
    walker('On her way home',(2.087,5.171,.001),3.213,1.183,.561,height=1.685,coat='17161b',skirt='272431',hat='bonnet',umbrella='17151b',glance=.391,gait='07_04')
    walker('Hansom driver',(-4.193,12.907,.001),.287,0,.718,hat='cap',coat='37312d',work=True,glance=-.417,offer=True)
    walker('Tally clerk',(-3.291,13.063,.001),3.347,0,.318,hat='bowler',coat='2c2823',glance=.576)

def bracket(p):
    group('04 | The corner gas lamp')
    standard=obj('Gas lamp',p=p)
    for i in range(6):
        a=tau*i/6+.123
        cylinder('Corner',(cos(a)*.166,sin(a)*.166,.002),.009,.473,black,standard,16)
    for h,r,m,b in [(-.317,.055,bronze,.09),(-.28,.108,black,.043),(-.249,.194,black,.03),
            (-.224,.185,bronze,.028),(.226,.184,black,.038),(.239,.196,bronze,.017),
            (.26,.212,black,.04),(.398,.068,bronze,.03),(.452,.041,black,.186)]:
        cylinder('Rim',(0,0,h),r,b,m,standard,72,lip=.012)
    for h in (.318,.344,.361):
        cylinder('Vent',(0,0,h),.123-(h-.318),.013,black,standard,48)
    revolve('Cowl',ZERO,[(.227,.251),(.229,.266),(.11,.323),(.071,.361),(.036,.383)],black,standard)
    revolve('Gas tap',ZERO,[(.061,-.229),(.052,-.154),(.037,-.141),(.022,-.123),(.033,-.084)],bronze,standard)
    wick=glow('Lamplighter',(1,.381,.091),31.413)
    filament=revolve('Gas jet',ZERO,[(.009,-.095),(.039,-.074),(.036,-.027),(.013,.038),(.002,.08)],wick,standard)
    sheet=glass()
    cylinder('Chimney',ZERO,.156,.445,sheet,standard,64,lip=.008)
    drops=[]
    rng=random.Random(194)
    for j in range(574):
        a=rng.uniform(-pi,pi)
        r=rng.uniform(.00077,.00374)
        drops.append(((.156*cos(a),.156*sin(a),rng.uniform(-.218,.221)),(r,r,r*rng.uniform(1,2.508))))
    beads('On the street light',drops).parent=standard
    rod('Wrought iron',[(-.667,0,-2.247),(-.667,0,.86),(-.069,0,.86),(0,0,.799),(0,0,.456)],.033,black,standard)
    for s in (-1,1):
        rod('Forge curl',[(-.667+.448*cos(a),s*.021,.409+.45*sin(a)) for a in np.linspace(0,pi/2,24)],.017,black,standard)
    cylinder('Gas pipe',(-.667,0,-.674),.074,2.987,black,standard,32)
    l=light('Gas pressure',(.103,.119,-.009),lit,8.41,.121,parent=standard)
    l.visible_glossy=False
    for f in range(-5,S.frame_end+7,2):
        q=1+.046*sin(.72*f)+.033*sin(.351*f)+.025*cos(1.47*f)
        key(filament,'scale',(1,1,q),f)
        key(l.data,'energy',16.33*q,f)
