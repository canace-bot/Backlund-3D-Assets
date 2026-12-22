"""Fit the loose locks to the animated coat using the nearest original hair weights."""
from stage import *
from mathutils.kdtree import KDTree
def comb(body,arm):
    hair=body.data.materials[1]
    coat=body.data.materials[0]
    for mat in (hair,coat):
        t=mat.node_tree
        b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
        p=coord(t)
        film=noise(t,p,38,4)
        connect(t,b.inputs['Roughness'],bias(t,film,.357,.211 if mat==coat else .283))
        b.inputs['Coat Weight'].default_value=.074
        b.inputs['Coat Roughness'].default_value=.292
    ids=set()
    for face in body.data.polygons:
        if face.material_index==1 and face.center.z>1.061 and face.center.y<.421:
            ids.update(face.vertices)
            face.flip()
    # Comb the mane over the camera side of the neck.
    for j in ids:
        v=body.data.vertices[j]
        v.co.x=-v.co.x
    body.data.update()
    seeds=random.Random(6698)
    uniform=seeds.uniform
    verts=[]
    faces=[]
    roots=[]
    wind=[]
    for j in range(542):
        a=uniform(0,1)
        phase=uniform(0,tau)
        thick=uniform(.00077,.0046) if j<439 else uniform(.0021,.0067)
        alpha=uniform(.59,1.19)
        curl=uniform(.004,.023)
        tail=j>=317
        if tail:
            start=uniform(.042,.173)
            length=uniform(.919,1.39)
            phi=uniform(0,tau)
            spread=uniform(.391,1.08)
        else:
            h=1.718+.561*a
            y=np.interp(h,[1.718,1.836,1.96,2.04,2.19,2.255,2.279],[-.268,-.332,-.364,-.458,-.573,-.697,-.838])
            down=uniform(.231,.561)
            length=uniform(.196,.428)
        for u in np.linspace(0,1,17):
            wave=sin(13.8*u+phase)
            if tail:
                x=cos(phi)*start*sin(pi*u**.72)+curl*u*wave
                y=1.007+.125*sin(u*pi)+spread*.143*sin(phi)*sin(pi*u**.662)+u*curl*wave
                z=1.496-u*length-.017*wave*u
                w=Vector((.009*u,.04*u,.076*u*u))
            else:
                lift=.064*alpha*sin(5.73*u)*exp(-u*2.73)
                x=-.01-.197*(1-exp(-u*5))*alpha+u*curl*wave
                z=h+lift-down*u**1.82+.017*sin(u*12.41+4.18*a)*u
                w=Vector((-.023*u*u,.039*u,.062*u*u))
            pt=Vector((x,y if tail else y+length*u+u*wave*curl,z))
            i=len(verts)
            edge=Vector((.317,1,.716-.437*wave))*thick*(1.043-u**1.31)
            verts.extend((pt-edge,pt+edge))
            roots.append((pt,tail))
            off=phase*.152+2.79*u+2.18*a
            wind.extend([(w*sin(off),w*cos(off))]*2)
            if u:faces.append((i-2,i-1,i+1,i))
    m=plain('Horsehair','1c1514',.491,.018,.074)
    mat=shader(m)
    mat.inputs['Sheen Weight'].default_value=.157
    locks=mesh('Loosened strands',verts,faces,m,arm,smooth=True)
    maps=[]
    allhair={i for q in body.data.polygons if q.material_index==1 for i in q.vertices}
    for tail in (False,True):
        tree=KDTree(len(allhair))
        for i in allhair:
            v=body.data.vertices[i]
            if (tail and v.co.y>.87) or (not tail and v.co.z>1.339 and -.99<v.co.y<.327):
                tree.insert(v.co,i)
        tree.balance()
        maps.append(tree)
    groups=[locks.vertex_groups.new(name=g.name) for g in body.vertex_groups]
    for j,(v,tail) in enumerate(roots):
        idx=maps[int(tail)].find(v)[1]
        for g in body.data.vertices[idx].groups:
            groups[g.group].add([2*j,2*j+1],g.weight,'REPLACE')
    locks.modifiers.new('Follow the coat','ARMATURE').object=arm
    locks.shape_key_add(name='Still air')
    for j in (0,1):
        shape=locks.shape_key_add(name='Slipstream',from_mix=False)
        shape.slider_min=-1
        for p,w in zip(shape.data,wind):p.co+=w[j]
        for f in shutter_frames():
            t=(f-1)/24
            key(shape,'value',.612*sin(17.31*t+1.571*j)+.377*sin(8.141*t+1.571*j),f)
