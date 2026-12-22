"""Film-specific poses over the approved fixed street. Resting geometry remains independently rebuildable."""
from coal import *
from bk_eastyard import *
def animate(s,m,t):
    # Subdued work cycles. Hands and attached wet cloth use one displacement field.
    def wash(u):return sin(u*4.117+.39)*.082+.017*sin(u*8.234+.715)
    def scrub(u):return sin(u*3.52+2.157)*.091+.009*sin(u*7.04+.91)
    def press(u):return -.5+.5*cos(u*3.639-.698)
    # Workers' postures are fitted to the boards, table and cast-iron pump, not generic passers-by.
    def handwork(x,y,a,coat,apron,reach,tilt=.31,skirt=True):
        f=V([cos(a),sin(a),0.]);g=V([-sin(a),cos(a),0.]);up=V([0.,0.,1.])
        def here(dx,dy,z):return P(x,y,.143)+dx*f+dy*g+z*up
        k=0 if x<0 and y<27 and skirt else (1 if x>0 else (2 if skirt else 3))
        delta=[wash(t),press(t),scrub(t),0.][k]
        force=[delta*.64,delta*.064,-delta*.5,0.][k]
        tilt+=force
        bob=[delta*.45,delta*.059,delta*.56,0.][k]
        tail=-.093 if skirt else .011
        def shell(rows,c):
            prev=None
            for z,half,width,b in rows:
                R=[here(half*cos(k*pi/6.)+b,width*sin(k*pi/6.),z) for k in range(12)]
                if prev:
                    for j in range(12):m.q(prev[j-1],prev[j],R[j],R[j-1],c)
                prev=R
        for sg in [-1,1]:
            s.sphere(here(sg*.071,.119*sg,.071),(.151,.073,.079),COAL,11,zrot(a),True)
            if not skirt:s.line(here(sg*.071,.114*sg,.102),here(.021,.089*sg,.886),.084,COAL,11)
        if skirt:shell([(.104,.286,.294,tail),(.174,.311,.312,tail),(.382,.231,.248,-.022),(.937,.157,.188,.006)],coat)
        shell([(.82,.174,.176,.017),(.994,.129,.149,.039),(1.152,.17,.206,tilt*.45),(1.322+bob,.146,.23,tilt),(1.41+bob,.116,.128,tilt+.038)],coat)
        # Apron and waist tie.
        for i in range(6):
            def p(k,v):
                w=(k-3)/3
                return here((.173+.052*v)+.028*cos(k*2.2),w*(.133+.047*v),.973-v*.589)
            m.q(p(i,0.),p(i+1,0.),p(i+1,1.),p(i,1.),apron)
        for j in (-1,1):
            shoulder=here(tilt,.201*j,1.312+bob)
            hand=P(*reach[int(j==1)])
            if k==0:hand+=V([.018*sin(t*4.117),delta*.64,delta])
            if k==1:hand+=V([-.073*sin(t*3.639-.698)*j,-.156*sin(t*3.639-.698),.026*delta])
            if k==2:hand+=V([.008*sin(t*3.52),delta*.62,delta])
            elbow=.53*shoulder+.47*hand-.106*f+.074*j*g-.079*up
            s.line(shoulder,elbow,.084,coat,10)
            s.sphere(elbow,.081,coat,10,low=True)
            s.line(elbow,hand,.059,'AE8365',11)
            s.line(elbow,.61*elbow+.39*hand,.074,apron,10)
            s.line(.612*elbow+.388*hand,.57*elbow+.43*hand,.081,apron,10)
            s.sphere(hand,(.053,.043,.057),'A97E5E',11)
            s.sphere(hand-.035*f+.019*g+j*.025*g,.024,'A87A5A',11,low=True)
            s.sphere(elbow-.014*f,.083,coat,10,low=True)
        s.sphere(here(tilt+.131,.0,1.451+bob),(.115,.108,.144),'916E56',11,zrot(a),True)
        s.sphere(here(tilt+.067,.0,1.523+bob),(.136,.117,.127),'514132',10,zrot(a),True)
        s.sphere(here(tilt+.131,.0,1.579+bob),(.134,.132,.083),apron,31,zrot(a))
        s.sphere(here(tilt+.071,.0,1.479+bob),(.119,.123,.122),apron,31,zrot(a),True)
        s.sphere(here(tilt+.215,.0,1.446+bob),(.061,.067,.06),'A27B5C',11,zrot(a))
        if skirt:s.sphere(here(tilt-.031,.0,1.51+bob),.091,'382E2A',10,low=True)
    handwork(-4.162,24.309,pi*.5,'704236','AB9A79',[(-3.985,25.189,1.022),(-4.304,25.161,.986)])
    handwork(2.151,24.23,pi*.5,'355656','A5977C',[(2.386,25.056,1.406),(1.97,25.11,1.469)],.28)
    handwork(-.606,21.970,-2.09,'453F38','705942',[(-.97,21.437,1.463),(-1.017,21.43,1.56)],.11,False)
    handwork(-4.06,28.384,-pi*.5,'5A3D3B','876B4D',[(-4.26,27.85,1.14),(-4.03,27.857,1.177)])
    for k in range(8):
        def q(j,h):return P(-4.31+j*.048+.018*sin(t*4.117),25.211-h*.265+.026*sin(j*2.776)+wash(t)*.64*(1.-.65*h),1.07-.384*h-.036*sin(j*.522+1.32*h)+wash(t)*(1.-.62*h))
        m.q(q(k,0),q(k,1.),q(k+1,1.),q(k+1,0.),'BBAA89')
    for z in [1.207,1.368]:box(s,2.149,25.129,z,.728,.434,.126,'B6AA98',10)

@lru_cache(1)
def scene():
    s=Shapes();m=craft.Mesh()
    floorplate(s,m);washing(s,m);domestic(s,m);folded_textiles(s,m)
    return s.freeze(),m.packed()
def fixed(s):
    for a,b in zip(s.parts,scene()[0]):a.extend(b)
def mesh():return scene()[1]
@lru_cache(3)
def work(t):
    s=Shapes();m=craft.Mesh();animate(s,m,t)
    return s.freeze(),m.packed()
def moving(s,t):
    for q,w in zip(s.parts,work(t if 46<=t<54 else 0.)[0]):q.extend(w)
def move_mesh(t):return work(t if 46<=t<54 else 0.)[1]

