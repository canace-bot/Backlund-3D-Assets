"""A porter pushes the luggage cart away down the platform. Local +X is forward."""
from stage import *

def platform_porter(iron,brass,wood):
    group('18 | Left luggage')
    uniform=plain('Serge','20222a',.77)
    twill=plain('Overcoat','242b30',.69)
    boots=plain('Boots','211b18',.421,.08,.12)
    skin=plain('Complexion','804b33',.77)
    hide=textured('Leather trunk','brown_leather',.558,(.669,.399,.316),.442,.038,.003)
    canvas=plain('Corded canvas','6d614b',.819)
    cart=obj('Hand cart')
    cart.rotation_euler.z=pi-.396
    speed=1.107
    for f in (1,S.frame_end):
        d=speed*(f-1)/24
        key(cart,'location',(-21.041-d*cos(.396),-5.92+d*sin(.396),.29),f)
    for x in (.812,1.772):
        cylinder('Axle',(x,0,.16),.026,.873,iron,cart,12,(pi/2,0,0))
        for s in (-1,1):
            wheel=obj('Truck wheel',p=(x,.392*s,.16),parent=cart)
            revolve('Iron tyre',ZERO,[(.14,-.023),(.16,-.022),(.16,.022),(.14,.023),(.14,-.023)],iron,wheel,24,(pi/2,0,0))
            for i in range(5):box('Spoke',ZERO,(.017,.021,.304),wood,parent=wheel,rot=(0,pi*i/5,0))
            cylinder('Linchpin',ZERO,.046,.084,brass,wheel,12,(pi/2,0,0))
            for f in (1,S.frame_end):key(wheel,'rotation_euler',(0,speed*(f-1)/(.16*24),0),f)
    box('Platform',(1.292,0,.368),(1.485,.894,.099),wood,.018,cart)
    for s in (-1,1):
        rod('Rail',[(.587,s*.398,1.049),(.635,s*.398,.347),(1.976,s*.398,.347),(1.976,s*.398,.483)],.032,iron,cart)
        rod('Stay',[(.612,s*.398,.86),(.9,s*.398,.354)],.021,iron,cart)
    rod('Handle',[(.587,-.433,1.049),(.587,.433,1.049)],.029,wood,cart)
    for x,z,l,w,h,mat in [(1.226,.658,1.092,.768,.488,hide),(1.079,1.044,.759,.574,.29,canvas),(1.01,1.287,.658,.471,.198,hide),(1.611,1.003,.281,.633,.209,wood)]:
        box('Luggage',(x,0,z),(l,w,h),mat,.034,cart)
        for s in (-1,1):
            box('Strap',(x+s*l*.33,0,z),(.037,w+.011,h+.011),boots,.011,cart)
            box('Buckle',(x+s*l*.33,-w*.5-.011,z),(.05,.016,.041),brass,.006,cart)
        box('Seam',(x,0,z+.081*h),(l+.006,w+.006,.018),wood,.005,cart)

    hips=obj('Centre of mass',parent=cart)
    chest=obj('Chest',parent=hips)
    coat=revolve('Jacket',ZERO,[(.232,-.219),(.227,-.183),(.198,.026),(.194,.105),(.239,.337),(.251,.463),(.213,.514),(.116,.549)],twill,chest,24)
    coat.scale.x=.7
    cylinder('Collar',(0,0,.551),.109,.104,uniform,chest,24)
    head=obj('Head',p=(.042,0,.67),parent=chest)
    revolve('Head',ZERO,[(.034,-.123),(.071,-.108),(.096,-.048),(.098,.022),(.091,.081),(.054,.11),(0,.124)],skin,head,24).scale.x=1.12
    revolve('Railway cap',ZERO,[(.101,.018),(.111,.062),(.133,.094),(.121,.112),(0,.119)],uniform,head,24)
    cylinder('Band',(0,0,.06),.113,.011,brass,head,24)
    cylinder('Peak',(.072,0,.028),.101,.011,boots,head,24)
    for s in (-1,1):
        box('Glove',(.576,.274*s,1.063),(.091,.088,.095),boots,.029,cart)
    legs=[[],[]]
    arms=[[],[]]
    shoes=[]
    for side in range(2):
        for segment,r0,r1,part,mat in [('Thigh',.101,.079,legs,uniform),('Calf',.078,.069,legs,uniform),
                                       ('Sleeve',.088,.061,arms,twill),('Cuff',.063,.049,arms,twill)]:
            o=revolve(segment,ZERO,[(0,-.077),(r0,-.022),(r0,.136),(r1*1.137,.536),(r1,1.04),(0,1.097)],mat,cart,14)
            part[side].append(o)
        shoe=obj('Step',parent=cart)
        box('Oxford',(.049,0,-.037),(.267,.108,.095),boots,.039,shoe)
        box('Sole',(.049,0,-.078),(.269,.109,.026),iron,.014,shoe)
        shoes.append(shoe)

    # The ankle is stationary in world space during support. Two-link IK follows each swing.
    def limb(parts,a,b,length,bend):
        v=b-a
        cross=Vector((-v.z,0,v.x)).normalized()
        joint=(a+b)*.5+cross*(bend*sqrt(length**2-v.length_squared*.25))
        for piece,start,stop in zip(parts,(a,joint),(joint,b)):
            key(piece,'location',start,f)
            key(piece,'rotation_quaternion',(stop-start).to_track_quat('Z','Y'),f)
            piece.rotation_mode='QUATERNION'
            piece.scale.z=length
    period=1.091
    for f in range(1,S.frame_end+1):
        u=(f-1)/(24*period)
        phase=tau*u
        hip=Vector((0,.022*sin(phase),.927-.019*cos(2*phase)))
        key(hips,'location',hip,f)
        lean=.132+.017*cos(2*phase+.2)
        key(chest,'rotation_euler',(0,lean,.047*sin(phase+.5)),f)
        key(head,'rotation_euler',(.024*sin(phase),-.087+.036*sin(phase*2),.23*cos(phase*.44)),f)
        for i,s in enumerate((-1,1)):
            a=(u+i*.5)%1
            v=max(0,(a-.585)/.415)
            dx=speed*period*(.2925-a+v*v*(3-2*v))
            foot=Vector((dx,.112*s,.091+.113*sin(pi*v)**2))
            key(shoes[i],'location',foot,f)
            key(shoes[i],'rotation_euler',(0,.234*sin(tau*v)*sin(pi*v),.048*s),f)
            limb(legs[i],hip+Vector((0,.104*s,0)),foot,.458,1)
            shoulder=hip+chest.rotation_euler.to_matrix()@Vector((.016,.211*s,.468))
            limb(arms[i],shoulder,Vector((.561,.274*s,1.063)),.319,-1)

