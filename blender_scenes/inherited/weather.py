from stage import *

def rain(seed,bounds,bulb,number,speed=6.75):
    # Short shutter-integrated streaks. Gravity and prevailing wind in scene metres.
    rng=np.random.default_rng(seed)
    start=np.array(bounds[0])
    finish=np.array(bounds[1])
    span=(S.frame_end-1)/24
    for j in range(3):
        fall=speed*(.79+.213*j)
        velocity=np.array([.83+.108*j,-.13,-fall])
        size=(finish-start)
        n=int(number*(size[2]+fall*span)/size[2])
        p=rng.uniform(start,finish+[0,0,fall*span],(n,3))
        p[:,0]-=p[:,2]*velocity[0]/fall
        l=rng.uniform(.55,1.13,(n,1))*.49/24
        w=rng.uniform(.00048,.00136,n)*(1+.28*j)
        mid=p+l*velocity*.5
        side=np.stack((w,np.zeros(n),w*.136),axis=1)
        v=np.stack((p,mid+side,p+l*velocity,mid-side),axis=1)
        faces=np.arange(n*4).reshape(n,4)
        m,t,out=material('Twilight rain')
        x=node(t,'NewGeometry').outputs['Position']
        near=node(t,'VectorMath')
        near.operation='DISTANCE'
        connect(t,near.inputs[0],x)
        connect(t,near.inputs[1],bulb)
        power=mathnode(t,'DIVIDE',.322,add(t,mathnode(t,'POWER',near.outputs[1],2),.073))
        f=bias(t,power,2.93,.0,True)
        c=mix(t,f,(.49,.69,1),(1,.581,.286))
        emission=node(t,'Emission',Color=c,Strength=bias(t,power,.285,.038))
        g=node(t,'AddShader')
        connect(t,g.inputs[0],node(t,'BsdfTransparent',Color=(.982,.982,.982)).outputs[0])
        connect(t,g.inputs[1],emission.outputs[0])
        connect(t,out.inputs[0],g.outputs[0])
        m.cycles.emission_sampling='NONE'
        o=mesh('Drizzle',v.reshape(-1,3),faces,m)
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_glossy=False
        o.cycles.use_motion_blur=False
        key(o,'location',ZERO,1)
        key(o,'location',velocity*span,S.frame_end)

def beads(name,cloud):
    m,t,out=material(name)
    glass=node(t,'BsdfGlass',Color=(.989,.995,1.),Roughness=.033,IOR=1.333)
    connect(t,out.inputs[0],glass.outputs[0])
    v=[]
    for j in range(7):
        a=pi*(j/6-.5)
        v.extend((cos(a)*cos(i*tau/9),cos(a)*sin(i*tau/9),sin(a)) for i in range(9))
    i=np.arange(54)
    j=np.where(i%9==8,i-8,i+1)
    faces=np.stack([i,j,j+9,i+9],axis=1)
    p,r=map(np.array,zip(*cloud))
    o=mesh(name,(p[:,None]+np.array(v)*r[:,None]).reshape(-1,3),
            (faces[None]+np.arange(len(p))[:,None,None]*len(v)).reshape(-1,4),m,smooth=True)
    o.visible_shadow=False
    return o

def ivy(stems):
    rng=random.Random(327)
    r=rng.uniform
    v=[]; faces=[]; tone=[]; shifts=[]; uv=[]
    wood=plain('Stalks','443023',.62)
    def tendril(path,width,leaf_size):
        rod('Tendril',path,width,wood)
        for j,point in enumerate(path):
            p=Vector(point)
            if j==0:continue
            for k in range(rng.randint(2,5)):
                centre=p+Vector((r(-.079,.079),r(-.071,-.011),r(-.089,.061)))
                s=leaf_size*r(.56,1.48)
                if k==0:
                    base=centre
                    rod('Petiole',[p,base],.00146,wood)
                else:
                    centre=p.lerp(base,r(.39,1))
                m=Euler((r(-.68,.6),r(-1.28,1.28),r(-.64,.64)),'XYZ').to_matrix()
                off=len(v)
                phase=r(0,tau)
                color=np.array(rng.choice([(.045,.089,.024),(.074,.105,.024),(.077,.102,.018),(.049,.08,.023),(.123,.119,.026),(.113,.056,.015)]))*r(.49,1.31)
                for u,h in [(0,-.31),(-.21,-.02),(-.46,-.134),(-.31,-.32),(-.563,-.475),(-.22,-.511),(-.152,-.69),(.05,-1.02),(.201,-.633),(.251,-.494),(.55,-.511),(.314,-.264),(.516,-.157),(.184,-.065),(.0,0)]:
                    uv.append((u,h,0.))
                    h*=1+.096*cos(u*7+phase)
                    u*=1+.119*sin(h*6+phase)
                    bend=.284*h*h-abs(u)*.39+sin(phase+u*6+h*5)*.077
                    v.append(centre+m@Vector((s*u,s*bend,s*h)))
                    shifts.append((s*h*cos(phase)*.043,s*h*sin(phase)*.075,s*h*sin(phase)*.035))
                for i in range(1,15):
                    faces.append((off,off+i,off+(i%14)+1))
                    tone.append(color*(.89 if i<8 else 1.11))
    for x,y,z,h,dx,w in stems:
        knots=[]
        for i in range(28):
            a=i/27
            mid=(x+a*dx+.039*sin(15*a)+.023*cos(26*a),y+.036*cos(13*a),z+a*h)
            knots.append(mid)
            if i%2:continue
            k=r(.17,.399)*(-1 if i%4==0 else 1)
            l=r(-.373,.289)
            tendril([(mid[0]+s*k,mid[1]-.031*s,mid[2]+s*l+.046*sin(4*s)) for s in np.linspace(0,1,8)],.0032,w)
        tendril(knots,.0091,w)
    mat=plain('Winter ivy','274321',.47,.0,.063)
    b=shader(mat)
    t=mat.node_tree
    a=node(t,'Attribute')
    a.attribute_name='Leaf'
    p=coord(t)
    flake=noise(t,p,89,4,.57)
    leaf=node(t,'Attribute')
    leaf.attribute_name='Blade'
    u,h,_=node(t,'SeparateXYZ',Vector=leaf.outputs['Vector']).outputs
    u=mathnode(t,'ABSOLUTE',u)
    furrow=mathnode(t,'ABSOLUTE',add(t,h,bias(t,u,.81,.083)))
    rib=bias(t,mathnode(t,'MINIMUM',u,furrow),-33,1.,True)
    pigment=vec(t,'SCALE',a.outputs['Vector'],bias(t,flake,1.74,.059))
    connect(t,b.inputs['Base Color'],mix(t,mul(t,rib,.44),pigment,'afac57'))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,flake,rib),Distance=.00064,Strength=.72).outputs[0])
    o=mesh('Ivy',v,faces,mat,smooth=True)
    att=o.data.attributes.new('Leaf','FLOAT_VECTOR','FACE')
    att.data.foreach_set('vector',np.array(tone,dtype='f').ravel())
    data=o.data.attributes.new('Blade','FLOAT_VECTOR','POINT')
    data.data.foreach_set('vector',np.array(uv,dtype='f').ravel())
    o.shape_key_add(name='Rest')
    gust=o.shape_key_add(name='Breeze')
    gust.slider_min=-1
    gust.data.foreach_set('co',(np.array(v)+shifts).astype('f').ravel())
    for f in range(1,S.frame_end+1,2):key(gust,'value',.53*sin(.219*f)+.3*sin(.35*f)+.156*cos(.124*f),f)
    return o

