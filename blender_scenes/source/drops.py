"""Sparse ballistic particles. Birth times span the actual edit including shutter handles."""
from stage import *

def spray(name,parent,events,mat,gravity=(0,0,-9.81)):
    # Rows are release point, velocity, time of release, time in air and sphere radius.
    a=np.asarray(events,dtype='f')
    ob=mesh(name,a[:,:3],[],None,parent)
    for key,values in [('Velocity',a[:,3:6]),('Birth',a[:,6]),('Flight',a[:,7]),('Radius',a[:,8])]:
        vec3=values.ndim==2
        attr=ob.data.attributes.new(key,'FLOAT_VECTOR' if vec3 else 'FLOAT','POINT')
        attr.data.foreach_set('vector' if vec3 else 'value',values.copy().ravel())
    ob.visible_shadow=False
    ob.visible_diffuse=False
    tree=D.node_groups.new(name,'GeometryNodeTree')
    tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def gn(kind,x,y):
        n=tree.nodes.new(kind)
        n.location=(x,y)
        return n
    source=gn('NodeGroupInput',-320,640)
    index=gn('GeometryNodeInputIndex',-300,510)
    ids=gn('GeometryNodeSetID',-60,640)
    link=tree.links.new
    link(source.outputs[0],ids.inputs['Geometry'])
    link(index.outputs[0],ids.inputs['ID'])
    time=gn('GeometryNodeInputSceneTime',-1250,45)
    def field(label,x,y):
        n=gn('GeometryNodeInputNamedAttribute',x,y)
        n.data_type='FLOAT_VECTOR' if label=='Velocity' else 'FLOAT'
        n.inputs['Name'].default_value=label
        return n.outputs['Attribute']
    age=mathnode(tree,'SUBTRACT',time.outputs['Seconds'],field('Birth',-1250,-110))
    age.node.location=(-999,44)
    live=mathnode(tree,'GREATER_THAN',age,0)
    live.node.location=(-721,-139)
    valid=mathnode(tree,'LESS_THAN',age,field('Flight',-1000,-358))
    valid.node.location=(-722,-382)
    mask=mul(tree,live,valid)
    mask.node.location=(-430,-200)
    vp=vec(tree,'SCALE',field('Velocity',-999,362),age)
    vp.node.location=(-716,356)
    dt=mul(tree,age,age)
    dt.node.location=(-719,112)
    acc=vec(tree,'SCALE',tuple(i*.5 for i in gravity),dt)
    acc.node.location=(-427,115)
    delta=vec(tree,'ADD',vp,acc)
    delta.node.location=(-33,297)
    move=gn('GeometryNodeSetPosition',193,640)
    link(ids.outputs[0],move.inputs['Geometry'])
    link(delta,move.inputs['Offset'])
    ico=gn('GeometryNodeMeshIcoSphere',-47,-415)
    ico.inputs['Radius'].default_value=1
    ico.inputs['Subdivisions'].default_value=1
    shade=gn('GeometryNodeSetShadeSmooth',173,-413)
    link(ico.outputs[0],shade.inputs['Geometry'])
    material=gn('GeometryNodeSetMaterial',391,-413)
    link(shade.outputs[0],material.inputs['Geometry'])
    material.inputs['Material'].default_value=mat
    instances=gn('GeometryNodeInstanceOnPoints',657,640)
    link(move.outputs[0],instances.inputs['Points'])
    link(mask,instances.inputs['Selection'])
    link(material.outputs[0],instances.inputs['Instance'])
    link(field('Radius',352,13),instances.inputs['Scale'])
    link(instances.outputs[0],gn('NodeGroupOutput',919,640).inputs[0])
    ob.modifiers.new(name,'NODES').node_group=tree
    return ob
