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
    # Bow each blade about its midrib and keep the petioles attached during the gust.
    rng=random.Random(327)
    r=rng.uniform
    C.transparent_max_bounces=16
    verts=[];gust=[];uv=[];faces=[];fall=[]
    bark=plain('Old vine','342315',.745)
    mat=plain('Hedera helix','354021',.436,0,.193)
    t=mat.node_tree
    b=shader(mat)
    image=node(t,'TexImage')
    image.image=D.images.load(str(assets/'plates'/'Hedera.png'))
    leaf=image.outputs[0]
    dye=node(t,'Attribute')
    dye.attribute_name='Variety'
    rain=noise(t,coord(t),68.67,4,.581)
    connect(t,b.inputs['Alpha'],bias(t,image.outputs['Alpha'],3.016,-1.318,True))
    col=vec(t,'MULTIPLY',leaf,dye.outputs['Vector'])
    connect(t,b.inputs['Base Color'],col)
    connect(t,b.inputs['Roughness'],bias(t,rain,.38,.235))
    connect(t,b.inputs['Coat Roughness'],bias(t,rain,.499,-.126,True))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,leaf,mul(t,rain,.258)),Distance=.00064,Strength=.584).outputs[0])
    out=t.nodes.get('Material Output')
    shade=node(t,'MixShader')
    connect(t,shade.inputs[0],mul(t,.155,image.outputs['Alpha']))
    connect(t,shade.inputs[1],b.outputs[0])
    connect(t,shade.inputs[2],node(t,'BsdfTranslucent',Color=col).outputs[0])
    connect(t,out.inputs[0],shade.outputs[0])
    profile=grid(9,10)[:,::-1]
    for x,y,z,h,dx,w in stems:
        vine=[]
        for i in range(43):
            a=i/42
            vine.append(Vector((x+a*dx+.047*sin(15*a)+.023*cos(26*a),y+.035*cos(13*a),z+a*h)))
        rod('Vine',vine,.0058,bark)
        for i in range(0,len(vine),4):
            p=vine[i]
            length=r(.164,.359)*(-1 if (i//4)%2 else 1)
            descent=r(-.397,.172)
            path=[p+Vector((a*length,-.042*a-.014*sin(6*a),a*descent+.063*sin(3.9*a))) for a in np.linspace(0,1,17)]
            rod('Runner',path,.0023,bark)
            for j in range(0,17,2):
                branch=path[j]
                tip=branch+Vector((r(.016,.049)*(-1 if j%4 else 1),r(-.064,-.026),r(-.044,.031)))
                rod('Petiole',[branch,branch.lerp(tip,.63)+Vector((.003,0,.007)),tip],.00138,bark)
                turn=Euler((r(-.687,.463),r(-1.32,1.381),r(-.894,.843))).to_matrix()
                s=w*r(.813,1.536)
                idx=rng.randrange(4)
                phase=r(0,tau)
                colour=np.array((1,.87,.76) if idx!=2 else (1.48,.658,.383))*r(.628,1.264)
                curl=r(-.071,.412)
                faces.append(profile+len(verts))
                for v in np.linspace(0,1,10):
                    for u in np.linspace(-.5,.5,9):
                        uv.append(((idx%2+.5+u*.993)*.5,(idx//2+.996-.992*v)*.5))
                        h0=v-.041
                        bend=h0*(curl*h0-.519*abs(u)+.058*sin(10*u+5*v+phase))
                        a=tip+turn@Vector((s*u,s*bend,-s*h0))
                        verts.append(a)
                        fall.append(colour)
                        gust.append(a+turn@Vector((.0027*h0*cos(phase),.007*h0*sin(phase),.0031*h0*sin(phase))))
    faces=np.vstack(faces)
    plant=mesh('Hedera',verts,faces,mat,smooth=True)
    att=plant.data.attributes.new('Variety','FLOAT_VECTOR','POINT')
    att.data.foreach_set('vector',np.array(fall,dtype='f').ravel())
    plant.data.uv_layers.new().data.foreach_set('uv',np.array(uv,dtype='f')[faces].ravel())
    plant.shape_key_add(name='Still')
    moving=plant.shape_key_add(name='Wind across the gate')
    moving.slider_min=-1
    moving.data.foreach_set('co',np.array(gust,dtype='f').ravel())
    for f in range(-3,S.frame_end+4,2):
        key(moving,'value',.517*sin(.229*f)+.319*sin(.343*f)+.143*cos(.114*f),f)

