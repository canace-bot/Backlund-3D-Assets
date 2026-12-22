"""Tussock packet. The shell follows the original thirteen frame stations."""
from stage import *

def hull_details(ship,stations,mats,brass,timber,rope,iron,canvas):
    paint=mats[42]
    t=paint.node_tree
    b=shader(paint)
    p=coord(t,ship)
    z=node(t,'SeparateXYZ',Vector=node(t,'NewGeometry').outputs['Position']).outputs[2]
    # Water stains stay on the timber, the gloss boundary follows the water.
    scuffs=photo(t,ph/'rusty_painted_metal'/'Diffuse.jpg',vec(t,'SCALE',p,.573))
    grime=photo(t,ph/'rust_coarse_01'/'Diffuse.jpg',vec(t,'SCALE',p,.641))
    grain=noise(t,vec(t,'MULTIPLY',p,(.574,1.617,5.692)),2.883,5,.648,.139)
    streak=noise(t,vec(t,'MULTIPLY',p,(2.788,2,.417)),3.631,4,.612,.446)
    wear=bias(t,add(t,grain,streak),2.77,-3.232,True)
    waterline=bias(t,add(t,z,mul(t,grain,.261)),-2.491,1.744,True)
    old=b.inputs['Base Color'].links[0].from_socket
    coated=mix(t,.431,vec(t,'SCALE',old,1.816),scuffs,'MULTIPLY')
    connect(t,b.inputs['Base Color'],mix(t,mul(t,wear,.61),coated,grime))
    connect(t,b.inputs['Roughness'],add(t,bias(t,waterline,-.266,.357),mul(t,streak,.17)))
    connect(t,b.inputs['Coat Weight'],bias(t,waterline,.544,.246))
    connect(t,b.inputs['Coat Roughness'],bias(t,grain,.174,.033))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,grain,mul(t,streak,.4)),Distance=.0098,Strength=.634).outputs[0])
    xs,widths,heights=np.array(stations).T
    def side(x):
        return np.interp(x,xs,widths),np.interp(x,xs,heights)
    dark=plain('Damp seams','100f0f',.61,.29)
    faded=plain('Salt-worn paint','c3af89',.624,.084)
    for z,r,m in [(1.42,.997,iron),(.655,.977,timber),(.751,.979,dark)]:
        rod('Lap seam',[(x,-w*r,z+h*(.37+z*.336)) for x,w,h in stations],.017 if z<1.3 else .026,m,ship)
    for x in np.arange(-15.8,17.31,1.37):
        w,h=side(x)
        a=(x,-w*.974,.58+.566*h)
        b=(x,-w*.995,1.45+.857*h)
        rod('Frame line',[a,b],.010,iron,ship)
        for q in (.09,.473,.902):
            v=Vector(a).lerp(Vector(b),q)
            cylinder('Stud',v,.018,.021,brass,ship,10,(pi/2,0,0))
    # Small bronze deadlights with individual hoods and dark port covers.
    for i,x in enumerate(np.arange(-14.,14.,1.7)):
        w,h=side(x)
        y=-w*.997-.082
        z=1.154+h
        frame=obj('Deadlight',p=(x,y,z),parent=ship)
        revolve('Bezel',ZERO,[(.191,-.039),(.201,-.031),(.188,.004),(.148,.019),(.126,.014),(.117,-.005)],brass,frame,32,(pi/2,0,0))
        rod('Eyebrow',[(.204*cos(a),-.047,.204*sin(a)) for a in np.linspace(.13,pi-.13,20)],.033,iron,frame)
        if i in (1,5,10,15):
            cylinder('Storm cover',(0,-.034,0),.146,.036,iron,frame,32,(pi/2,0,0),.007)
        elif i%3:
            rod('Bar',[(-.137,-.022,.018),(.137,-.022,.018)],.012,iron,frame)
    for i in range(8):
        mat=mats[50+i]
        t=mat.node_tree
        e=t.nodes.get('Emission')
        p=coord(t,ship)
        s=noise(t,vec(t,'MULTIPLY',p,(3.3,1.14,.65)),3.46,4,.632,.239)
        connect(t,e.inputs['Strength'],mul(t,bias(t,s,2.931,-.557,True),e.inputs['Strength'].default_value))
    # Decorative scroll on the stem, carved nameplate and draft marks.
    for x,ch in zip(np.linspace(14.597,16.218,7),'TUSSOCK'):
        w,h=side(x)
        lettering('Gilded name',ch,(x,-w*.99-.035,1.188+.766*h),.369,faded,ship,'GARABD.TTF',(pi/2,0,.368),.012)
    for x in (-15.644,16.924):
        w,h=side(x)
        for i in range(9):
            z=i*.092+.233
            k=.934+.031*min(1,(z-.111)/.309)+.027*max(0,z-.537)
            box('Draft scale',(x,-w*k-.02,z+h*(.37+.336*z)),(.107 if i%2 else .194,.04,.027),faded,parent=ship,rot=(0,0,-.291 if x<0 else .426))
    for x in (-12.19,-5.282,2.77,8.92,14.026):
        w,h=side(x)
        rod('Pendant',[(x-.31,-w*1.03,2.889+h),(x,-w*1.036,2.091+h),(x,-w*1.04,1.771+h)],.022,rope,ship)
        revolve('Fender',(x,-w*1.051,1.43+h),[(.02,-.414),(.131,-.357),(.162,-.262),(.164,.263),(.11,.373),(.023,.415)],rope,ship,20)
        for z in (-.218,-.173,.173,.218):
            cylinder('Lashing',(x,-w*1.051,1.43+h+z),.176,.029,dark,ship,24)
    for x,y,z in [(12.819,-2.638,2.393),(-14.701,-2.881,2.264)]:
        chain=[]
        for i in range(28):
            f=i/27
            chain.append((x+3.29*f,y+.835*f*(1 if x>0 else -.17),z+.256*f-.647*sin(pi*f)))
        rod('Mooring line',chain,.021,rope,ship)
    for x in (10.542,11.909):
        for y in (-1.63,-.6):
            box('Canvas on cargo',(x,y,3.34),(1.234,1.144,.177),canvas,.088,ship)
            for dx in (-.436,.436):
                rod('Freight lash',[(x+dx,y-.581,2.227),(x+dx,y-.581,3.447),(x+dx,y+.581,3.448),(x+dx,y+.581,2.227)],.043,rope,ship)
    for x in (-13.166,-9.381,-5.592,1.926,8.93,14.315):
        z=3.783 if x<10 else 3.271
        l=light('Warm spill',(x,-3.94,z),(1.,.476,.197),37.,.19,parent=ship)
        l.visible_glossy=False
    light('Western reflection',(8.11,-17.522,5.927),(.463,.623,.802),723.,(12.67,2.734),(0,0,2),parent=ship).data.shape='ELLIPSE'
    light('Cloud on the paddle case',(-8.301,-16.828,9.74),(1.,.575,.312),1176.,(6.18,7.314),(-5.51,0,3.164),parent=ship).data.shape='ELLIPSE'

