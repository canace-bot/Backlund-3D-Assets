"""Retimed Friesian with fitted tack. See assets/horses for attribution."""
from stage import *
from mathutils import Quaternion
from itertools import groupby

def hitch(root,travel,leather,brass,steel):
    bpy.ops.import_scene.gltf(filepath=str(assets/'horses/Friesian.glb'))
    arm=D.objects['Armature']
    body=D.objects['Friesian_Horse_Body']
    for ob in (body,arm):
        for c in list(ob.users_collection):c.objects.unlink(ob)
        root.users_collection[0].objects.link(ob)
    arm.animation_data_clear()
    arm.parent=root
    arm.rotation_mode='XYZ'
    arm.rotation_euler.z=pi/2
    arm.location.z=-.0555
    for v in body.data.vertices:
        if v.co.y>.79 and v.co.z<.24:
            v.co.z+=.112*((.24-v.co.z)/.24)**1.16
    from groom import comb
    comb(body,arm)
    # Interpolate the complete quaternion channels at distance rather than speeding the rig past the ground.
    clip=D.actions['Trot']
    channels=[]
    for path,curves in groupby(clip.layers[0].strips[0].channelbags[0].fcurves,lambda fc:fc.data_path):
        bone,prop=path.rsplit('.',1)
        channels.append((arm.path_resolve(bone),prop,sorted(curves,key=lambda fc:fc.array_index)))
    for f in shutter_frames():
        t=(f-1)/24
        phase=(.18+travel(t)/2.24)%1
        fr=phase*clip.frame_range[1]
        for bone,prop,curves in channels:
            pose=[fc.evaluate(fr) for fc in curves]
            if prop=='rotation_quaternion':
                q=Quaternion(pose).normalized()
                if bone.name.startswith('Ear'):
                    k=1 if bone.name.endswith('L') else -1
                    q=q @ Quaternion((0,1,0),k*(.119*sin(4*t+k)+.543*exp(-((t-3.61-k*.128)/.18)**2)))
                elif bone.name.startswith('Tail'):
                    k=int(bone.name[-1])
                    q=q @ Quaternion((0,1,0),.071*sin(3.72*t-.634*k)+.031*sin(9.61*t-.774*k))
                if q.dot(bone.rotation_quaternion)<0:q.negate()
                pose=q
            key(bone,prop,pose,f)
    def fitting(name,bone):
        ob=obj(name,parent=arm)
        ob.parent_type='BONE'
        ob.parent_bone=bone
        b=arm.data.bones[bone]
        ob.matrix_parent_inverse=(b.matrix_local @ Matrix.Translation((0,b.length,0))).inverted()
        return ob
    mask=fitting('Bridle','Head')
    collar=fitting('Breast collar','Chest')
    girth=fitting('Saddle pad','Spine')
    back=fitting('Breeching','Hips')
    eyes=[]
    # Raised rolls on the near and off sides with brass keepers.
    for s in (-1,1):
        rod('Headstall',[(s*x,y,z) for x,y,z in [(.072,-1.221,1.669),(.089,-1.183,1.797),(.117,-1.141,1.925),(.146,-1.119,2.031),(.129,-1.066,2.134),(.113,-.974,2.212),(0,-.95,2.251)]],.0146,leather,mask)
        rod('Browband',[(s*.132*cos(a),-1.056-.148*sin(a),2.136-.018*sin(a)) for a in np.linspace(0,pi/2,13)],.021,leather,mask)
        rod('Noseband',[(s*.079*cos(a),-1.213-.124*sin(a),1.726+.013*sin(a)) for a in np.linspace(-pi/2,pi/2,17)],.016,leather,mask)
        for x,y,z in ((.14,-1.073,2.128),(.121,-1.147,1.935),(.085,-1.193,1.74)):
            cylinder('Rosette',(s*x,y,z),.027,.016,brass,mask,28,(0,pi/2,0))
        blinker=box('Blinker',(s*.143,-1.084,1.978),(.018,.168,.139),leather,.008,mask,(.18,.091,.153*s))
        rod('Piping',[(s*.156,-1.151,1.917),(s*.163,-1.021,1.926),(s*.158,-.999,2.046)],.0032,brass,mask)
        ring=obj('Bit ring',p=(s*.085,-1.224,1.666),parent=mask)
        rod('Ring',[(0,.036*sin(a),.036*cos(a)) for a in np.linspace(0,tau,28)],.0057,steel,ring,True)
        eyes.append(ring)
        points=[(0,-.75,1.131),(.186,-.703,1.133),(.308,-.655,1.173),(.333,-.568,1.302),(.29,-.496,1.476),(.247,-.434,1.603),(.211,-.397,1.741),(.12,-.382,1.827),(0,-.381,1.861)]
        rod('Sweat pad',[(s*x,y,z) for x,y,z in points],.059,leather,collar)
        rod('Hame',[(s*x*1.114,y-.034,z) for x,y,z in points[1:-1]],.017,brass,collar)
        for x,y,z in points[2:7]:
            cylinder('Stud',(s*(x+.058),y-.026,z),.016,.024,brass,collar,20,(0,pi/2,0))
        for y in (-.169,-.108):
            rod('Girth',[(s*.342*cos(a),y,1.288+.386*sin(a)) for a in np.linspace(-pi/2,pi/2,28)],.032,leather,girth)
        rod('Breeching strap',[(s*x,y,z) for x,y,z in [(.323,.095,1.36),(.379,.619,1.274),(.309,.886,1.252),(.208,1.016,1.251),(0,1.06,1.286)]],.031,leather,back)
        rod('Hip strap',[(s*x,y,z) for x,y,z in [(.381,.63,1.249),(.368,.606,1.419),(.246,.587,1.574),(0,.557,1.692)]],.022,leather,back)
        cylinder('Swing link',(.368*s,-.61,1.194),.046,.061,brass,collar,28,(0,pi/2,0))
    return eyes

def shoeing(arm,travel,contact,shoe):
    # A landing is constant in world space. Ease into each footprint just before the sole settles.
    # A small correction is shared through the lower leg instead of stretching the pastern.
    def smooth(x):
        x=min(1,max(0,x))
        return x*x*(3-2*x)
    marks={}
    names=('Front_L','Front_R','Hind_L','Hind_R')
    for f in shutter_frames():
        S.frame_set(f)
        t=(f-1)/24
        d=travel(t)
        cycles=.18+d/2.24
        sample=cycles%1*120
        i=int(sample)
        feet=shoe[i]+(shoe[i+1]-shoe[i])*(sample-i)
        for j,name in enumerate(names):
            half=.5 if j in (0,3) else 0
            stride=round(cycles-half-.16)+half
            age=(cycles-stride)*120
            runout=36 if j<2 else 41
            weight=smooth((age+2)/7.)*smooth((runout+10-age)/9)
            ref=shoe[int(half*120)+20,j]
            x=(stride-.18+20/120)*2.24-ref[1]
            y=ref[0]
            if (j,stride) not in marks:
                marks[j,stride]=(x,y,contact(x,y,1.92))
            ground=marks[j,stride][2]
            aim=ground+.0555
            actual=feet[j]
            lift=.046*smooth((5-age)/10.)+.052*smooth((age-runout)/13.)
            target=actual[3]+(aim-actual[3])*weight
            if -11<age<65:
                target=max(target,aim+lift)
            offset=Vector(((y-actual[0])*weight,(d-x-actual[1])*weight,target-actual[3]))
            prefix,side=name.split('_')
            for part,mix in [('Lower',.207),('Cannon',.571),('Hoof',.222)]:
                bone=arm.pose.bones[prefix+'_'+part+'_'+side]
                orient=bone.matrix.to_3x3() @ bone.rotation_quaternion.to_matrix().transposed()
                key(bone,'location',orient.transposed()@offset*mix,f)
    hits=[]
    for (j,stride),(x,y,_) in marks.items():
        hit=(stride-.18+(4.7 if j<2 else 5.6)/120)*2.24
        # travel(t) is monotone. Solve to sample accuracy for foley and water.
        sec=hit/3.111111
        for _ in range(5):sec+=(hit-travel(sec))/3.111111
        hits.append((sec,j,x,y))
    return sorted(hits)
