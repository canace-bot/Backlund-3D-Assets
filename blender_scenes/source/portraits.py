"""Passers-by on Iron Gate Street and in Hillston. CC0 hm08 head forms from headforms.py."""
from stage import *

def close_cast(exchange=False):
    group('07b | By the bank' if exchange else '03b | At the door')
    cast=[
            ('Cabman','996a4b',.87),('Solicitor','b17d60',.33),('Partner','b5856c',.59),
            ('Broker','a97a59',.48),('Accountant','a97659',.31),('Clerk','ad7351',.141),
            ('Client','c1917a',0),('Mistress','bd8569',0),('Ladies maid','b27561',0),
            ('Leaving client','b7816c',0),('Entering bank','ad8164',.38),('Commissionaire','9e724e',.27)
    ] if exchange else [
            ('Door attendant','aa7054',1.),('Hansom driver','b27a59',.72),('Tally clerk','b8826a',.47),
            ('Iron Gate customer','996247',.52),('Newsboy','b77d64',.12),('Barman','a46951',.4),
            ('On her way home','bc896f',0)]
    for i,(role,tone,beard) in enumerate(cast):
        actor=D.objects[role]
        face=next(ob for ob in actor.children_recursive if ob.name.startswith('Gaze'))
        curls=random.Random(i+26)
        for ob in list(face.children):
            part=ob.name.split('.')[0]
            if part in ('Profile','Bridge','Temple','Eyelid','Lips','Moustache','Whiskers','Chin beard','Ear'):
                D.objects.remove(ob,do_unlink=True)
            elif part=='Nape':ob.scale.y=.887
            elif part in ('Nape locks','Lock'):
                points=ob.data.splines[0].points
                for j,p in enumerate(points):
                    u=j/(len(points)-1)
                    p.radius=(.92-.857*u**2)*curls.uniform(.65,1.02)
                    p.co.y+=curls.uniform(-.003,.003)
                    p.co.z+=u*curls.uniform(-.005,.006)
        leather=next(ob.data.materials[0] for ob in actor.children_recursive if ob.name.startswith('Oxford'))
        bs=shader(leather)
        bs.inputs['Roughness'].default_value=.488
        bs.inputs['Specular IOR Level'].default_value=.226
        bs.inputs['Coat Weight'].default_value=.046
        for ob in list(actor.children_recursive):
            part=ob.name.split('.')[0]
            if part=='Driving cape':
                edge=[v.co.copy() for v in list(ob.data.vertices)[:68]]
                rod('Flat piping',edge,.0029,ob.data.materials[1],ob.parent,True)
                ob.modifiers.new('Folded cloth','SOLIDIFY').thickness=.004
            elif part=='Glove' and role=='Door attendant':
                for x0 in (-.018,0,.018):
                    rod('Glove stitching',[(x0,.026,-.016),(x0,.028,-.04),(x0,.023,-.075)],.0015,leather,ob.parent)
            elif part=='Sleeve' and role!='On her way home':
                for pt in ob.data.vertices:
                    x0,y0,z0=pt.co
                    crease=1+.061*sin(z0*78+7*atan2(y0,x0))*exp(-((z0+.83)/.184)**2)
                    pt.co.x*=crease
                    pt.co.y*=crease
        data=np.load(assets/'hm08'/(role+'.npz'))
        v,f,eye=data['v'],data['f'],float(data['eye'])
        x,y,z=v.T
        side=np.abs(y)
        def g(a,b,w,h):
            return np.exp(-((side-a)/w)**2-((z-b)/h)**2)*(x>.042)
        rng=np.random.default_rng(1356+i)
        skin=plain(role+' | complexion',tone,.585)
        tree=skin.node_tree
        bs=shader(skin)
        attr=tree.nodes.new('ShaderNodeVertexColor')
        attr.layer_name='Complexion'
        connect(tree,bs.inputs['Base Color'],attr.outputs[0])
        bs.inputs['Subsurface Weight'].default_value=.089
        bs.inputs['Subsurface Scale'].default_value=.0024
        connect(tree,bs.inputs['Normal'],node(tree,'Bump',Height=noise(tree,coord(tree),683,2),Strength=.37,Distance=.00019).outputs[0])
        hair=plain(role+' | whiskers',['332823','492f20','30221e','251e1b','251c19','413028','372521'][i%7],.561)
        gray=plain(role+' | highlights','72594a' if i<2 else '493024',.624)
        sh=shader(hair)
        sh.inputs['Sheen Weight'].default_value=.124
        head=mesh('Profile',v,f,skin,face,smooth=True)
        head.modifiers.new('Malar and jaw planes','SUBSURF').render_levels=1
        c=np.ones((len(v),4),'f')
        blush=g(.041,.089,.027,.023)+g(0,.073,.014,.011)
        lip=g(.0,.05,.023,.007)
        sockets=g(eye,.116,.023,.011)
        shade=g(.029,.137,.024,.005)
        chin=np.clip((.048+.51*side-z)/.028,0,1)*(x>.009)
        whisker=np.clip((side-.051)*120,0,1)*(x>-.016)*(x<.052)*np.clip((.157-z)*145,0,1)
        growth=np.clip(chin+g(.012,.062,.022,.005)+whisker,0,1)*beard
        c[:,:3]=linear(tone)*rng.uniform(.95,1.04,(len(v),1))
        c[:,:3]*=1.-.67*sockets[:,None]-.86*shade[:,None]
        c[:,:3]*=1.-blush[:,None]*[.01,.18,.125]-lip[:,None]*[.26,.61,.46]
        c[:,:3]*=1.-growth[:,None]*.837
        head.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT').data.foreach_set('color',c.ravel())
        for s in (-1,1):
            eyecol=plain('Sclera','a18471',.344)
            revolve('Eye',(.080,s*eye,.117),[(.0157*cos(t),.0157*sin(t)) for t in np.linspace(-pi/2,pi/2,15)],eyecol,face,24)
            cylinder('Iris',(.09489,s*eye,.117),.0067,.002,hair,face,24,(0,pi/2,0))
            rod('Brow',[(.103,s*.009,.131),(.105,s*.021,.136),(.102,s*.035,.137),(.095,s*.046,.133),(.089,s*.054,.128)],.00261,hair,face)
        if i<4:
            # Short beard, heavier around the jaw, with a few greying ends.
            locks=D.curves.new('Hair on the jaw','CURVE')
            locks.dimensions='3D'
            locks.bevel_depth=.001
            locks.bevel_resolution=0
            locks.materials.append(hair)
            locks.materials.append(gray)
            obj('Whiskers',locks,parent=face)
            p=v[f].mean(axis=1)
            for j in np.flatnonzero(growth[f].mean(axis=1)>.28):
                a=p[j]
                if a[0]<-.014 or (a[0]<.038 and abs(a[1])<.052):continue
                d=Vector((a[0]-.012,a[1],-.018)).normalized()
                start=Vector(a)-d*.0015
                end=start+d*rng.uniform(.0017,.0056)+Vector((-.0013,0,-beard*rng.uniform(.006,.021)))
                lock=locks.splines.new('POLY')
                lock.points.add(2)
                radius=rng.uniform(.67,1.74)
                lock.material_index=int(rng.random()<.123)
                for pt,p3,r in zip(lock.points,(start,start.lerp(end,.381)+d*.003,end),(radius,radius,.06)):
                    pt.co=(*p3,1)
                    pt.radius=r
            for s in (-1,1):
                for j in range(21):
                    q=rng.uniform(-.004,.003)
                    strand=rod('Moustache',[(.107,s*.003,.064+q),(.115,s*.012,.059+q),(.108,s*.021,.051+q),(.099+q,s*.028,.041+q)],.0013,hair,face)
                    strand.data.splines[0].points[-1].radius=.13
        head.shape_key_add(name='Rest')
        blink=head.shape_key_add(name='Lids')
        for j in np.flatnonzero((abs(side-eye)<.0165)&(abs(z-.117)<.0098)&(x>.082)):
            w=max(0,1-((side[j]-eye)/.017)**4)
            blink.data[j].co.z+=(.1157-z[j])*w
            blink.data[j].co.x+=.0021*w
        for mid in [26+13*i,123+7*i]:
            for at,value in [(-3,0),(0,.97),(1,.94),(4,0)]:key(blink,'value',value,mid+at)
        if role in ('Hansom driver','Tally clerk','Partner','Solicitor'):
            voice=head.shape_key_add(name='Under the rain')
            for j in np.flatnonzero((x>.01)&(z<.052)):
                w=np.clip((.052-z[j])/.009,0,1)*max(0,x[j]-.017)*11
                voice.data[j].co.z-=.0056*w
                voice.data[j].co.x-=.0017*w
            for frame in shutter_frames():
                seconds=frame/24
                cue=3.5 if i==1 else 1.18
                move=exp(-((seconds-cue)/1.114)**4)*(.467+.284*sin(seconds*24.81)+.168*sin(seconds*13.4))
                key(voice,'value',move,frame)
