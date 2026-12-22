"""Convert the original instance transforms and triangle buffers into editable meshes."""
from stage import *

@lru_cache(None)
def primitive(kind,n):
    if kind==0:
        return (np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                          [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5,
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], [False]*6)
    v=[]; f=[]
    if kind in (1,4):
        for j in range(n//2+1):
            a=pi*(2*j/n-.5)
            v.extend((cos(a)*cos(i*tau/n),cos(a)*sin(i*tau/n),sin(a)) for i in range(n))
    else:
        for z in (-.5,.5):v.extend((cos(i*tau/n),sin(i*tau/n),z) for i in range(n))
    for i in range(len(v)-n):
        j=i+1 if (i+1)%n else i+1-n
        f.append((i,j,j+n,i+n))
    smooth=[True]*len(f)
    if kind in (2,3):
        f.extend([tuple(reversed(range(n))),tuple(range(n,n*2))]);smooth.extend([False]*2)
    return np.array(v),f,smooth

def cast(name,materials,parent,remap=None):
    a=np.load(assets/(name+'.npz'))
    points=[]; faces=[]; colors=[]; indices=[]; smooth=[]
    mids={}; off=0
    for k in a.files:
        if k=='raw':continue
        for row in a[k]:
            p=row[:3]; axis=row[3:12].reshape(3,3); c=row[12:15]; m=int(row[15])
            if remap:m=remap(int(k),p,axis,c,m)
            if m is None:continue
            n=12 if k=='3' else (64 if np.linalg.norm(axis[0])>.35 else 24)
            if k=='4':n=14
            v,f,s=primitive(int(k),n)
            points.append(v@axis+p)
            faces.extend(tuple(i+off for i in poly) for poly in f)
            smooth.extend(s)
            colors.extend([c]*len(f)); indices.extend([mids.setdefault(m,len(mids))]*len(f))
            off+=len(v)
    raw=a['raw']
    if len(raw):
        verts=raw[:,:3].reshape(-1,3,3)
        for tri,r in zip(verts,raw[::3]):
            c=r[6:9];m=int(r[9])
            if remap:m=remap(5,tri.mean(axis=0),None,c,m)
            if m is None:continue
            points.append(tri)
            faces.append((off,off+1,off+2));off+=3
            colors.append(c); indices.append(mids.setdefault(m,len(mids)));smooth.append(False)
    o=mesh(name,np.concatenate(points),faces,None,parent)
    for m in mids:o.data.materials.append(materials.get(m,materials[0]))
    o.data.polygons.foreach_set('material_index',np.array(indices,np.int32))
    o.data.polygons.foreach_set('use_smooth',np.array(smooth,bool))
    att=o.data.attributes.new('Pigment','FLOAT_VECTOR','FACE')
    att.data.foreach_set('vector',np.ascontiguousarray(np.array(colors)**2.2,dtype='f').ravel())
    return o

def finish(name,rough,metal,coat=0,fade=1,grit=.25,scale=4):
    m=plain(name,'ffffff',rough,metal,coat)
    t=m.node_tree
    b=shader(m)
    a=node(t,'Attribute');a.attribute_name='Pigment'
    p=coord(t)
    n=noise(t,p,scale,5,.61)
    pitting=noise(t,p,scale*29,3)
    mottled=bias(t,n,grit*3,1-grit*1.5)
    col=vec(t,'SCALE',a.outputs['Vector'],mul(t,mottled,fade))
    connect(t,b.inputs['Base Color'],col)
    connect(t,b.inputs['Roughness'],bias(t,add(t,n,pitting),.32,rough-.32,True))
    connect(t,b.inputs['Normal'],node(t,'Bump',Height=add(t,n,pitting),Distance=.002,Strength=.44).outputs[0])
    return m

def transport():
    brass=finish('Buffed brass',.31,.88,.08,.76,.26)
    iron=finish('Pitted steel',.47,.76,.12,1,.51)
    varnish=finish('Varnished planks',.48,.14,.27,.8,.47)
    paint=finish('Steam enamel',.32,.35,.4,.65,.29)
    tar=finish('Soot and tar',.69,.14,.0,.65,.52)
    return {0:iron,1:varnish,2:brass,4:glow('Port lights',(1,.467,.147),2.8),
            5:glow('Running lights',(1,.52,.18),19),6:iron,7:glow('Red marker',(1,.075,.01),8),
            9:tar,10:tar,13:finish('Machined nickel',.27,.86,.12,1,.41),
            14:paint,15:tar,16:glow('Headlight',(1,.67,.31),44),
            17:plain('Smoked glass','22303b',.11,.54),18:plain('Worn rope','d8c59e',.67)}

