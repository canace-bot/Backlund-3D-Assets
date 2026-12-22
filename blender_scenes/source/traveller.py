"""A passenger on the opposite platform, seen in three-quarter back view."""
from stage import *

def waiting(brass,iron,ticket):
    group('19 | Waiting for the night mail')
    tweed=plain('Indigo wool','24323b',.831)
    silk=plain('Black braid','15141b',.37)
    cape=plain('Claret velvet','6d222a',.749)
    for fabric in (tweed,silk,cape):
        b=shader(fabric)
        b.inputs['Sheen Weight'].default_value=.22 if fabric==cape else .114
        t=fabric.node_tree
        connect(t,b.inputs['Normal'],node(t,'Bump',Height=noise(t,coord(t),161,2),Distance=.0019,Strength=.559).outputs[0])
    pearl=plain('Ivory','f3dfb9',.263,.113)
    boot=plain('Oxhide','1c1011',.341,.071,.121)
    leather=textured('Walnut hide','brown_leather',.481,(.82,.424,.302),.428,0,.0017,.18)
    hair=plain('Chestnut hair','291715',.437)
    skin=plain('Cheek','9d6957',.609)
    root=obj('Passenger',p=(-4.512,4.077,.711))
    root.rotation_euler.z=pi+.108
    body=obj('Waist',p=(0,0,1.023),parent=root)
    head=obj('Gaze',p=(.018,0,.445),parent=body)
    def cloth(name,profile,mat,parent,fold=0):
        # Each section is height, centre, radii. The folds narrow towards the waist.
        n=104
        a=np.arange(n)*tau/n
        z,x,y,rx,ry=np.array(profile).T[:,:,None]
        v=(z-z.min())/(z.max()-z.min())
        q=a+.042*np.sin(3*a+2.7*v)+.041*v
        dr=fold*(1-v)**1.22*(np.cos(14*q)+.43*np.cos(9*q-1.46)+.16*np.sin(28*q))
        pts=np.stack((x+(rx+dr)*np.cos(a),y+(ry+dr)*np.sin(a),z+dr*.239),axis=-1)
        i=np.arange(n*(len(z)-1))
        j=i+1-n*((i+1)%n==0)
        o=mesh(name,pts.reshape(-1,3),np.stack((i,j,j+n,i+n),axis=1),mat,parent,smooth=True)
        o.modifiers.new('Tailoring','SUBSURF').render_levels=1
        return o
    for s in (-1,1):
        box('Ankle boot',(.03+.071*s,.076*s,.047),(.241,.087,.091),boot,.038,root,(0,0,.138*s))
    skirt=cloth('Walking skirt',[(.037,-.067,0,.39,.343),(.057,-.067,0,.39,.343),(.138,-.061,0,.362,.32),
        (.396,-.072,0,.299,.254),(.612,-.098,0,.251,.209),(.796,-.078,0,.224,.186),
        (.864,-.035,0,.171,.188),(.992,-.011,0,.108,.127),(1.053,0,0,.092,.114)],tweed,root,.027)
    skirt.data.materials.append(silk)
    for face in list(skirt.data.polygons)[:104]:face.material_index=1
    skirt.shape_key_add(name='Still')
    draught=skirt.shape_key_add(name='Draught from passing locomotive')
    for pt in draught.data:
        x,y,z=pt.co
        w=max(0,1-z/.72)**2
        pt.co+=Vector((-.086*w,-.059*w,.018*w*(1+sin(y*29+x*15))))
    cloth('Fitted jacket',[(-.174,-.071,0,.236,.209),(-.13,-.066,0,.215,.203),(-.04,-.024,0,.143,.164),
        (.023,0,0,.102,.123),(.125,.013,0,.123,.144),(.238,.026,0,.14,.163),
        (.337,.012,0,.117,.196),(.38,0,0,.084,.185),(.408,.009,0,.061,.061)],tweed,body,.011)
    cloth('Waistband',[(.003,0,0,.125,.148),(.047,0,0,.116,.136)],silk,body)
    for s in (-1,1):
        cloth('Sleeve', [(-.187,.081,.281*s,.041,.044),(-.122,.047,.273*s,.058,.058),
            (.013,-.029,.241*s,.068,.073),(.062,-.053,.228*s,.069,.064),
            (.157,-.019,.212*s,.066,.069),(.286,.009,.202*s,.102,.097),
            (.358,.008,.197*s,.087,.083),(.401,.008,.179*s,.019,.025)],tweed,body,.002)
        cylinder('Velvet cuff',(.072,.276*s,-.154),.057,.065,silk,body,24,(0,-.499,0))
        box('Kid glove',(.105,.287*s,-.227),(.075,.061,.135),boot,.029,body,(0,-.31,0))
    mantle=cloth('Capelet',[(.166,0,0,.209,.339),(.189,0,0,.208,.336),(.212,0,0,.203,.334),(.337,.006,0,.157,.309),
        (.409,.005,0,.112,.217),(.422,.017,0,.074,.079),(.463,.017,0,.083,.089)],cape,body,.015)
    mantle.data.materials.append(silk)
    for v in mantle.data.vertices:
        x,y,z=v.co
        v.co.z+=min(x,0)*.329*max(0,.368-z)*5
    for face in list(mantle.data.polygons)[:104]:face.material_index=1
    cylinder('Lace',(.018,0,.461),.068,.052,pearl,body,36)
    cloth('Profile',[(.003,.017,0,.044,.047),(.027,.054,0,.047,.05),(.062,.028,0,.081,.069),
        (.092,.022,0,.089,.076),(.154,.011,0,.096,.077),(.192,0,0,.087,.078),
        (.234,0,0,.054,.052),(.24,0,0,.007,.005)],skin,head)
    cloth('Nose',[(.07,.108,0,.012,.013),(.079,.116,0,.02,.014),(.09,.119,0,.014,.011),(.132,.102,0,.006,.008)],skin,head)
    cloth('Hair',[(.051,-.041,0,.048,.059),(.091,-.036,0,.066,.086),(.166,-.018,0,.111,.09),
        (.21,-.007,0,.109,.088),(.247,-.005,0,.067,.052)],hair,head)
    for i in range(7):
        cylinder('Plait',(-.099-.011*sin(.565*i),0,.056+i*.01),.051+.0037*i,.016,hair,head,24,(0,-.37,.12*i),.006)
    for s in (-1,1):
        for k in range(4):
            rod('Curl',[(.038+.012*sin(t*11+k),s*(.068+.003*k+.011*sin(t*pi)),.158-.061*t) for t in np.linspace(0,1,17)],.006,hair,head)
        rod('Drop',[(.021,s*.081,.117),(.029,s*.089,.063)],.003,brass,head)
        cylinder('Pearl',(.029,.089*s,.06),.008,.014,pearl,head,20,lip=.005)
    hat=obj('Travelling hat',p=(.009,0,.177),parent=head)
    hat.rotation_euler=(.081,.097,0)
    revolve('Felt',ZERO,[(0,-.011),(.095,-.011),(.177,-.006),(.204,.008),(.205,.014),(.181,.003),(.119,.003),(.11,.087),(.088,.099),(0,.098)],silk,hat,72)
    cylinder('Ribbon',(0,0,.034),.119,.042,cape,hat)
    for i in range(4):
        rod('Trimming',[(-.076-.077*sin(a)**2,.074+.044*cos(a),.042+.039*sin(a+.67*i)) for a in np.linspace(0,tau,40)],.012,cape,hat,True)
    for i in range(6):
        rod('Quill',[(-.091-t*.146,.096-.037*t,.069+.189*t*(1-.497*t)-i*.013*t) for t in np.linspace(0,1,15)],.005,silk,hat)
    cylinder('Hatpin',(-.06,.103,.061),.022,.013,brass,hat,24,(pi/2,0,0))
    bag=obj('Reticule',p=(.119,.303,-.253),parent=body)
    cloth('Handbag',[(-.297,0,0,.081,.036),(-.29,0,0,.156,.071),(-.222,0,0,.161,.078),
        (-.134,0,0,.127,.054),(-.119,0,0,.115,.031)],leather,bag,.003)
    box('Purse frame',(0,0,-.113),(.236,.079,.024),brass,.008,bag)
    cylinder('Fastener',(0,.038,-.109),.012,.031,brass,bag,20)
    rod('Handle',[(.103*cos(a),0,-.12+.123*sin(a)) for a in np.linspace(0,pi,27)],.011,boot,bag)
    for f in range(1,S.frame_end+1):
        t=(f-1)/24
        turn=.5+.5*math.tanh((t-1.106)*3.04)
        key(body,'rotation_euler',(.008*sin(3.75*t),-.039*turn,.116*turn),f)
        key(head,'rotation_euler',(-.056+.038*turn,.094-.161*sin(turn*pi),.585*turn-.074),f)
        key(bag,'rotation_euler',(0,.107*sin(t*5.94)*turn,0),f)
        key(draught,'value',(.68+.298*sin(t*11.06))*(.5+.5*math.tanh((t-1.732)*2.679)),f)

    trunk=obj('Portmanteau',p=(-3.284,4.105,.711))
    trunk.rotation_euler.z=.56
    box('Leather body',(0,0,.247),(.737,.394,.483),boot,.039,trunk)
    for s in (-1,1):
        box('Belt',(.219*s,0,.247),(.051,.404,.495),leather,.012,trunk)
        box('Lock',(.219*s,-.209,.292),(.064,.018,.077),brass,.005,trunk)
        rod('Trim',[(.361*s,-.201,.339),(.361*s,.201,.339)],.008,leather,trunk)
    rod('Trim',[(-.36,-.198,.339),(.36,-.198,.339)],.008,leather,trunk)
    rod('Grip',[(-.095,0,.482),(-.082,0,.55),(.082,0,.55),(.095,0,.482)],.016,boot,trunk)
    box('Label',(.064,-.209,.201),(.116,.008,.069),ticket,.003,trunk,(0,.19,0))
    hatbox=obj('Hat box',p=(-5.286,3.095,.711))
    cylinder('Hat box',(0,0,.196),.297,.39,leather,hatbox,64,lip=.016)
    for z in (.022,.363,.408):cylinder('Binding',(0,0,z),.304,.024,boot,hatbox)
    cylinder('Lid',(0,0,.39),.302,.026,ticket,hatbox)
    box('Parcel',(0,0,.488),(.378,.232,.133),ticket,.019,hatbox,(0,0,.427))
    for x in (-.107,.111):box('String',(x*.91,x*.414,.489),(.006,.243,.14),boot,.001,hatbox,(0,0,.427))
    light('High window',(-6.591,6.89,4.34),(.606,.747,1.),236,(1.628,2.09),(-4.51,4.077,1.91)).visible_glossy=False
    light('Return from the canopy',(-6.641,2.811,3.076),(1.,.604,.317),67,(.662,1.532),(-4.51,4.077,1.73)).data.shape='ELLIPSE'
