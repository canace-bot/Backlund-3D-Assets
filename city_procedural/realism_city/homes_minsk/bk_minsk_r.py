"""Minsk Street, No. 15. Independent 3D reconstruction for Backlund.
Source: WebNovel Chapter 216, first public paragraphs: address and breakfast.
No specific floor plan, street geometry, props or furnishing are asserted canon.
Units: metres, grid north +Y. All modelling is local to the front wall of No. 15.
"""
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(BASE/'edit'))
from coal import Shapes,np,pi,tau,cos,sin,V,atan2,sqrt,lru_cache,random,rgb,zrot,xrot,yrot
from bk_arch import Face,Mesh,box,bar,pipe,ball,cyl,pt,rz,rx,ry,Z
X,Y=-194.,414.
WORLD=V((X,Y,0.))
FLOOR=.583
PANE=('313432',38);DULL=('252724',38)
ZINC=('525D5F',32);WET=('303438',13);IRON=('383836',32);DARK=('292926',15)
GOLD=('B18B56',39);BRIGHT=('D0B280',39);DULLGOLD=('89693C',39)
PINE=('37504A',34);TWIG=('63563D',33);LIME=('B5A68E',37);EDGE=('BCA98C',37)
ASH=('988674',37);SLAB=('756E63',37);FLINT=('605A54',0);TILE=('50565C',9)
MUD=('524638',0);STONE=('766D5F',24);SETTS=('716555',19)
BRICK=('985D42',35);CLAY=('795445',35);RUSSET=('855842',35);JOINT=('8F8372',0)
OAK=('87563A',33);POLISH=('78472B',34);WOOD=('613C2B',33);WALNUT=('513227',33);EBONY=('372923',34)
CREAM=('B7AC94',34);LEAF=('666F54',31);PAPER=('B3A68F',36);BONE=('E2D8BF',14)
VELVET=('6A3932',31);COAL=('272426',15);INK=('40342D',36)
LIGHT=('D3A66B',4);LAMP=('B98C58',4);FIRE=('B9592C',7)
def B(s,x,y,z,w,d,h,c,a=0):box(s,(x,y,z),(w,d,h),c,a)
def F(s,m,x=0,y=0,a=0,z=0):return Face(s,m,(x,y,z),a)
def tone(c,k=1,offset=0):
    return (''.join('%02X'%max(5,min(255,int(v*k+offset))) for v in bytes.fromhex(c[0])),c[1])
def oval(s,p,r,c,a=0):s.sphere(p,r,*c,rz(a),True)
def loop(s,p,r,e,c,R=None,n=18,a=0,b=tau):s.loop(V(p),r,e,*c,R,n,a,b)
def ribbon(m,L,R,c):
    for a,b,d,e in zip(L,L[1:],R,R[1:]):m.q(a,d,e,b,c)
def tube(s,pts,r,col):
    for a,b in zip(pts,pts[1:]):pipe(s,a,b,r,col)
def arc(s,p,r,a,b,t,c,R=rx(pi*.5),n=14):
    tube(s,[V(p)+R@V((r*cos(q),r*sin(q),0.)) for q in np.linspace(a,b,n+1)],t,c)
def inset(f,x,h,d,w,H,c,b=.009,depth=.027):
    # Small bevelled fitting: four turned-back faces, mitred at the corners.
    def corners(t,v):return [f.P(x+u*(.5*w-t),h+k*(.5*H-t),d+v) for u,k in ((-1,-1),(1,-1),(1,1),(-1,1))]
    outer=corners(0,-depth);inner=corners(b,0.)
    for j in range(4):f.m.q(outer[j-1],outer[j],inner[j],inner[j-1],tone(c,(1.02,.88,.93,1.08)[j]))
    f.m.q(*inner,c)
def pad(m,p,w,b,h,c,r=.011,a=0):
    # Eased worn edge for desk tops, steps, threshold and wall stones.
    x,y,z=p;R=rz(a)
    def corners(g,v):
        rect=((-w*.5+g,-b*.5+g),(w*.5-g,-b*.5+g),(w*.5-g,b*.5-g),(-w*.5+g,b*.5-g))
        return [V((x,y,z))+R@V((u,q,v)) for u,q in rect]
    lo=corners(0,-h*.5);hi=corners(0,h*.5-r);top=corners(r,h*.5)
    for i in range(4):
        m.q(lo[i-1],lo[i],hi[i],hi[i-1],tone(c,.91))
        m.q(hi[i-1],hi[i],top[i],top[i-1],tone(c,1.064))
    m.q(*top,c);m.q(*reversed(lo),tone(c,.68))
def weather_wall(f,x0,x1,z0,z1,shade,seed,drains=(),sills=()):
    # Alternating courses: 10mm beds and perps, individually chipped arrises,
    # 4-15mm proud of an actual backing. Dampness follows sill ends and drain.
    rng=random.Random(seed)
    f.B((x0+x1)*.5,(z0+z1)*.5,-.146,x1-x0,z1-z0,.282,JOINT)
    step=.078;bond=.235
    for row in range(int(np.ceil((z1-z0)/step))):
        h=z0+row*step;H=min(z1-h,step)-.009
        if H<.019:continue
        u=x0-(row%2)*bond*.5
        while u<x1:
            a=max(u,x0)+.0045;b=min(u+bond,x1)-.0045
            u+=bond
            if b-a<.033:continue
            x=(a+b)*.5;v=h+.039
            dark=1.
            for q,lip in drains:
                if v<lip:
                    spread=.112+.054*(1+sin(v*5.46))+.213/(1.+v*4.)
                    dark-=.37*np.exp(-((x-q+.024*sin(v*9.))*1./spread)**2)
            for q,lip in sills:
                delta=lip-v
                if .0<delta<1.33:
                    dark-=.33*np.exp(-((x-q-.03*sin(7.119*delta))/(.129-.043*delta))**2)*(1.-delta/1.33)
            col=tone((shade[0],35.1),float(max(.52,dark))*rng.uniform(.84,1.157))
            r=rng.uniform(.002,.0067)
            d=rng.uniform(.004,.015)
            # Avoid a repetitive perfect grid of flat normals.
            delta=rng.uniform(-.0021,.002)
            edge=[f.P(U,VV,-.006) for U,VV in [(a,v-H*.5),(b,v-H*.5),(b,v+H*.5),(a,v+H*.5)]]
            face=[f.P(U,VV,d+k*delta) for U,VV,k in [(a+r,v-H*.5+r,1),(b-r,v-H*.5+r,-1),(b-r,v+H*.5-r,-1),(a+r,v+H*.5-r,1)]]
            for i in range(4):f.m.q(edge[i-1],edge[i],face[i],face[i-1],tone(col,(.88,.79,.89,1.02)[i]))
            f.m.q(*face,col)
def glass(f,x,z,d,w,h,k,strong=False):
    # Imperfect rolled sheet: a slow bow with much smaller draw streaks.
    nx,ny=(8,9) if strong else (4,6)
    prev=[]
    for i in range(ny+1):
        row=[];v=i/ny
        for j in range(nx+1):
            u=j/nx
            g=sin(pi*u)*sin(pi*v)*(.00148*cos(4.7*v+2.78*u+k)+.00031*sin(13.*u+1.9*v+k)+.00021*cos(8.9*v+1.7*k))
            row.append(f.P(x+w*(u-.5),z+h*(v-.5),d+g))
        if prev:ribbon(f.m,row,prev,tone(PANE,.889+.127*sin(k+1.36)))
        prev=row
def pane(f,x,z,w,h,opened=0,j=0,warm=False,strong=False,c=CREAM):
    # Upper and lower sashes slide on separate rails, not through the same plane.
    for side in (-1,1):
        f.B(x+side*w*.5,z,-.039,.076,h+.083,.179,c)
        f.B(x+side*(w*.5+.04),z,.026,.029,h+.09,.041,tone(c,.72))
    for part in (0,1):
        H=.503*h
        q=z+(part-.5)*.498*h+opened*(1-part);d=-.118+.069*part
        for side in (-1,1):
            f.B(x+side*(w*.5-.055),q,d,.058,H,.057,c)
            f.B(x,q+side*(.5*H-.034),d,w-.079,.071,.063,c)
            f.B(x,q+side*(.5*H-.069),d+.019,w-.052,.014,.024,tone(c,.87))
        f.B(x,q,d,.029,H-.083,.034,c)
        f.B(x,q,d,w-.079,.025,.031,c)
        if part or opened<.1:
            for a in (-1,1):
                for b in (-1,1):
                    u=x+a*w*.237;t=q+b*H*.22
                    if warm:f.B(u,t,d-.012,w*.47,H*.427,.015,('977347',4))
                    else:glass(f,u,t,d-.009,w*.47,H*.43,j*2.16+a*1.29+b*.79+part,strong)
        # The raised sash still carries its upper glass where it overlaps the fixed half.
    if strong:
        for u in (-.28,.28):
            f.B(x+u*w,z-.5*h+opened+.048,-.153,.081,.037,.062,GOLD)
def window(f,x,z,w,h,n,bright=False,deep=False,c=CREAM):
    # Stepped stone reveals; putty fillet and a slightly projecting weather lip.
    base=f.sub(x,z,.298 if deep else .202)
    for sign in (-1,1):
        base.B(sign*(w*.5+.076),0,-.072,.154,h+.217,.327,ASH)
        base.B(sign*(w*.5+.122),0,.113,.055,h+.139,.068,EDGE)
    pane(base,0,0,w,h,0,n,bright,deep,c)
    base.B(0,-h*.5-.079,.052,w+.44,.154,.507,LIME)
    base.B(0,-h*.5-.167,.153,w+.321,.041,.143,ASH)
    for j in (-1,1):base.B(j*w*.363,-h*.5-.205,.044,.174,.156,.23,ASH)
    base.B(0,h*.5+.056,-.089,w+.338,.171,.316,ASH)
    inset(base,0,h*.5+.084,.113,w+.387,.174,LIME,.009,.056)
    if deep:
        for j in range(7):
            a=(j-3)*.145
            base.B(a*w,.5*h+.192,.075,w*.139,.078,.163,tone(ASH,1.+.08*sin(j*4.)))
def downpipe(f,x,h,wet=False):
    f.T(x,h*.5+.222,.146,.054,h-.497,IRON)
    for z in np.arange(.47,h-.07,1.74):
        f.T(x,z,.146,.067,.062,IRON)
        f.B(x,z-.047,.059,.207,.033,.088,ZINC)
        for a in (-1,1):f.C(x+a*.081,z-.054,.106,.011,.017,DULLGOLD)
    f.L((x,.583,.145),(x,.501,.381),.104,IRON)
    f.T(x,.51,.381,.058,.096,ZINC)
    f.T(x,.462,.381,.045,.008,DARK)
    f.B(x,h-.118,.156,.276,.246,.262,IRON)
    f.B(x,h-.018,.193,.343,.058,.328,ZINC)
    if wet:
        f.B(x,.165,.482,.337,.017,.369,DARK)
        for i in range(7):f.B(x+(i-3)*.042,.176,.486,.019,.011,.351,IRON)
def roof(s,m,x,w,y,d,z,r,c,flues):
    for side in (-1,1):
        slope=atan2(r,.5*d);length=sqrt(.25*d*d+r*r)
        s.box((x,y+d*(.5+side*.25),z+.5*r),(w+.031,length+.284,.149),*TILE,rx(-side*slope))
        same=y+d*(.5+side*.5)
        B(s,x,same,z-.219,w+.043,.198,.296,ASH)
        B(s,x,same+.117*side,z-.138,w+.038,.23,.091,LIME)
        pipe(s,(x-w*.5,same+.214*side,z-.197),(x+w*.5,same+.214*side,z-.197),.061,IRON)
        m.tri((x+w*.5*side,y,z-.13),(x+w*.5*side,y+d,z-.13),(x+w*.5*side,y+.5*d,z+r),c)
        for j in range(16):
            u=(j/15-.5)*(w-.25)
            B(s,x+u,same+.084*side,z-.385,.135,.186,.141,ASH)
    pipe(s,(x-w*.5,y+d*.5,z+r+.075),(x+w*.5,y+d*.5,z+r+.075),.099,ZINC)
    for k,a in enumerate(flues):
        p=y+.514*d+(-1)**k*.262;h=z+r+.788+.289*sin(4.2*a)
        B(s,a,p,.5*(h+z),1.228,.718,h-z,c)
        B(s,a,p,h,1.434,.885,.116,ASH)
        for j in (-.393,0,.393):
            m.lathe((a+j,p,h),[(.0,.157,None),(.194,.166,CLAY),(.691,.113,BRICK),(.768,.136,CLAY),(.838,.14,CLAY),(.846,.088,CLAY),(.832,.006,COAL)],12)

GREEN=('35483C',34)
def bay(s,m):
    # The polygonal wall bears directly on the forward plinth. The sill is
    # entirely outboard of the desk and does not traverse the room.
    x=-1.43;fr=-1.021
    path=[(-3.43,.0),(-2.652,fr),(-.208,fr),(.57,.0)]
    for k,(a,b) in enumerate(zip(path,path[1:])):
        L=np.linalg.norm(V(a)-b);ang=atan2(b[1]-a[1],b[0]-a[0])
        f=F(s,m,(a[0]+b[0])*.5,(a[1]+b[1])*.5,ang)
        weather_wall(f,-L*.506,L*.506,.194,1.104,BRICK,35+k,sills=((-L*.39,1.19),(L*.409,1.19)))
        for z,d,h,breadth,c in [(.123,-.09,.206,.419,SLAB),(.36,-.076,.101,.319,ASH),
             (1.094,-.069,.143,.481,ASH),(1.184,-.072,.081,.558,EDGE),
             (3.269,-.056,.254,.378,CREAM),(3.398,.039,.094,.526,ASH),(3.47,.068,.058,.54,LIME)]:
            f.B(0,z,d,L+.114,h,breadth,c)
        for u in (-1,1):
            f.B(L*.423*u,1.033,.105,.159,.218,.137,LIME)
            f.B(L*.459*u,2.163,-.108,.126,1.945,.269,CREAM)
            f.B(L*.46*u,2.203,.031,.079,1.665,.051,tone(CREAM,.924))
        if k==1:
            # Fully raised lower sash, allowing a view into the working room.
            pane(f,0,2.184,L-.176,1.943,.87,13,False,True)
            f.B(0,3.303,.153,L-.159,.057,.039,TWIG)
            for q in range(15):f.B((q-7)*.155,3.376,.183,.084,.088,.127,CREAM)
        else:pane(f,0,2.184,L-.157,1.943,0,17+k,False,True)
    for x0,y0 in path:
        cyl(s,(x0,y0,2.216),.104,1.977,LIME)
        for q,r,h in [(1.22,.151,.115),(1.308,.127,.079),(3.121,.133,.086),(3.182,.156,.047)]:
            cyl(s,(x0,y0,q),r,h,EDGE)
    # Zinc-sheet canted cap and projecting drip, not a horizontal shelf.
    A,B1,C,D=[V((a,b,3.512)) for a,b in path]
    A[0]-=.189;D[0]+=.189
    B1+=V((-.126,-.276,0));C+=V((.126,-.276,0))
    F1=V((-2.558,.087,3.918));G=V((-.31,.087,3.918))
    m.tri(A,B1,F1,TILE);m.q(B1,C,G,F1,TILE);m.tri(C,D,G,TILE)
    for j in range(6):bar(s,B1+(C-B1)*j/5,F1+(G-F1)*j/5,.025,ZINC)
    for a,b in ((A,B1),(B1,C),(C,D),(B1,F1),(C,G),(F1,G)):bar(s,a,b,.04,IRON)
    # The bay is open all the way back to its jambs: continuous floor and blind edge.
    for a,b in zip(path,path[1:]):
        m.tri((*a,FLOOR),(*b,FLOOR),(-1.433,.291,FLOOR),WOOD)
        m.tri((*a,3.366),(*b,3.366),(-1.433,.207,3.366),CREAM)
    # Pleats follow a real bowed cotton selvedge. Unequal binding and held-back widths.
    pipe(s,(-3.53,.182,3.311),(.653,.182,3.311),.025,DULLGOLD)
    for sg in (-1,1):
        prev=None
        for k in range(29):
            v=k/28;row=[]
            for j in range(29):
                u=j/28;t=cos(13*pi*u+.274*sin(4.3*v))
                w=.879-.467*sin(2.739*v)+.21*v*v+.12*(sg>0)
                xq=x+sg*(2.04-u*w-.048*t+.019*sin(19*v))
                y=.169+.056*t+.038*sin(7*v+sg)+.106*v*v
                z=3.306-2.571*v+.043*sin(29.42*u+sg)*v*v
                row.append(V((xq,y,z)))
            if prev:ribbon(m,prev,row,('8E745B',31) if k in (15,27) else ('AD9C81',31))
            prev=row
        for j in range(6):loop(s,(x+sg*(2.-j*.161),.186,3.303),.039,.004,DULLGOLD,ry(pi*.5),10)
def door15(s,m):
    f=F(s,m,2.08,0)
    # Set into a round-headed brick entrance, with an actual arched fanlight.
    for k in (-1,1):
        f.B(.705*k,1.739,.034,.135,2.356,.418,ASH)
        f.B(.636*k,1.723,-.065,.077,2.273,.23,PINE)
        f.B(.684*k,1.697,.255,.084,2.168,.046,EDGE)
        f.B(.698*k,.774,.089,.198,.412,.418,SLAB)
        f.B(.685*k,2.837,.009,.203,.148,.568,LIME)
    oz=2.891
    for j in range(17):
        a=j*pi/17;b=(j+1)*pi/17
        f.band(0,oz,.244,.714,.197,EDGE if j!=8 else LIME,1,a+.004,b-.004,.538,ASH)
        f.m.tri(f.P(0,oz,-.126),f.P(.629*cos(a),oz+.629*sin(a),-.126),f.P(.629*cos(b),oz+.629*sin(b),-.126),('8B6B4B',4))
        f.m.q(f.P(.802*cos(a),oz+.804*sin(a),.008),f.P(.802*cos(b),oz+.804*sin(b),.008),
              f.P(.802*cos(b),3.801,.008),f.P(.802*cos(a),3.801,.008),BRICK)
    f.band(0,oz,.075,.605,.041,PINE,23,0,pi,.179)
    f.band(0,oz,.079,.201,.034,DULLGOLD,16,0,pi,.044)
    for k in range(1,7):
        a=k*pi/7;f.L((.19*cos(a),oz+.19*sin(a),.059),(.591*cos(a),oz+.591*sin(a),.059),.018,PINE)
    f.B(0,oz,.024,1.263,.121,.31,PINE)
    # Open leaf turns into the hall from a genuine right-hand hinge.
    a=-1.444;hinge=V((2.686,.157,FLOOR));q=hinge+rz(a)@V((-.603,0,0))
    leaf=Face(s,m,q,a)
    leaf.B(0,1.12,0,1.193,2.223,.062,PINE)
    for sg in (1,-1):
        side=Face(s,m,q,a+pi*(sg<0))
        for u in (-.279,.279):
            for h,H in ((.508,.714),(1.574,.962)):
                side.B(u,h,.035,.436,H,.016,tone(PINE,.67))
                inset(side,u,h,.056,.393,H-.049,PINE,.025,.011)
                for v in (-1,1):
                    side.B(u+.215*v,h,.044,.019,H,.023,tone(PINE,1.15))
                    side.B(u,h+.496*H*v,.044,.431,.02,.026,tone(PINE,1.17))
        side.B(0,1.003,.047,.365,.094,.021,DULLGOLD)
        side.B(0,1.007,.063,.303,.042,.024,EBONY)
        # Tarnish remains in the hollows, brass exposed only at touch surfaces.
        u=-sg*.486
        side.B(u,.945,.038,.137,.309,.046,DULLGOLD)
        side.C(u,1.024,.07,.064,.034,GOLD)
        side.C(u,.898,.07,.015,.041,EBONY)
        side.C(u,1.022,.106,.021,.073,BRIGHT)
        ball(s,side.P(u,1.021,.153),.049,BRIGHT)
        for j in range(3):side.T(sg*.581,.232+j*.862,.029,.017,.129,DULLGOLD)
        for i in range(6):side.B(u+.017*sin(i*1.3),1.083+.017*i,.034,.016+.005*i,.007,.003,tone(WOOD,1.36))
    # Oval enamel number plate; no agency sign, just the two raised figures.
    x=-1.022;z=2.127
    f.B(x,z,.038,.522,.424,.111,ASH)
    for d,w,h,c in ((.091,.232,.172,DULLGOLD),(.118,.211,.15,PINE)):
        for j in range(32):
            a=j*tau/32;b=(j+1)*tau/32
            f.m.tri(f.P(x,z,d),f.P(x+w*cos(a),z+h*sin(a),d),f.P(x+w*cos(b),z+h*sin(b),d),c)
            f.m.q(f.P(x+w*cos(a),z+h*sin(a),d),f.P(x+w*cos(a),z+h*sin(a),d-.038),
                  f.P(x+w*cos(b),z+h*sin(b),d-.038),f.P(x+w*cos(b),z+h*sin(b),d),GOLD)
    for u in (-.176,.176):f.C(x+u,z,.122,.011,.014,BRIGHT)
    for dx,pts in [(-.069,[(-.039,.048),(.003,.086),(.003,-.084)]),(-.069,[(-.034,-.084),(.033,-.084)]),
                   (.066,[(.049,.081),(-.041,.081),(-.045,.006),(-.017,.019),(.018,.018),(.046,-.001),(.047,-.042),(.028,-.079),(-.004,-.087),(-.048,-.071)])]:
        for (u,v),(a,b) in zip(pts,pts[1:]):pipe(s,f.P(x+u+dx,z+v,.134),f.P(x+a+dx,z+b,.134),.0097,('DBBA7E',39))
    f.B(-.918,1.621,.051,.133,.242,.126,WALNUT)
    f.C(-.919,1.63,.121,.047,.027,DULLGOLD);f.C(-.919,1.634,.148,.029,.031,BRIGHT)
    # Three shallow steps, scuffed nosings and a narrow stone landing.
    for i in range(3):
        z=.157+.142*(i+1)
        pad(m,(2.08,-1.168+.331*i,z*.5),1.731-.055*i,.345,z,SLAB if i==0 else ASH,.016)
    pad(m,(2.08,-.084,FLOOR*.5),1.613,.543,FLOOR,LIME,.013)
    f.B(0,.582,.039,1.188,.017,.18,DULLGOLD)
    for side in (-1,1):
        x=2.08+side*.846
        for y,z in ((-1.18,.279),(-.246,.58)):
            cyl(s,(x,y,z+.398),.025,.844,IRON);ball(s,(x,y,z+.833),.051,IRON)
            cyl(s,(x,y,z+.046),.067,.081,DARK)
        pipe(s,(x,-1.185,1.102),(x,-.251,1.422),.027,IRON)
        arc(s,(x,-1.167,1.032),.071,pi*.5,pi*1.63,.023,IRON,rz(pi*.5)@rx(pi*.5),11)
    # Small soffit lamp shaded above the lintel.
    f.B(0,3.869,.13,.156,.292,.278,IRON)
    f.L((0,3.98,.13),(0,3.891,.546),.042,IRON)
    m.lathe((2.08,-.536,3.451),[(0,.057,None),(.081,.124,DULLGOLD),(.294,.156,LIGHT),(.346,.196,IRON),(.47,.021,IRON)],6)
    for i in range(6):
        a=i*pi/3;pipe(s,pt((2.08,-.536,3.457),.121,a,.071),pt((2.08,-.536,3.457),.16,a,.297),.011,IRON)
def mainhouse(s,m):
    f=F(s,m)
    for j,(a,b) in enumerate([(-4.22,-3.43),(.57,1.443),(2.717,3.48)]):
        weather_wall(f,a,b,.201,3.854,BRICK,j+217,[(-3.955,7.74),(3.244,7.74)],[(.633,3.241),(-3.45,3.253)])
        B(s,(a+b)*.5,.077,.163,b-a,.393,.304,SLAB)
    weather_wall(f,-3.43,.57,3.391,3.853,BRICK,112)
    weather_wall(f,1.443,2.717,3.693,3.854,BRICK,113)
    # Broken heads over narrower windows, deeper actual reveals. No fictitious sash
    # painted onto a solid plate in front of the ground-floor room.
    weather_wall(f,-4.22,3.48,3.854,4.818,BRICK,59,[(-3.955,7.74),(3.244,7.74)],
              [(-2.724,4.877),(-1.371,4.877),(.999,4.877),(2.351,4.877)])
    landing(s,m)
    B(s,-.37,5.702,.268,7.7,11.47,.571,FLINT)
    for x in (-4.105,3.37):B(s,x,5.786,2.51,.224,11.402,4.632,BRICK)
    B(s,-.37,11.327,2.457,7.69,.272,4.674,CLAY)
    for j,x in enumerate((-2.118,1.676)):
        window(f,x,5.832,1.478,2.071,172+j,j==0,True,PINE)
    B(s,-.37,-.061,3.898,7.709,.219,.092,ASH)
    B(s,-.37,-.107,3.986,7.733,.312,.068,LIME)
    roof(s,m,-.37,7.71,0,11.466,7.921,2.481,BRICK,[-3.424])
    for x in (-3.953,3.244):downpipe(f,x,7.725,True)
    back=F(s,m,-.37,11.483,pi)
    for k,u in enumerate((-2.107,1.843)):
        window(back,u,5.647,1.37,1.766,81+k,k==1)
        if k:window(back,u,2.187,1.851,1.771,98,False)
    bay(s,m);door15(s,m)
SEAT=('735241',34)
def chair(s,m,x,y,a):
    def p(u,v,z):return V((x,y,FLOOR))+rz(a)@V((u,v,z))
    for side in (-1,1):
        for back in (-1,1):
            pipe(s,p(side*.234,back*.233,.012),p(side*.201,back*.191,.451),.026,WALNUT)
            ball(s,p(side*.213,back*.209,.294),(.034,.034,.064),OAK)
        pipe(s,p(side*.202,-.198,.193),p(side*.212,.211,.193),.015,POLISH)
        pipe(s,p(side*.216,.201,.439),p(side*.231,.312,1.024),.022,WOOD)
    pad(m,p(0,0,.459),.494,.469,.063,SEAT,.013,a)
    for k in range(7):
        u=.058*(k-3)
        pipe(s,p(u,.218,.496),p(u,.322-.048*u*u,.932),.012,OAK)
    arc0=[p(u,.333-.94*u*u,.97+.06*cos(7.7*u)) for u in np.linspace(-.249,.249,13)]
    tube(s,arc0,.036,SEAT)
def hearth(s,m):
    x=-2.067;y=4.712
    f=F(s,m,x,y)
    firebox(s,m,x,y)
    f.B(0,FLOOR+.051,.58,1.719,.099,.874,FLINT)
    for side in (-1,1):
        f.B(.72*side,1.284,.38,.231,1.421,.271,WALNUT)
        f.B(.729*side,1.326,.517,.154,1.129,.081,WOOD)
        f.B(.72*side,.726,.453,.249,.243,.233,POLISH)
        f.B(.72*side,1.887,.517,.279,.147,.246,OAK)
        for i in range(7):
            f.B(side*.521,.786+.143*i,.46,.123,.136,.115,('536552' if i%2 else '918963',14))
    f.band(0,1.393,.524,.481,.062,IRON,29,0,pi,.119)
    for z in (1.863,1.977,2.085):f.B(0,z,.449,1.73+(z-1.8)*.81,.097,.452,WOOD)
    f.B(0,2.16,.389,2.098,.079,.723,OAK)
    for t in (.798,1.042):f.L((-.474,t,.723),(.474,t,.723),.029,IRON)
    for i in range(17):f.B((i-8)*.058,.925,.712,.017,.359,.038,IRON)
    for j in range(17):
        c=f.P(.331*cos(6*j),.81+.046*(j%3),.598+.04*sin(8.3*j))
        oval(s,c,(.105,.083,.061),tone(FIRE,.762) if j%5==0 else COAL,j)
    for i in range(3):
        f.L((.823+i*.064,.726,.832),(.941+i*.038,1.443,.709),.014,IRON)
        ball(s,f.P(.941+i*.038,1.456,.708),.026,GOLD)
    # An inexpensive clock and worn nickel candlesticks.
    f.B(0,2.271,.489,.542,.128,.171,EBONY)
    f.C(0,2.436,.484,.226,.188,WALNUT)
    f.C(0,2.436,.585,.192,.083,GOLD)
    f.C(0,2.436,.632,.168,.03,PAPER)
    for k in range(12):
        a=k*pi/6;f.L((.124*cos(a),2.436+.124*sin(a),.651),(.146*cos(a),2.436+.146*sin(a),.651),.008,INK)
    for j,k in ((.01,.113),(-.106,-.035)):f.L((0,2.436,.665),(j,2.436+k,.665),.009,INK)
    for side in (-1,1):
        p=f.P(side*.712,2.205,.454)
        m.lathe(p,[(0,.072,None),(.033,.061,GOLD),(.056,.041,DULLGOLD),(.25,.017,GOLD),(.274,.054,GOLD),(.319,.03,BRIGHT),(.499,.019,PAPER),(.497,.001,INK)],13)
    # Iron-edged shoe mat, ragged fringe nearby.
def cabinet(s,m,x,w,n):
    rng=random.Random(n)
    z=FLOOR
    B(s,x,4.733,z+1.211,w,.098,2.421,EBONY)
    for t in (-1,1):B(s,x+t*.5*w,4.511,z+1.206,.054,.458,2.427,POLISH)
    for row in range(7):
        z0=z+.129+.364*row
        B(s,x,4.492,z0,w+.043,.434,.041,POLISH)
        if row==6:break
        right=x+.5*w-.027
        q=x-.5*w+.034
        if (row+n)%4==0:
            for k in range(3):
                B(s,q+.184,4.474,z0+.064+.061*k,.319,.273,.061,
                  (PAPER,GREEN,VELVET)[k],-.073*k)
            q+=.38
        while q<right-.063:
            b=rng.uniform(.037,.079);h=rng.uniform(.182,.30)
            c=rng.choice([VELVET,WALNUT,GREEN,('685645',31),('323832',31),('45435B',31),WOOD])
            dy=.021*sin(q*35);z1=z0+.025
            B(s,q+.5*b,4.462+dy,z1+.5*h,b,.241,h,c)
            pipe(s,(q+b*.5,4.344+dy,z1),(q+b*.5,4.344+dy,z1+h),b*.471,c)
            for g in (.129,.826):B(s,q+b*.5,4.35+dy-.5*b,z1+h*g,b*.832,.011,.006,DULLGOLD)
            q+=b+.002
    B(s,x,4.488,z+2.447,w+.178,.512,.077,WALNUT)
def study(s,m):
    rng=random.Random(661)
    # Open gap from hall into room, clear width 1.37 m. Hall stairs remain open overhead.
    for a,b in ((.187,2.049),(3.461,4.943)):
        B(s,.873,.5*(a+b),2.162,.143,b-a,3.229,LEAF)
    B(s,.873,2.746,3.335,.143,1.416,.943,LEAF)
    B(s,-1.552,4.937,2.083,5.142,.178,3.447,LEAF)
    B(s,-3.98,2.544,2.168,.089,4.735,3.196,LEAF)
    B(s,3.181,2.597,2.139,.138,4.731,3.24,LEAF)
    for x,y,w,a in ((-1.573,4.821,4.838,0),(-3.922,2.55,4.627,pi*.5),(.795,1.111,1.826,-pi*.5),(.794,4.166,1.418,-pi*.5),(3.081,2.537,4.595,-pi*.5)):
        f=F(s,m,x,y,a)
        f.B(0,1.009,.045,w,.86,.117,WALNUT)
        for z in (.679,1.397,1.46):f.B(0,z,.108,w,.052,.075,POLISH)
        n=int(w/.37)
        for i in range(n):
            u=w*((i+.5)/n-.5)
            inset(f,u,1.038,.124,w/n-.051,.574,WOOD,.023,.029)
        for i in range(14):
            u=(i-6.5)*w/14
            for k in range(5):
                h=1.696+k*.428
                for d in (-1,1):
                    f.L((u,h,.016),(u+.059*d,h+.081,.016),.004,tone(LEAF,1.147))
                    f.L((u+.059*d,h+.081,.016),(u,h+.178,.016),.004,tone(LEAF,1.147))
        f.B(0,3.682,.051,w,.109,.158,CREAM)
    for y in (2.043,3.474):B(s,.868,y,1.677,.302,.097,2.248,WOOD)
    B(s,.873,2.762,2.824,.315,1.534,.117,OAK)
    for j in range(35):
        x=-4.052+.215*j
        y=0.216
        while y<11.185:
            d=min(rng.uniform(1.3,3.521),11.235-y)
            B(s,x,.5*d+y,.564,.213,d-.005,.038,tone(OAK,rng.uniform(.821,1.091)))
            y+=d
    B(s,2.104,2.747,.594,.88,4.806,.017,VELVET)
    for sign in (1,-1):B(s,2.104+sign*.364,2.747,.604,.016,4.778,.006,('B3895F',31))
    # A rosette rug, worn fringe, deliberately not a solid coloured slab.
    p=V((-1.627,2.454,.596))
    B(s,p[0],p[1],.593,3.54,2.284,.022,('713D34',31))
    for k,(inset0,c,w) in enumerate([(.082,('AB8558',31),.033),(.136,('422E2C',31),.073),(.195,('8F704C',31),.017)]):
        for sign in (-1,1):
            B(s,p[0],p[1]+(1.142-inset0)*sign,.606,3.54-1.94*inset0,w,.005,c)
            B(s,p[0]+(1.77-inset0)*sign,p[1],.606,w,2.284-1.94*inset0,.005,c)
    for sign in (-1,1):
        for j in range(91):
            a=p+V((1.761*sign,j*.024-1.084,.009))
            bar(s,a,a+V((sign*rng.uniform(.059,.113),rng.uniform(-.013,.018),-.018)),.006,('B3966F',31))
    for j in range(17):
        a=tau*j/17
        p1=p+V((.447*cos(a),.351*sin(a),.012))
        m.ring(p1,.133,.011,('AC8050',31),8,a)
    hearth(s,m);cabinet(s,m,-3.537,.714,31);cabinet(s,m,-.092,1.278,16)
    chair(s,m,-1.495,1.652,-.131)
    chair(s,m,-3.239,2.912,1.381)
    # Worn treads and banister inside the entry hall.
    for j in range(18):
        h=.583+.177*(j+1);y=5.12+j*.271
        B(s,2.154,y,h-.085,1.361,.274,.173,WOOD)
        B(s,2.154,y-.136,h-.021,1.403,.043,.047,OAK)
        for side in (-1,1):cyl(s,(2.154+.641*side,y,h+.431),.022,.887,WALNUT)
    for e in (-1,1):
        pipe(s,(2.154+.641*e,5.12,1.667),(2.154+.641*e,9.741,4.674),.043,POLISH)
    for i in range(3):
        B(s,3.014,1.428+i*.412,2.439,.099,.298,.453,WALNUT)
        B(s,2.953,1.428+i*.412,2.439,.027,.242,.371,PAPER)
        B(s,2.931,1.428+i*.412,2.445,.018,.194,.289,('67533C' if i!=1 else '766143',31))
    # Hall gas globe on a real chain and a bentwood open umbrella stand.
    pipe(s,(2.014,3.647,3.647),(2.014,3.647,3.119),.018,DULLGOLD)
    m.lathe((2.014,3.647,2.812),[(0,.028,None),(.05,.094,DULLGOLD),(.087,.139,LIGHT),(.251,.162,LIGHT),(.342,.111,CREAM),(.366,.143,GOLD),(.412,.024,DULLGOLD)],16)
    x=1.312;y=1.376
    for h in (.643,1.044):loop(s,(x,y,h),.147,.013,IRON)
    for j in range(7):pipe(s,pt((x,y,.634),.146,j*tau/7),pt((x,y,1.046),.146,j*tau/7),.006,GOLD)
    pipe(s,(x,y,.631),(x+.066,y-.077,1.473),.044,('2B383D',31))
    arc(s,(x+.122,y-.077,1.481),.061,0.,pi,.014,POLISH)
def issue(m,p,a):
    # A folded bulletin. Twinned inner columns, dog-ear, one small outlined advert.
    # These are printer's masses at reading distance, not copied text.
    rnd=random.Random(216);R=rz(a);p=V(p)
    def L(x,y,z=0):return p+R@V((x,y,z+.006*cos(x*26.)+.013*abs(x)+.002*sin(17*y)))
    for k in range(24):
        x=-.261+k*.02175
        m.q(L(x,-.176),L(x+.02181,-.176),L(x+.02181,.176),L(x,.176),PAPER)
    def ink(x,y,w,h,c):
        for j in range(2):
            u=x+w*j*.5
            m.q(L(u,y,.0012),L(u+w*.501,y,.0012),L(u+w*.501,y+h,.0012),L(u,y+h,.0012),c)
    for j in range(6):
        x=-.245+j*.083
        ink(x,.145,.072,.0042,INK)
        for k in range(34):
            y=.1325-.00871*k
            if 11<=k<18 and j==2:continue
            ink(x,y,rnd.uniform(.048,.073),.0021,('5A4F3D',36))
        if j in (0,5):ink(x,.023,.074,.031,('5B5648',36))
    for v in (-.01,.046):ink(-.081,v,.075,.0017,INK)
    for v in (-.081,-.006):ink(v,-.01,.002,.057,INK)
    for j in range(5):ink(-.074,.034-.0087*j,.059-.004*(j%2),.004 if not j else .002,INK)
    m.tri(L(.221,-.171,.002),L(.259,-.122,.002),L(.216,-.125,.024),tone(PAPER,.889))
def porcelain(s,m,p):
    x,y,z=p
    m.lathe(p,[(0.,.035,None),(.008,.053,BONE),(.013,.085,BONE),(.024,.107,BONE),(.028,.107,BONE),(.018,.078,BONE),(.016,.001,BONE)],26)
    q=p+Z*.015
    m.lathe(q,[(0.,.022,None),(.011,.035,BONE),(.027,.036,BONE),(.043,.047,BONE),(.091,.057,BONE),
       (.094,.058,('3D5553',14)),(.099,.058,BONE),(.098,.053,BONE),(.081,.051,BONE),(.079,.002,('6C3820',14))],28)
    arc(s,p+V((.053,.002,.079)),.029,-1.84,1.84,.006,BONE,rx(pi*.5),17)
def toast(m,p,a):
    # Two slices, butter inside. Broken perimeter and toast-dark crust on both.
    P=V(p);rng=random.Random(11);R=rz(a)
    def bread(z,scale,col,k):
        def Q(x,y,h=0):return P+R@V((x*scale,y*scale,z+h))
        outline=[]
        for j in range(28):
            t=tau*j/28;u=cos(t);v=sin(t)
            x=.071*abs(u)**.451*np.sign(u)*rng.uniform(.96,1.02)
            y=.063*abs(v)**.54*np.sign(v)+.008*max(0,v)**3
            outline.append((x,y))
        for j in range(28):
            v,w=outline[j-1];x,y=outline[j]
            a1=Q(v,w);a2=Q(x,y);b1=Q(v,w,k);b2=Q(x,y,k)
            c1=Q(.911*v,.911*w,k+.001);c2=Q(.911*x,.911*y,k+.001)
            crust=tone(col,.64 if k>.005 else 1.)
            m.q(a1,a2,b2,b1,crust);m.q(b1,b2,c2,c1,crust)
            m.tri(c1,c2,Q(0,0,k+.002),tone(col,rng.uniform(.934,1.066)))
        for j in range(48):
            x=rng.uniform(-.047,.047);y=rng.uniform(-.045,.045);h=k+.002
            m.tri(Q(x,y,h),Q(x+.0023,y,h),Q(x,y+.0021,h),tone(col,.698))
    bread(0,1.,('B77941',31),.017)
    bread(.017,.988,('D6AF62',31),.004)
    bread(.022,.986,('D09049',31),.017)
def breakfast(s,m):
    # The stroke of morning light catches wood, a single lit wick, ceramic and folded paper.
    x=-1.483;y=.526;z=1.371
    pad(m,(x,y,z-.043),2.089,1.007,.086,POLISH,.017)
    B(s,x,y,z-.157,1.972,.887,.191,WOOD)
    for a in (-1,1):
        for b in (-1,1):
            p=(x+a*.876,y+b*.366,FLOOR)
            m.lathe(p,[(0,.046,None),(.081,.043,WALNUT),(.093,.039,OAK),(.17,.062,POLISH),
                (.229,.046,OAK),(.498,.031,WOOD),(.552,.059,POLISH),(.635,.056,WALNUT),(.661,.065,POLISH)],12)
        f=F(s,m,x+a*.473,y+.445,pi)
        inset(f,0,z-.159,.031,.858,.153,POLISH,.009,.017)
        f.C(0,z-.164,.044,.026,.024,GOLD)
        f.ring(0,z-.188,.071,.033,.009,BRIGHT,15)
    B(s,x-.054,y-.012,z+.004,1.238,.747,.008,('345048',31),-.069)
    for j in range(3):
        B(s,x-.052-.041*j,y-.018*j,z+.012+j*.003,.46,.312,.004,tone(PAPER,.826+.048*j),.21*j-.176)
    issue(m,(x-.114,y-.059,z+.024),-.227)
    # Cheap ink in a square glass bottle and a corked nib pen.
    p=V((x+.239,y+.186,z+.011))
    B(s,*tuple(p+Z*.029),.082,.074,.059,('223835',12))
    cyl(s,p+.062*Z,.031,.026,DULLGOLD)
    cyl(s,p+.076*Z,.024,.003,COAL)
    pipe(s,p+.07*Z,p+V((.067,.07,.276)),.006,EBONY)
    pipe(s,p+V((.067,.07,.276)),p+V((.079,.082,.311)),.007,DULLGOLD)
    # Oil lamp assembly. A single point rather than a uniform orange bay.
    p=V((x-.793,y-.127,z))
    m.lathe(p,[(0,.105,None),(.015,.131,DULLGOLD),(.046,.128,GOLD),(.063,.091,POLISH),
             (.113,.041,DULLGOLD),(.222,.028,GOLD),(.241,.082,GOLD),(.29,.102,('76653F',39)),(.341,.086,GOLD),
             (.359,.047,DULLGOLD),(.381,.058,GOLD),(.396,.072,IRON),(.439,.102,LAMP),(.531,.089,LAMP),
             (.573,.057,LIGHT),(.634,.041,LIGHT),(.742,.047,('BB8D51',4)),(.75,.046,GOLD),(.753,.032,IRON)],24)
    for j in range(6):
        a=tau*j/6;pipe(s,pt(p,.058,a,.365),pt(p,.113,a,.454),.004,GOLD)
    loop(s,p+.451*Z,.119,.006,GOLD)
    # Tea for one, and a buttered toast sandwich on chipped worn crockery.
    p=V((x+.574,y-.169,z+.014))
    porcelain(s,m,p)
    p=V((x+.692,y+.106,z+.014))
    m.lathe(p,[(0.,.097,None),(.007,.13,CREAM),(.019,.152,BONE),(.021,.152,GREEN),(.024,.141,BONE),(.014,.116,BONE),(.013,.001,BONE)],24)
    toast(m,p+Z*.016,-.29)
    # Ceramic teapot close to the window; carved loop and conical taper of the spout.
    p=V((x+.851,y-.227,z+.015))
    c=('896840',14)
    m.lathe(p,[(0.,.063,None),(.012,.079,c),(.038,.104,c),(.063,.115,c),(.073,.119,c),(.094,.122,c),(.115,.121,c),(.144,.109,c),(.15,.104,PINE),(.171,.086,c),(.181,.068,DULLGOLD),
               (.185,.08,c),(.213,.041,c),(.226,.013,PINE),(.24,.019,PINE),(.25,.006,IRON)],36)
    arc(s,p+V((.088,0,.107)),.079,-1.652,1.604,.015,c)
    tube(s,[p+V((x,0,z0)) for x,z0 in ((-.092,.071),(-.143,.114),(-.171,.166),(-.202,.193))],.021,c)
    for i in range(16):
        a=i*2.391;ball(s,pt((x+.704,y+.094,z+.018),.102+.015*sin(i),a),(.0021,.0024,.0017),('BE8544',36))
def rail(s,m,a,b,y,h,rust=False):
    x=(a+b)*.5;w=b-a
    B(s,x,y,.301,w,.225,.351,CLAY)
    B(s,x,y,.495,w+.02,.292,.077,ASH)
    for z0 in (.601,h-.164):B(s,x,y,z0,w,.033,.037,IRON)
    n=max(2,round(w/.139))
    for i in range(n+1):
        q=a+w*i/n
        if i==0 or i==n:
            B(s,q,y,.843,.17,.173,1.214,IRON)
            B(s,q,y,1.451,.197,.202,.092,ZINC)
            ball(s,(q,y,1.558),.078,DULLGOLD if not rust else IRON)
        else:
            g=h+.041*sin(i*.362) if rust else h
            pipe(s,(q,y,.534),(q+.012*rust*sin(1.731*i),y,g),.0118,IRON)
            m.lathe((q,y,g-.07),[(.0,.012,None),(.038,.021,IRON),(.091,.01,ZINC),(.12,.029,IRON),(.193,.002,IRON)],4,pi*.25)
def shrub(s,m,p,h,seed,dead=False):
    # Radial branches have distinct silhouettes; broad leaves are folded along live veins.
    rng=random.Random(seed);P=V(p);U=rng.uniform
    stem=P+Z*h*.381
    pipe(s,P,stem,.024*h,TWIG)
    for j in range(8):
        a=j*2.391+seed;D=V((cos(a),sin(a),0));W=V((-sin(a),cos(a),0))
        origin=P+Z*h*U(.15,.328);mid=stem+h*(D*U(.08,.281)+Z*U(.0,.281))
        tip=mid+h*(D*U(.082,.27)+Z*U(.077,.389))
        pipe(s,origin,mid,.012*h,TWIG);pipe(s,mid,tip,.008*h,TWIG)
        for t in range(4):
            q=mid+(tip-mid)*t/4
            r=q+h*(D*U(-.06,.169)+W*U(-.153,.153)+Z*U(.089,.204))
            pipe(s,q,r,.0056*h,WOOD)
            if dead and rng.random()<.91:continue
            for l in range(10):
                a0=U(0,tau);d=V((cos(a0),sin(a0),0));w=V((-sin(a0),cos(a0),0))
                v0=q+(r-q)*U(.33,1.088)
                v1=v0+h*(d*.068+Z*U(-.019,.072));v2=v1+h*(d*.064-Z*U(.0,.051));e=w*.033*h
                c=rng.choice([('43563B',31),('596041',31),('4B4F30',31),('767144',31),('67633B',31),('735135',31)])
                m.q(v0,v1+e,v2,v1-.009*Z,c);m.q(v0,v1-e,v2,v1-.009*Z,tone(c,.77))
def front(s,m):
    # Unequal front garden, bent gate and slate paths. The gate opens inward
    # against the east fence and never occupies the route.
    y=-6.89
    B(s,-.37,-3.876,.069,7.691,7.672,.144,SETTS)
    B(s,-1.63,-4.265,.166,4.794,4.117,.174,MUD)
    rail(s,m,-4.132,1.246,y,1.24);rail(s,m,2.895,3.388,y,1.23,True)
    p=V((2.892,-6.791,.157));d=V((-.105,.99,0))
    for h in (.068,.181,.856,1.053):bar(s,p+h*Z,p+1.437*d+h*Z,.031,IRON)
    for i in range(11):
        q=p+i*.141*d
        pipe(s,q,q+Z*(1.161+.05*sin(i/3)),.018,IRON)
    for j in range(5):
        for sig in (-1,1):arc(s,p+Z*.661+d*(.169+j*.272),.112,sig*pi*.51,sig*pi*1.52,.011,IRON,rz(pi*.533)@rx(pi*.5),8)
    for y0 in (-6.3,-2.231):B(s,-1.65,y0,.247,4.956,.139,.214,BRICK)
    for x in (-4.049,.754):B(s,x,-4.269,.241,.114,4.109,.201,CLAY)
    for i,(x,y,h) in enumerate([(-3.51,-5.44,1.45),(-2.81,-5.74,.74),(-3.446,-3.936,.958),(-2.615,-4.114,.89),(-2.917,-2.736,.61),(.166,-4.497,.87),(-.416,-5.439,.42)]):
        shrub(s,m,(x,y,.231),h,342+i*61)
    rng=random.Random(516)
    for j in range(10):
        v=-7.306+j*.627;x=2.077-.133*sin((j/9.)*pi)
        pad(m,(x,v,.151),1.362,.615,.036,tone(SLAB,rng.uniform(.882,1.109)),.006,rng.uniform(-.004,.004))
    for j in range(47):
        x=rng.uniform(-4.,3.153);v=rng.uniform(-6.653,-1.724)
        if x>1.5 and x<2.38:continue
        a=rng.random()*tau;p=V((x,v,.26 if -3.9<x<.68 and -6.26<v<-2.21 else .178))
        d=V((cos(a),sin(a),.109))
        w=V((-sin(a),cos(a),0))
        m.q(p-.06*d,p+w*.022,p+.056*d,p-.006*Z,('815530',31))
        m.q(p-.06*d,p-w*.022,p+.056*d,p-.006*Z,('79523A',31))
    # Cast boot scraper and external iron water spigot tucked by the landing.
    for x in (.837,1.108):cyl(s,(x,-1.09,.24),.017,.177,IRON)
    B(s,.971,-1.099,.335,.314,.052,.044,IRON)
    f=F(s,m,-3.637,-.012)
    f.C(0,.71,.113,.029,.221,IRON);f.T(0,.69,.226,.027,.139,GOLD)
    f.B(0,.775,.186,.111,.032,.024,DULLGOLD)
def annex(s,m,x,w,f0,d,z,dr,sg,seed):
    c=RUSSET if sg==1 else CLAY
    B(s,x,f0+.5*d,.5*z,w,d,z,c)
    roof(s,m,x,w,f0,d,z,2.216 if sg==1 else 2.703,c,[x+sg*(.5*w-1.5)])
    f=F(s,m,x,f0)
    f.B(0,.419,.048,w,.631,.142,SLAB)
    f.B(0,3.887,.068,w,.099,.179,ASH)
    u=dr-x
    f.B(u,1.669,.03,1.34,2.652,.184,EBONY)
    f.B(u,1.705,.142,1.178,2.413,.074,PINE if sg==1 else WALNUT)
    for sign in (-1,1):
        f.B(u+.692*sign,1.743,.182,.158,2.83,.465,ASH)
        for v in (1.036,2.011):
            inset(f,u+sign*.266,v,.222,.453,.763,EBONY if sg>0 else POLISH,.041,.046)
    f.B(u,2.73,.238,1.099,.277,.073,('906539',4) if sg<0 else PANE)
    f.B(u,3.108,.195,1.744,.187,.636,LIME)
    f.B(u,1.468,.248,.423,.082,.059,GOLD)
    f.C(u+.454,1.444,.302,.043,.115,GOLD)
    for j in range(3):
        h=.269+.117*j
        B(s,dr,f0-.947+j*.312,.5*h,1.719,.32,h,SLAB)
    for j in range(3):
        u0=sg*(.28*w-j*w*.291)
        window(f,u0,5.817,1.381,1.902,seed+j,j==1 and sg<0,False,CREAM if sg<0 else PINE)
        if sg>0:window(f,u0,8.726,1.204,1.368,seed-j,False)
    for j,u0 in enumerate([i for i in (-.338*w,-.086*w,.135*w,.352*w) if abs(i-u)>1.249]):
        dim=.281 if sg>0 else .0
        if dim:
            f.B(u0,2.006,.169,1.891,2.744,.337,c)
        window(f.sub(0,0,dim),u0,2.083,1.411,1.893,seed+j,j==1 and sg>0)
    downpipe(f,w*.5-.255 if sg>0 else -w*.5+.23,z-.138)
    # Differing front fence lines leave a staggered but continuous pedestrian edge.
    y=-6.638 if sg<0 else -7.212
    rail(s,m,x-.5*w+.167,dr-.846,y,1.23,True)
    rail(s,m,dr+.846,x+.5*w-.164,y,1.387)
    b=f0-y
    B(s,x,y+b*.5,.066,w,b,.132,SETTS)
    B(s,dr,y+b*.5,.116,1.424,b,.106,SLAB)
    for i in range(4):
        px=x+sg*(.195*w-i*.641)
        shrub(s,m,(px,y+1.029+i*.51,.118),1.311+.762*sin(i*seed),seed*11+i)
    back=F(s,m,x,f0+d,pi)
    for x0 in (-.29*w,.0,.292*w):
        window(back,x0,5.596,1.229,1.753,seed,False)
        if x0!=0.:window(back,x0,1.951,1.113,1.72,seed+7,False)
def rear(s,m):
    for i,(x,w,y,t) in enumerate(((-9.487,10.463,11.436,-9.73),(-.37,7.701,11.467,1.701),(9.075,11.17,13.15,8.87))):
        rng=random.Random(i*53+4)
        B(s,x,.5*(22.602+y),.065,w,22.604-y,.13,SETTS)
        B(s,x-w*.5+.101,.5*(22.64+y),.762,.176,22.64-y,1.509,CLAY)
        B(s,x-w*.5+.101,.5*(22.64+y),1.563,.27,22.64-y,.108,SLAB)
        for a,b in ((x-w*.5+.13,t-.676),(t+.673,x+w*.5-.126)):
            B(s,.5*(a+b),22.468,.74,b-a,.167,1.461,CLAY)
            B(s,.5*(a+b),22.468,1.519,b-a,.226,.104,ASH)
        # Separate back doors, kitchen paths, a wood or coal shelter and a short peg line.
        B(s,t,y+.029,1.594,1.191,.136,2.27,GREEN if i==0 else WALNUT)
        B(s,t,y+.127,2.216,.921,.047,.736,DULL)
        for j in (-1,0,1):B(s,t+.273*j,y+.154,2.22,.028,.037,.737,OAK)
        B(s,t,y+.307,2.854,1.557,.81,.109,TILE)
        for j in range(2):B(s,t,y+.251+j*.316,.213-.075*j,1.218,.341,.423-.16*j,SLAB)
        B(s,t,.5*(y+22.464),.115,1.058,22.515-y,.082,SLAB)
        v=18.342+.613*sin(i*4.32);a=x-1.813
        B(s,a,v,1.16,2.416,2.681,2.32,WOOD)
        s.box((a,v,2.334),(2.616,2.896,.147),*TILE,rx(-.081))
        B(s,a,v+1.385,1.122,1.26,.145,2.117,WALNUT)
        for k in range(13):B(s,a+(k-6)*.094,v+1.466,1.136,.087,.026,1.976,tone(WOOD,rng.uniform(.86,1.244)))
        for u in (.411,1.773):B(s,a,v+1.488,u,1.201,.04,.089,IRON)
        p1=V((a+1.108,v+1.287,2.066));p2=V((x+w*.5-.296,v-.687,1.91))
        pipe(s,p2-Z*1.834,p2,.032,IRON)
        knots=[p1+(p2-p1)*q-Z*.249*sin(q*pi) for q in np.linspace(0,1,14)]
        tube(s,knots,.006,WOOD)
        if i!=1:
            for j in range(2,11,3):
                prev=[]
                for k in range(12):
                    u=k/11;d=knots[j-1]+(knots[j+1]-knots[j-1])*u
                    row=[d+V((.049*sin(v*3.1),.067*sin(v*3.71+u*17),-.787*v)) for v in np.linspace(0,1,5)]
                    if prev:ribbon(m,prev,row,(('B5A284',31),('655648',31),('968B7F',31))[j//4])
                    prev=row
        shrub(s,m,(x+w*.5-.882,20.643,.135),2.618+.412*i,701+i,True)
def landing(s,m):
    # The front ceiling stops in front of the flight. The upper storey has an actual
    # hollow stair well with a lateral return, never a solid mass across the visitor.
    z=3.769;top=7.421
    for x0,x1,y0,y1 in [(-4.07,3.291,.096,4.933),(-4.07,1.328,4.933,11.249),
                          (2.964,3.291,4.933,11.249),(1.328,2.964,9.863,11.249)]:
        B(s,.5*(x0+x1),.5*(y0+y1),z-.092,x1-x0,y1-y0,.184,('8C806B',31))
        B(s,.5*(x0+x1),.5*(y0+y1),z-.012,x1-x0,y1-y0,.026,WOOD)
    B(s,-.37,5.735,7.725,7.701,11.472,.677,BRICK)
    B(s,-.37,.141,6.077,7.701,.287,2.564,BRICK)
    for x0 in (-4.101,3.373):B(s,x0,5.661,6.113,.213,11.193,2.886,BRICK)
    B(s,-.37,11.343,6.117,7.69,.254,2.78,BRICK)
    B(s,-.37,5.371,7.141,7.331,11.341,.109,('968B79',31))
    # Vertical partition at west, open view back down the flight from the landing.
    B(s,-.743,8.171,5.397,.129,6.086,3.256,LEAF)
    B(s,2.942,8.035,3.763,.162,6.477,6.557,LEAF)
    B(s,1.387,4.835,5.427,3.352,.137,3.328,LEAF)
    B(s,.139,7.901,5.383,.529,3.331,3.163,LEAF)
    B(s,1.614,11.324,5.397,3.312,.157,3.343,LEAF)
    B(s,-.383,10.341,4.953,.127,1.179,2.349,PINE)
    f=F(s,m,1.614,11.281)
    # Landing casement, yellow shade, hall mat.
    window(f,0,5.541,1.291,1.706,18,True,False,PINE)
    B(s,1.613,10.368,3.78,2.18,.794,.017,VELVET)
    for q in (-1.,1.):B(s,1.613,10.368+q*.315,3.789,2.18,.018,.005,('B89362',31))
    loop(s,(.713,6.311,6.369),.143,.007,DULLGOLD)
    m.lathe((.713,6.311,6.133),[(0.,.071,None),(.085,.194,LIGHT),(.251,.143,LIGHT),(.29,.078,GOLD),(.321,.026,DULLGOLD)],14)
    pipe(s,(.713,6.311,6.425),(.713,6.311,7.145),.013,IRON)
    # Stair stringers, cupboard shadow, wainscot, stair rods. Last tread meets a clear landing.
    for sign in (-1,1):
        x=2.154+sign*.689
        bar(s,(x,4.961,.531),(x,9.896,3.659),.125,WALNUT,.269)
        for y0,h in ((5.021,.697),(9.818,3.734)):
            cyl(s,(x,y0,h+.503),.071,1.074,POLISH)
            cyl(s,(x,y0,h+.881),.084,.079,WOOD)
            ball(s,(x,y0,h+1.127),.086,POLISH)
    for j in range(18):
        y=5.12+.271*j;z0=FLOOR+.177*(j+1)
        B(s,2.154,y-.042,z0-.178,1.367,.196,.152,WALNUT)
        B(s,2.154,y,z0+.004,.881,.273,.011,VELVET)
        B(s,2.154,y-.136,z0-.083,.879,.022,.173,VELVET)
        pipe(s,(1.686,y+.103,z0+.018),(2.626,y+.103,z0+.018),.009,DULLGOLD)
        for a in (-1.,1.):B(s,2.154+a*.366,y,z0+.011,.019,.267,.006,('A08657',31))
    # Small contact shadow under cornice; real supporting walls rather than a floating flight.
    B(s,1.366,7.39,2.104,.116,4.929,3.065,WOOD)
    for j in range(5):B(s,1.394,5.091+j*.522,1.537,.022,.371,1.692,WALNUT)
    B(s,1.722,9.711,1.931,2.142,.174,2.787,LEAF)
def firebox(s,m,x,y):
    # Deep inset. Clay lining and soot, not a single flat black silhouette.
    f=F(s,m,x,y)
    f.B(0,1.21,.085,1.256,1.249,.164,COAL)
    f.B(0,1.869,.148,1.733,.372,.441,BRICK)
    for side in (-1.,1.):
        f.B(side*.701,1.267,.127,.456,1.355,.408,CLAY)
        f.B(side*.452,1.119,.309,.043,.877,.361,DARK)
        for i in range(6):f.B(side*.423,.767+i*.116,.334,.057,.109,.276,tone(CLAY,.427+i*.043))
    # A cast iron fireback, worn slates and fine grate ash.
    for j in range(10):
        f.B((j-4.5)*.086,1.118,.172,.073,.927,.051,tone(IRON,.41+.02*(j%3)))
    f.B(0,1.674,.16,.623,.312,.218,COAL)
    for j in range(9):
        f.B((j-4)*.097,.767,.513,.039,.037,.384,IRON)
    for j in range(5):
        a=V((x-.293+j*.123,y-.485,.863+.057*sin(2.51*j)))
        end=a+V((.15,-.099,.031))
        pipe(s,a,end,.061,COAL)
        pipe(s,a+.023*Z,end+.024*Z,.019,tone(FIRE,.661))
    for j in range(14):
        p=V((x+.33*cos(j*3.14159/7),y-.83,.701))
        oval(s,p,(.022,.011,.003),tone(ASH,.4),j*.51)

def stairtrim(s,m):
    # Matched load-bearing handrails and a ledger resting on the short joist at the stair edge.
    B(s,1.318,7.39,3.619,.156,4.934,.283,WOOD)
    B(s,2.153,9.961,3.637,1.641,.245,.247,WALNUT)
    B(s,2.153,9.989,3.758,1.628,.325,.037,OAK)
    B(s,2.159,4.939,3.609,1.649,.16,.217,WOOD)
    B(s,2.161,5.015,3.776,1.661,.068,.124,WALNUT)
    for x,sg in ((1.359,-1),(2.921,1)):
        for k in range(4):
            y=5.611+1.145*k;h=1.006+.732*k
            B(s,x,y,h,.166,.127,.187,IRON)
            B(s,x-sg*.043,y,h+.127,.086,.132,.134,OAK)
    # Stair-side dado follows the exact rise and run. No wall seam shines through it.
    f=F(s,m,2.83,7.144,-pi*.5)
    for dz in (.018,.881,.953):
        f.L((2.154,.761+dz,.002),(-2.589,3.769+dz,.002),.049,OAK,.071)
    for j in range(17):
        y=5.121+.271*j;z=.758+.177*j
        B(s,2.834,y,z+.449,.077,.26,.896,WALNUT)
        B(s,2.771,y,z+.474,.053,.206,.667,POLISH)
    B(s,2.834,10.353,4.224,.076,1.226,.92,WALNUT)
    B(s,2.782,10.351,4.704,.083,1.223,.074,OAK)
    for j in range(3):
        y=5.911+1.316*j;z=2.828+.857*j
        B(s,2.814,y,z,.072,.437,.587,POLISH)
        B(s,2.764,y,z,.027,.37,.528,('ACA28B',36))
        B(s,2.746,y,z,.009,.293,.416,('666555',31))
        for k in range(4):B(s,2.739,y-.101+k*.047,z-.112,.009,.039,.119-.047*cos(16.73*j+k),('3F3A33',36))
    for k in (-1,1):
        B(s,1.61+1.276*k,11.114,5.567,.052,.071,2.656,WOOD)
    # Quarter-round moulding and skirting return onto the upper platform.
    for h in (3.904,4.018,6.863):
        B(s,1.681,11.201,h,2.436,.093,.084,WALNUT)
        B(s,2.841,7.889,h,.081,6.753,.079,WOOD)
    # Lower landing catchwall and newel. No open side at the top of the flight.
    B(s,1.108,7.179,5.368,.332,4.088,3.191,LEAF)
    B(s,1.311,6.704,5.494,.091,3.453,3.382,LEAF)
    B(s,1.327,8.722,5.224,.103,.939,3.078,LEAF)
    B(s,1.356,9.583,4.181,.094,.789,.943,WALNUT)
    B(s,1.399,9.547,4.672,.127,.844,.088,OAK)
def lived(s,m):
    # One tightly folded cloth with a thin indigo border. The irregular selvedge follows
    # the grain of the modest oak desk. Steam and a cooling cup stand above it.
    x=-1.483;y=.526;z=1.371
    p=V((x+.806,y-.199,z+.005))
    for i in range(4):
        t=.004+i*.001
        pad(m,p+Z*t,.332,.357,.003,('9B9275',31),.001,.04)
    for j in (-1,1):
        for v in (.137,.148):B(s,p[0]+j*v,p[1],z+.014,.003,.337,.002,('39564F',31),.033)
    # A spoon laid down on one edge of the saucer, working surfaces gently worn.
    p=V((x+.495,y-.304,z+.018))
    q=p+V((.134,.045,.002))
    oval(s,q,(.028,.015,.006),GOLD,.331)
    oval(s,q+.004*Z,(.024,.012,.003),DULLGOLD,.331)
    pipe(s,p,q,.004,DULLGOLD);oval(s,p,(.026,.009,.004),BRIGHT,.31)
    # Tips, many crumb scales; a faint cup ring on the writing side.
    for j in range(3):
        loop(s,(x+.391,y-.204,z+.011),.037+.0018*j,.001,tone(GREEN,.684+j*.081),None,24,-.24,4.11)
    for j in range(11):
        c=V((x+.543+.045*cos(j*4.21),y+.098+.076*sin(j*4.71),z+.011+.006*(j%2)))
        m.tri(c,c+V((.005,.001,0)),c+V((.002,.002,.004)),('C9884E',36))
    # Back of the swivel pen is chipped near the cap; shaded envelopes.
    for i in range(3):
        p=V((x-.561+.02*i,y+.287-.026*i,z+.019+.004*i))
        R=rz(.19+.084*i)
        pad(m,p,.231,.131,.003,tone(PAPER,.93+.043*i),.0006,.19+.084*i)
        for k in (-1,1):
            bar(s,p+R@V((k*.108,.059,.003)),p+R@V((.0,-.018,.003)),.0015,('8B7664',36))
    # A narrow mantel lip, firebricks and tools pick up the embers unevenly.
    f=F(s,m,-2.067,4.712)
    for i in range(6):
        f.L((-.423,.831+.149*i,.21),(.423,.831+.149*i,.21),.013,tone(IRON,.428))
        for a in range(4):
            f.B((a-1.5)*.211,.908+i*.148,.197,.197,.131,.016,tone(COAL,.732+.168*sin(i*11.+a*2.)))
    for side in (-1,1):
        f.B(.62*side,1.211,.561,.043,.922,.073,IRON)
        f.B(.573*side,.73,.69,.077,.091,.403,DARK)
    f.band(0.,1.392,.546,.499,.039,('826047',32),24,0,pi,.011)
    # Hairline drip on the transom end and hardware scar above the mail aperture.
    f=F(s,m,2.082,0.)
    # Dark return under the bay sash: no exposed sky slit between floor and brick.
    B(s,-1.43,.203,3.427,3.816,.069,.161,WALNUT)
    B(s,-1.43,-.063,.545,3.706,.643,.063,WOOD)
    B(s,-1.43,-.424,.543,3.06,.703,.068,WOOD)
    B(s,-1.43,-.103,.579,3.708,.643,.009,WOOD)
    # Hang a plain print in the modest room, with a softened sea horizon on old paper.
    f=F(s,m,-3.853,2.357,pi*.5)
    f.B(0,2.44,.021,1.24,.961,.065,WALNUT)
    f.B(0,2.44,.064,1.145,.866,.031,OAK)
    f.B(0,2.44,.087,1.088,.811,.028,('AF9D7F',36))
    f.B(0,2.44,.105,.963,.667,.013,('58605C',36))
    f.B(0,2.344,.117,.956,.468,.018,('344744',36))
    for k in range(19):
        xq=(k-9)*.049
        h=.043+.031*sin(1.94*k)+.018*sin(.778*k)
        f.B(xq,2.553+h*.5,.133,.052,h,.011,('393F37',36))
    f.L((-.17,2.388,.148),(-.17,2.659,.148),.006,INK)
    f.m.tri(f.P(-.153,2.457,.15),f.P(-.146,2.639,.15),f.P(.008,2.467,.15),('BEB198',36))
def smooth(raw):
    # Area-weighted welded normals for glass, glazed pottery, ceramic handles.
    # Preserve hard joins on masonry and iron rather than blurring the whole asset.
    for mat in (38.,14.):
        mask=np.abs(raw[:,9]-mat)<.0001
        if not mask.any():continue
        p=raw[mask,:3].astype(float).reshape(-1,3,3)
        delta=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        n=np.repeat(delta[:,None,:],3,axis=1).reshape(-1,3)
        key=np.rint(p.reshape(-1,3)*40000.).astype('i8')
        _,ids=np.unique(key,axis=0,return_inverse=True)
        ids=ids.reshape(-1);total=np.zeros((ids.max()+1,3))
        np.add.at(total,ids,n)
        N=total[ids];length=np.linalg.norm(N,axis=1,keepdims=True)
        raw[mask,3:6]=np.where(length>1e-9,N/np.maximum(length,1e-9),raw[mask,3:6])
    return raw
def landingdetail(s,m):
    # A return door (closed) completes the actual landing rather than ending in a green slab.
    f=F(s,m,-.353,10.341,pi*.5,3.768)
    for sign in (-1.,1.):
        f.B(sign*.616,1.161,.051,.085,2.331,.176,WALNUT)
        f.B(sign*.664,1.151,.089,.041,2.314,.079,OAK)
        for h,H in ((.604,.811),(1.641,1.019)):
            inset(f,sign*.26,h,.073,.441,H,PINE,.033,.018)
            for q in (-1.,1.):
                f.B(sign*.26+q*.223,h,.054,.022,H,.023,GREEN)
                f.B(sign*.26,h+q*H*.5,.054,.458,.024,.022,GREEN)
    f.B(0,2.338,.071,1.378,.093,.157,OAK)
    f.B(0,2.421,.093,1.469,.063,.217,WALNUT)
    f.B(.429,1.073,.066,.123,.233,.046,DULLGOLD)
    f.C(.429,1.091,.129,.044,.114,GOLD)
    ball(s,f.P(.429,1.091,.212),.049,BRIGHT)
    for h in (.181,1.187,2.147):f.T(-.561,h,.079,.017,.084,DULLGOLD)
    # An edge rail returning to the short transverse beam: true thickness over the landing.
    B(s,1.288,9.679,5.401,.134,.211,3.273,LEAF)
    B(s,1.314,9.782,4.276,.164,.056,.961,WALNUT)
    B(s,.687,9.581,5.392,1.419,.206,3.218,LEAF)
    B(s,.66,9.724,4.236,1.206,.052,.929,WALNUT)
    B(s,.64,9.761,4.672,1.289,.063,.049,OAK)
    B(s,.644,9.785,3.831,1.319,.082,.145,WOOD)
    # Taller sill at the upper window with paired returns and a linen half blind.
    f=F(s,m,1.604,11.08)
    f.B(0,6.611,.168,1.752,.071,.085,WALNUT)
    f.B(0,6.221,.14,1.376,.721,.027,('9B8F72',31))
    f.B(0,5.882,.167,1.375,.028,.041,WOOD)
    f.L((.579,6.557,.187),(.59,5.41,.187),.006,('BDA67D',31))
    f.T(.59,5.384,.187,.014,.061,DULLGOLD)
    # The rear downspout sits in a worn stone grate instead of a plain painted patch.
    for x in (-3.953,3.244):
        B(s,x,-.519,.158,.389,.416,.029,IRON)
        for sign in (-1.,1.):
            B(s,x+sign*.177,-.519,.176,.022,.421,.022,ZINC)
            B(s,x,-.519+sign*.19,.176,.347,.019,.023,ZINC)
        for i in range(8):B(s,x+(i-3.5)*.043,-.526,.171,.022,.361,.019,DARK)
        for j in range(5):oval(s,(x+.077*cos(2.123*j),-.713-.061*j,.144),(.147,.116,.003),('413F36',34),j)
    # Real hinge straps at the door leaf pivot; leave the latch post plain.
    for z in (.815,1.625,2.566):
        B(s,2.699,.109,z,.055,.152,.074,DULLGOLD)
        cyl(s,(2.686,.157,z),.02,.147,GOLD)
        B(s,2.644,.178,z,.083,.054,.055,GOLD)

def moving(s,t):
    # A restrained post-rain trickle. Each drop begins at a drain lip and
    # accelerates into the grating. The rest of the facade stays still.
    for x,j in ((-3.953,0.),(3.244,1.)):
        u=(t+1.81*j)%(1.217+.64*j)
        base=V((X+x,Y-.381,.176))
        if u<.73:
            oval(s,base+Z*(.291-.012*u),(.005,.005,.003+.009*u),('899494',38))
        elif u<.973:
            v=u-.73;dz=max(.003,.285-4.905*v*v)
            oval(s,base+Z*dz,(.005,.005,.009+v*.013),('97A2A4',38))
        elif u<1.147:
            v=(u-.973)/.174
            loop(s,base+Z*.012,.019+.091*v,.0017*(1-.66*v),('5B686D',38),None,14)

@lru_cache(1)
def local():
    s=Shapes();m=Mesh()
    mainhouse(s,m);study(s,m);breakfast(s,m);front(s,m)
    annex(s,m,-9.45,10.387,-.338,11.774,7.733,-6.723,-1,832)
    annex(s,m,9.06,11.12,.843,12.307,9.941,6.232,1,514)
    rear(s,m)
    stairtrim(s,m);lived(s,m);landingdetail(s,m)
    return s.freeze(),smooth(m.pack())
@lru_cache(1)
def make():
    a,m=local()
    g=[b.copy() for b in a]
    for b in g:b[:,:3]+=WORLD
    t=m.copy();t[:,:3]+=WORLD
    return g,t
def fixed(s):
    for dst,src in zip(s.parts,make()[0]):dst.extend(src)
def mesh():return make()[1]
def lights():
    return [(X+x,Y+y,z,r,g,b,k) for x,y,z,r,g,b,k in [
        (-2.276,.399,1.871,.428,.216,.105,2.821),
        (-2.07,3.927,1.08,.288,.091,.034,2.398),
        (.713,6.311,6.292,.548,.298,.159,4.19),
        (2.014,3.647,3.038,.502,.304,.154,4.03),
        (2.081,-.679,3.632,.931,.587,.286,4.276),
        (-9.76,-.758,2.089,.524,.351,.186,2.844),
        (9.849,.209,2.244,.374,.218,.132,2.847)]]
def billboards(t):
    # Short steam curls above the only cup. No persistent floating glyphs.
    p=[]
    for j in range(9):
        v=(t*.758+j/9)%1.
        p.append((X-.909+.027*sin(v*6.2+t*.6),Y+.357+.067*v*v,1.498+.239*v,.021+.061*v,.757,.734,.698,.103*(1.-v),1.))
    return np.asarray(p,'f4')
def walks():
    begin=[(2.08,-17.,0.),(2.08,-11.12,0.),(2.08,-11.023,.134),(2.08,-8.273,.134),
           (2.08,-8.2,0.),(2.08,-7.71,.169),(2.08,-6.74,.169),(1.954,-4.3,.169),(2.08,-1.47,.169)]
    inside=begin+[(2.08,-1.168,.299),(2.08,-.837,.441),(2.08,-.506,.583),
               (2.08,-.167,.583),(2.08,.612,.603),(2.08,2.756,.603)]
    room=inside+[(1.389,2.756,.583),(.881,2.756,.583),(.29,2.756,.583),(-.35,2.756,.604),(-.617,1.561,.604)]
    return {name:[(X+x,Y+y,h) for x,y,h in path] for name,path in {
      '15-door':inside,'15-room':room,'15-window':begin[:8]+[(1.592,-2.067,.145),(.526,-1.731,.14),(-1.508,-1.904,.14)],
      '15-landing':inside+[(2.157,4.781,.601)]+[(2.154,5.12+j*.271,.583+.177*(j+1)) for j in range(18)]+[(2.154,10.314,3.7745)]
      }.items()}
def viewpoints():
    return [('Grouped street corner',(-9.4,-16.9,0.),(-.21,.42,3.934),.976),
        ('Gate',(.66,-8.743,.134),(-.172,-.128,2.763),.946),
        ('Stoop brass',(.831,-2.921,.14),(1.553,.063,2.148),1.042),
        ('Bay',(-1.427,-2.091,.14),(-1.474,.704,1.649),1.001),
        ('Breakfast',(-.489,1.516,.605),(-1.386,.288,1.494),1.043),
        ('Room',(.58,2.518,.583),(-1.692,1.368,1.623),.832),
        ('Hall',(1.985,-.72,.441),(2.027,4.129,1.965),.928),
        ('Walk through',(-1.817,2.475,.605),(-2.201,4.368,1.784),.86),
        ('Headroom', (2.132,6.475,1.645),(2.176,9.884,4.556),.87),
        ('Landing',(2.276,10.174,3.789),(2.178,5.157,2.885),.862)]
if __name__=='__main__':
    p,t=make();print('Minsk',sum(len(a) for a in p),'instances',len(t)//3,'triangles')
    assert np.isfinite(t).all() and all(np.isfinite(a).all() for a in p)
