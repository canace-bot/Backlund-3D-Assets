"""Port station cabs: stationary rank, dispatch shelter, boarded step and a public link.
No additional moving service. Built in Backlund world coordinates, in metres.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from coal import *
import bk_transit as tr
import bk_station as st
GRADE=.134
# +X toward the freight road, both outside the moving lane and the sidewalk.
BERTHS=((201.846,-215.261,0,0),(212.344,-215.192,1,3))
PINE='30584c';IRON='2e363b';DARK='1e2021';GOLD='daa755';BRASS='ad8751'
OAK='875138';WALNUT='543420';BROWN='654029';RED='883633';IVORY='dfcd97';FROST='a1a494'
def walks():
    a=tuple(map(float,st.through_route()[0]))
    return {'first cab': [a,(191.39,-217.86,GRADE),(197.91,-217.86,GRADE),
               (200.424,-217.86,GRADE),(200.424,-217.43,GRADE),
               (200.424,-217.204,GRADE+.173),(200.424,-216.906,GRADE+.346)],
            'rank window':[a,(191.39,-217.86,GRADE),(200.51,-217.86,GRADE),
               (205.363,-217.86,GRADE),(205.363,-219.173,GRADE),(205.363,-219.945,GRADE)]}
def standing_legs(o,kind):
    # All four soles land on z=0; coat, farrier's horn and iron shoe are separate surfaces.
    colour=tr.HORSE_PAINT[kind]
    for i,(top,foot,y) in enumerate([(1.84,1.687,-.212),(1.834,1.968,.212),(2.938,2.893,-.189),(2.923,3.066,.193)]):
        if kind==3:foot+=(-.052,-.116,.097,-.081)[i]
        footmark(o,foot+.045,y,.20,.108)
        front=i>=2;elbow=top+(-.089 if front else .164)
        hock=lerp(top,foot,.488)+(.091 if front else -.155)
        fet=foot-.061
        X=V([top,elbow,hock,hock-.022,fet+.021,fet,foot-.024,foot+.019,foot+.045,foot+.045])
        Z=V([1.362,1.092,.812,.674,.318,.209,.153,.105,.028,.0])
        R=V([.151,.129,.082,.061,.042,.054,.05,.082,.089,.087])
        c=tr.oval(12)
        dx=R[:,None]*c[:,0]*1.147;dy=R[:,None]*c[:,1]*.862
        q=np.stack([X[:,None]+dx,y+dy,Z[:,None]+dx*0],axis=-1)
        for a,b,col,mat in [(0,3,colour,11),(3,7,'412820',11),(7,8,'30251f',1),(8,9,IRON,13)]:
            o.add(tr.surface(q[a:b+1],col,mat))
def footmark(o,x,y,a,b):
    # Feather with nested damp rings, slight reflection rather than black billboard.
    rim=tr.oval(12)*V([a,b])
    for j,(size,c) in enumerate([(1.,'514d47'),(.751,'363536'),(.441,'282a2b')]):
        h=.003+j*.001
        q=V([x,y])+rim*size
        q=np.column_stack([q,np.full(12,h)])
        p=np.tile([x,y,h],(12,1))
        o.add(tr.triangles(np.stack([q,np.roll(q,-1,axis=0),p],axis=1),c,13))
def turnout(assy,x,y,coat,kind):
    p=V([x,y,0.]);assy.place(tr.cab(coat,2),p);assy.place(tr.horse(kind,2),p)
    f=tr.Part();standing_legs(f,kind)
    for i,(xx,r) in enumerate([(-1.93,.712),(.181,.526)]):
        for side in (-1.,1.):
            footmark(f,xx,side*.954,.249,.084)
            assy.place(tr.roadwheel(r,2),p+[xx,.954*side,r],yrot(.491*coat+.372*i+.202))
    for s in [-1.,1.]:
        u=np.arange(14)/13
        path=np.stack([.557+3.009*u,s*(.201-.055*u+.266*np.sin(u*pi)),2.105-.483*u-.306*np.sin(pi*u)],axis=1)
        for a,b in zip(path,path[1:]):f.line(a,b,.012,'443127',1)
        f.line((.673,s*.597,1.035),(2.699,s*.413,1.272),.024,'503426',1)
        f.line((1.607,s*.314,1.332),(2.11,s*.371,1.098),.018,'644027',1)
        for xx in [1.764,1.923,2.057]:
            f.cyl((xx,s*.379,1.369),.02,.019,GOLD,2,tr.AXIS)
        f.cyl((-.185,s*.418,1.012),.072,.273,WALNUT,1)
    if not coat:
        # Portmanteau and a rolled travelling rug strapped into the existing roof rack.
        f.box((-1.704,0,2.876),(1.161,1.083,.381),'623528',1)
        for xx in [-2.11,-1.32]:
            f.box((xx,0,2.874),(.069,1.113,.396),DARK,1)
            f.box((xx,-.566,2.927),(.083,.038,.074),GOLD,2)
        f.cyl((-1.795,-.124,3.216),.166,1.078,'365548',10,tr.BOILER)
        for xx in [-2.154,-1.478]:f.cyl((xx,-.124,3.216),.171,.068,BRASS,2,tr.BOILER)
    else:
        # Second carriage has two differently coloured laundry parcels, tied with twine.
        for j in [-1,1]:
            f.box((-1.743,j*.304,2.867),(1.014,.541,.36),IVORY if j==1 else '895043',10)
            f.box((-1.743,j*.304,2.864),(.036,.563,.393),BROWN,1)
            f.box((-1.743,j*.304,2.864),(1.032,.033,.383),BROWN,1)
    assy.place(f,p)
class Rank(st.Works):
    def stand(self):
        z=GRADE
        # Former cobbles to station pavement: a flush landing and a two-tread mounting block.
        self.box((208.41,-220.91,.061),(19.98,3.823,.146),'796758',24)
        for x in np.linspace(199.012,217.817,17):
            self.box((x,-222.66,.145),(1.162,.273,.047),'b9a17c',0)
        for x in [BERTHS[0][0]-1.422,BERTHS[1][0]-1.422]:
            for j in (0,1):
                y=-217.214+.315*j;h=.173*(1+j)
                self.box((x,y,z+h/2),(1.142,.315,h),WALNUT,1)
                self.box((x,y,z+h-.026),(1.164,.321,.049),OAK,1)
                self.box((x,y-.159,z+h-.017),(1.162,.024,.031),BRASS,2)
                for s in (-1,1):
                    self.box((x+s*.498,y,z+h/2),(.056,.336,h+.008),IRON,6)
            self.post(x-.547,-216.847,z,.981,.027,IRON)
            self.sphere((x-.547,-216.847,1.016),.053,GOLD,2,low=True)
        for xx in [199.427,205.834,210.013,215.965]:
            # Recessed iron gullies. The vehicle lane has no added kerb obstacle.
            self.box((xx,-216.421,.008),(.699,.311,.013),DARK,13)
            for k in range(8):self.box((xx-.296+.086*k,-216.421,.019),(.028,.28,.019),IRON,13)
        # Painted cast-iron rank shelter, with a deep ridge, one occupied allocation hatch.
        for x in [202.15,207.95,213.75]:
            for y in [-219.357,-222.453]:
                for a,b,r,c,m in [(z,.258,.19,IRON,6),(.258,.619,.124,PINE,14),(.619,.692,.146,BRASS,2),(.692,2.831,.072,PINE,14),(2.678,2.764,.115,BRASS,2),(2.764,2.874,.162,PINE,14)]:
                    self.post(x,y,a,b,r,c,m)
                for s in (-1,1):
                    if (x==202.15 and s==-1) or (x==213.75 and s==1):continue
                    self.tube((x,y,2.304),(x+.948*s,y,2.917),.042,PINE,14)
                    self.loop((x+.285*s,y,2.693),.151,.015,BRASS,2,st.UP,16)
            self.box((x,-220.93,2.891),(.122,3.971,.113),PINE,14)
            self.beam((x,-219.038,2.916),(x,-220.923,3.612),.061,IRON)
            self.beam((x,-222.805,2.916),(x,-220.923,3.612),.061,IRON)
            self.post(x,-220.923,2.929,3.622,.036)
        for s in [-1.,1.]:
            self.box((207.95,-220.916+s*.989,3.315),(12.487,2.168,.11),'464f49',9,xrot(-s*.339))
            self.box((207.95,-220.916+s*1.953,2.905),(12.54,.166,.236),PINE,14)
            self.box((207.95,-220.916+s*1.972,2.878),(12.53,.186,.042),BRASS,2)
            for x in np.arange(201.814,214.168,.744):
                self.box((x,-220.916+s*.987,3.382),(.039,2.143,.046),IRON,13,xrot(-s*.339))
        self.tube((201.727,-220.917,3.696),(214.168,-220.917,3.696),.076,PINE,14)
        for x in (203.145,207.206,210.862):
            self.post(x,-219.827,2.643,3.255,.027)
            self.lantern(x,-219.827,2.381,.976)
        # Wheel-and-wing brass trade device in the middle, not a text billboard.
        x=205.36
        self.box((x,-218.887,2.874),(1.951,.157,.647),PINE,14)
        for u in (-.936,.936):
            self.box((x+u,-218.794,2.874),(.043,.037,.622),BRASS,2)
        for j in [-1,1]:
            self.box((x,-218.791,2.874+j*.304),(1.93,.038,.037),BRASS,2)
            for k in range(3):
                self.beam((x+j*.247,-218.77,2.799+.063*k),(x+j*(.566+.105*k),-218.77,2.834+.084*k),.019,GOLD,2)
        self.loop((x,-218.783,2.874),.223,.022,GOLD,2,st.UP,26)
        for ang in np.arange(0,pi,pi/6):
            d=.203*cos(ang);e=.203*sin(ang)
            self.tube((x-d,-218.78,2.874-e),(x+d,-218.78,2.874+e),.011,BRASS,2)
        self.cyl((x,-218.751,2.874),.049,.051,GOLD,2,st.UP)
        # Rear windscreen of tongue-and-groove timber and alternating frosted panes.
        self.box((207.95,-222.323,.63),(11.446,.139,.999),WALNUT,1)
        for j in range(16):
            x=202.515+.722*j
            self.box((x,-222.343,1.908),(.699,.09,1.498),'89613b' if 1<j<7 else '52616a',4 if 1<j<7 else 17)
            self.box((x-.345,-222.268,1.907),(.062,.117,1.573),OAK,1)
            self.box((x,-222.262,2.285),(.713,.059,.044),PINE,14)
        for h in (1.134,2.684):self.box((207.95,-222.233,h),(11.522,.184,.123),PINE,14)
        self.box((205.42,-220.872,.742),(3.829,.622,1.171),PINE,14)
        for h in (.269,1.168):self.box((205.42,-220.509,h),(3.808,.066,.061),BRASS,2)
        for x in (203.654,204.82,205.994,207.167):self.box((x,-220.527,.732),(.074,.081,.897),OAK,1)
        self.box((205.42,-220.874,1.286),(4.036,.857,.115),OAK,1)
        self.box((205.42,-220.452,1.277),(4.05,.058,.062),BRASS,2)
        for j in range(4):
            self.box((206.727,-220.771,1.367+.054*j),(.447,.328,.05),RED if j%2 else DARK,10,zrot(.066*j))
            self.box((206.73,-220.758,1.369+.054*j),(.421,.321,.021),IVORY,18,zrot(.066*j))
        for x,y in [(205.347,-220.62),(205.523,-220.634),(205.265,-220.83)]:
            self.box((x,y,1.351),(.153,.109,.009),IVORY,18,zrot(-.23))
            self.box((x-.048,y+.011,1.361),(.018,.093,.007),RED,1,zrot(-.23))
        self.cyl((204.891,-220.688,1.369),.096,.042,DARK,13)
        self.sphere((204.891,-220.688,1.417),(.074,.074,.067),BRASS,2)
        self.cyl((204.891,-220.688,1.488),.03,.052,GOLD,2)
        self.post(204.232,-220.812,1.332,1.704,.025,BRASS,2)
        self.cyl((204.232,-220.812,1.367),.13,.037,IRON,6)
        self.cyl((204.232,-220.812,1.754),.117,.19,IVORY,4)
        self.cyl((204.232,-220.812,1.861),.161,.042,PINE,14)
        self.cyl((204.232,-220.812,1.918),.11,.061,PINE,14)
        # Station keeper, ledger clerk. Controlled sleeve-to-desk hand contact.
        self.sphere((205.738,-221.341,1.262),(.221,.173,.354),st.BLUE,10)
        self.sphere((205.738,-221.331,1.475),(.274,.153,.149),st.BLUE,10)
        self.cyl((205.738,-221.347,1.612),.088,.173,IVORY,18)
        self.sphere((205.738,-221.338,1.748),(.124,.135,.169),'a67e63',11)
        self.sphere((205.738,-221.208,1.715),(.029,.038,.038),'b38466',11)
        self.cyl((205.738,-221.341,1.876),.164,.031,DARK,10)
        self.cyl((205.738,-221.341,1.944),.139,.098,st.BLUE,10)
        self.cyl((205.738,-221.341,1.916),.142,.03,BRASS,2)
        for k in range(3):self.sphere((205.738,-221.177,1.524-.061*k),.019,GOLD,2,low=True)
        for k in [-1.,1.]:
            self.tube((205.738+.19*k,-221.31,1.516),(205.738+.315*k,-221.134,1.414),.073,st.BLUE,10)
            self.tube((205.738+.315*k,-221.134,1.414),(205.73+.119*k,-220.932,1.425),.063,st.BLUE,10)
            self.sphere((205.729+.139*k,-220.875,1.413),(.049,.101,.041),'ba8f69',11,low=True)
            self.sphere((205.738+k*.046,-221.204,1.754),(.018,.01,.009),DARK,11,low=True)
        # Bench for waiting, luggage trolley, travel cases and the rain cloak of a porter.
        for j in range(4):
            self.box((210.738,-221.594-.119*j,.573),(3.36,.104,.059),OAK,1)
            self.box((210.738,-222.078,.726+.115*j),(3.356,.051,.086),OAK,1)
        for x in (209.365,212.07):
            for y in (-221.601,-221.97):self.post(x,y,z,.574,.036)
            self.post(x,-222.078,z,1.133,.038)
            self.tube((x,-222.078,.539),(x,-221.535,.539),.045)
        self.case(211.649,-221.798,.61,.638,.369,.429,RED)
        self.trolley(201.138,-220.069,z,1)
        # Catch the folded edge of a storm cover and a pale tied label.
        self.box((200.664,-220.041,z+1.501),(.754,.598,.035),FROST,10)
        self.box((200.318,-220.041,z+1.333),(.056,.594,.328),FROST,10,xrot(.074))
        self.box((200.863,-219.73,z+1.307),(.162,.018,.088),IVORY,18,yrot(.219))
        for dy in [-.141,.121]:self.box((200.664,-220.04+dy,z+1.525),(.77,.026,.017),PINE,10)
        self.person(202.589,-220.051,z,1.634,PINE,st.BLUE,2)
        self.tube((202.351,-219.773,1.229),(202.137,-219.724,1.265),.055,PINE,10)
        self.tube((202.375,-220.279,1.202),(202.174,-220.382,1.246),.055,PINE,10)
        self.sphere((202.162,-219.735,1.251),.061,'815b45',11,low=True)
        self.sphere((202.169,-220.382,1.251),.061,'89654d',11,low=True)
        self.person(209.328,-220.986,z,-.481,'754940','4f3929',1)
        self.person(210.145,-220.632,z,1.754,'3b424f',DARK,0)
        self.case(208.844,-220.907,z,.554,.375,.397,'6a4031')
    def furniture(self):
        # Stable bucket and water drawn into a riveted cast-iron trough beside the queue.
        x=216.9;y=-220.37
        for s in (-1,1):
            self.box((x+s*.72,y,.383),(.242,.538,.5),IRON,6)
            self.box((x+s*1.017,y,.746),(.066,.724,.39),PINE,14)
            self.box((x,y+s*.324,.746),(2.05,.078,.398),PINE,14)
            self.box((x,y+s*.324,.925),(2.073,.097,.057),BRASS,2)
            for u in np.linspace(-.92,.92,7):self.sphere((x+u,y+s*.374,.844),.019,GOLD,2,low=True)
        self.box((x,y,.833),(1.97,.572,.066),'687974',13)
        self.post(x+.679,y-.515,GRADE,1.315,.089,PINE)
        self.tube((x+.679,y-.515,1.265),(x+.679,y-.061,1.265),.041,BRASS,2)
        self.post(x+.679,y-.061,1.173,1.265,.041,BRASS,2)
        self.cyl((x-1.408,y,.388),.195,.496,OAK,1)
        for h in (.189,.575):self.cyl((x-1.408,y,h),.201,.05,IRON,6)
        self.loop((x-1.408,y,.55),.199,.015,IRON,6,st.UP,16,0.,pi)
@lru_cache(1)
def parts():
    a=tr.Assembly();s=Rank();s.stand();s.furniture();a.place(s,V([0.,0.,0.]))
    for x,y,coat,horse in BERTHS:
        turnout(a,x,y,coat,horse)
        a.smoke(V([[x-1.179,y,.032],[x+2.391,y,.032]]),[1.69,1.305],DARK,[.429,.345],3)
    return a.finish()
def fixed(s):tr.promote(s,parts()[0])
def mesh():return parts()[1]
def billboards(t):return parts()[2]

