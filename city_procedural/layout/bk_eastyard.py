"""Red-brick courts. Invented household lot on the shared East street. No narrative reenactment."""
from coal import *
import bk_fx as craft
COAL='302E2E';OAK='624535';WOOD='825B3B';RUST='784735';TIN='666962';DARK='211F1F';POT='715340'
WET='424747';PAPER='BBA68A';TEA='877259';LINEN='A99F84'
X=151.5;Y=271.
def P(x,y,z):return V([X+x,Y+y,z])
def person(s,m,x,y,z,a,shape,coat,prop='none',seed=0):
    opts=[X+x,Y+y,a,.0,1.-(seed%5)*.024,shape,coat,'262523','AB8063','7D6147',prop,seed*1.73,seed,True]
    before=[len(q) for q in s.parts];i=len(m.tris)
    craft.performer(s,m,0,opts,0.)
    for j,items in enumerate(s.parts):
        for k in range(before[j],len(items)):
            row=list(items[k]);row[2]+=z-.137;items[k]=row
    for k in range(i,len(m.tris)):m.tris[k]=tuple(v+V([0.,0.,z-.137]) for v in m.tris[k])
def box(s,x,y,z,w,d,h,c,mat=1,R=None):s.box(P(x,y,z),(w,d,h),c,mat,R)
def rod(s,a,b,r,c,mat=6):s.line(P(*a),P(*b),r,c,mat,True)
def ring(s,x,y,z,r,e,c,mat=6,R=None,n=12):s.loop(P(x,y,z),r,e,c,mat,R,n)
def post(s,x,y,z,r,h,c,mat=6,R=None):s.cyl(P(x,y,z),r,h,c,mat,R)
def ball(s,x,y,z,r,c,m=10):s.sphere(P(x,y,z),r,c,m,low=True)
def tub(s,x,y,r,z=.0,brim=True):
    for j in range(16):
        t=tau*j/16
        box(s,x+r*cos(t),y+r*sin(t),z+.37,.056,r*.416,.74,'76533F' if j%3 else '624735',33,zrot(t))
    for h in (.119,.615):ring(s,x,y,z+h,r+.026,.028,COAL,n=16)
    post(s,x,y,z+.139,r,.27,OAK,1)
    if brim:post(s,x,y,z+.534,r-.027,.028,'57544B',32)
def bucket(s,x,y,z):
    # Turned galvanized pail, rolled rim, stave hoops, wire handle and wooden grip.
    for i in range(5):
        h=.065*i
        post(s,x,y,z+.034+h,.132+.009*i,.072,'625F55' if i%2 else '666154',32)
    for h,r in ((.029,.139),(.102,.151),(.263,.169),(.32,.18)):
        ring(s,x,y,z+h,r,.008,'867458',32,n=22)
    post(s,x,y,z+.33,.164,.01,'35352F',13)
    for j in (-1,1):
        post(s,x+j*.169,y,z+.273,.023,.037,'8D7857',2,yrot(pi*.5))
    s.loop(P(x,y,z+.278),.172,.006,'605744',32,xrot(pi*.5),16,0,pi)
    post(s,x,y,z+.446,.013,.118,'57412D',1,yrot(pi*.5))
def glazing(s,x,y,z,lit=True):
    box(s,x,y,z,1.088,.116,1.506,'C9A065' if lit else '354041',4 if lit else 17)
    for j in [-1,0,1]:
        box(s,x+j*.54,y-.095,z,.043,.089,1.535,OAK,1)
        box(s,x,y-.093,z+j*.74,1.106,.094,.057,OAK,1)
    box(s,x,y-.165,z-.837,1.347,.343,.161,'7B6656',0)
def stairs(s,x,y,z):
    for sign in [-1,1]:
        ox=x+.746*sign
        rod(s,(ox,y,z-.08),(ox,y+4.31,z+3.),.108,OAK,1)
        rod(s,(ox,y,z+1.),(ox,y+4.31,z+4.08),.034,COAL,6)
        for j in range(7):rod(s,(ox,y+j*.706,z+j*.51),(ox,y+j*.706,z+j*.51+1.02),.027,COAL,6)
    for j in range(17):box(s,x,y+.25*j,z+.18*(j+1),1.51,.294,.091,'6C5340',1)
def floorplate(s,m):
    rng=random.Random(286)
    # Independent 3–5 floor rooming tenements face the public street. Central arch admits a shared court.
    for side in [-1,1]:
        for i,(w,x,h) in enumerate(((8.23,5.97,15.82),(7.75,14.05,12.81),(8.11,22.09,15.01),(8.23,30.279,13.472))):
            x*=side;col=rng.choice(['724239','804E41','693F36','754334'])
            box(s,x,4.74,h*.5,w,9.45,h,col,22.05 if h>14. else 22.04)
            box(s,x,4.74,h+.261,w+.22,9.755,.379,'343137',9)
            box(s,x+1.33,4.36,h+1.065,1.285,.977,2.566,'523B35',8)
            for j in [-1,1]:post(s,x+1.33+j*.284,4.36,h+2.622,.198,.819,RUST,8)
            for k in range(3):
                a=x+side*(2.84-1.55*k)
                if rng.random()<.46:box(s,a,-.111,1.206,1.091,.168,2.431,'49362D',1)
            for h1 in (2.938,6.04,9.237):
                box(s,x,-.091,h1,w+.035,.313,.128,'795949',8)
            for t in range(5):
                px=x+rng.uniform(-2.6,2.6);z=rng.choice([.28,2.963,6.114,9.042])
                for n in range(rng.randint(1,5)):
                    box(s,px+n*.247,-.062,z+.068*(n%2),.244,.148,.126,rng.choice(['61392B','805844','695749','9C7454']),8)
        # Two deep parallel side wings. The galleries borrow daylight from the narrow space.
        box(s,side*22.814,24.,7.45,23.069,28.86,14.897,'66372D' if side==1 else '764C3A',22.05)
        box(s,side*22.814,24.,14.983,23.34,29.07,.368,'3D3936',9)
        for n in range(5):
            y=11.83+n*5.72
            post(s,side*10.116,y,5.197,.082,10.26,COAL,6)
            for j in range(4):
                z=.137+j*3.06
                box(s,side*11.28,y+1.07,z+1.023,.174,1.198,2.044,'533C2D',1)
                if j:
                    box(s,side*10.487,y+.58,z-.124,1.837,5.648,.248,'614436',1)
                    box(s,side*9.647,y+.58,z+.924,.079,5.691,.08,COAL,6)
                    for k in range(9):box(s,side*9.65,y-2.09+.645*k,z+.475,.05,.05,.931,COAL,6)
        stairs(s,side*8.397,13.5,.137)
        stairs(s,side*8.397,21.5,3.197)
        for j in range(2):
            yy=18.38+j*8
            box(s,side*8.431,yy,3.163+j*3.06,2.62,1.71,.139,OAK,1)
            for xx in (-.958,.958):
                box(s,side*8.431+xx,yy,1.61+j*1.52,.125,.153,3.22+j*3.04,COAL,6)
        for x in (7.46,12.67,21.48,29.36):
            post(s,x*side,9.527,6.35,.079,12.71,COAL)
        for i in range(10):
            box(s,side*20.826+(i%5)*2.19,21.978+(i//5)*12.96,15.228,1.,1.05,2.544,OAK,8)
    # Inset brick tunnel with a clear tread. Masonry voussoirs spring above carts, not hero heads.
    box(s,0,4.73,9.02,3.701,9.426,10.584,'735043',22.03)
    for x in [-1.744,1.744]:
        box(s,x,4.73,1.9,.315,9.457,3.84,'57433B',8)
        box(s,x,4.73,.37,.514,9.471,.74,'5D554E',0)
        box(s,x,4.731,2.47,.487,9.476,.219,'93806D',0)
    for j in range(18):
        a=(j+.5)*pi/18
        box(s,1.751*cos(a),4.715,2.588+1.155*sin(a),.342,9.728,.515,'805A46' if j%2 else '815E49',8,yrot(a-pi*.5))
    for y in [2.5,7.71]:
        box(s,.0,y,3.19,.195,.195,.261,'EAC080',4)
        box(s,.0,y,3.366,.294,.294,.083,COAL,6)
    box(s,0,22.22,.063,22.85,44.44,.142,'564A46',19)
    # Rear tenement and one open ground-floor room; a passage runs through the left-hand wing.
    for x in (-21.747,21.747):
        box(s,x,44.958,6.971,25.16,13.493,13.922,'77463C',22.04)
        box(s,x,44.958,14.04,25.45,13.76,.311,COAL,9)
    box(s,0,44.981,8.696,18.395,13.72,11.282,'73493B',22.04)
    box(s,0,44.981,14.536,18.59,13.97,.362,LEAD,9)
    box(s,-3.,45.,1.62,12.,13.661,3.14,'754035',8)
    box(s,8.326,45.,1.629,2.635,13.661,3.14,'743D32',8)
    for x in (-7.,-3.35,.114):glazing(s,x,38.109,1.653,x>0.)
    box(s,5.,43.278,1.593,4.93,.201,2.932,'846145',8)
    for j in range(13):
        box(s,5.,38.346+j*.371,.167,4.348,.361,.075,OAK,1)
    for side in [-1,1]:
        box(s,5+side*1.707,38.2,1.398,.682,.255,2.718,'744236',8)
    box(s,5.,38.2,2.74,4.5,.281,.63,'744236',8)
    box(s,5.,38.293,.222,3.451,.66,.216,WOOD,1)
    # Domestic heat source, narrow bed, single shelf, work stool; not an upscale apartment.
    box(s,5.96,41.637,.467,1.175,2.621,.652,OAK,1)
    box(s,5.96,41.637,.869,1.184,2.66,.265,'8C775D',10)
    ball(s,6.1,42.47,1.,(.472,.405,.196),'A6987E')
    box(s,6.012,41.116,.972,1.235,1.553,.19,'595C54',10)
    post(s,3.688,41.127,.559,.463,.776,'312D2A',6)
    post(s,3.454,41.361,1.817,.103,2.141,'423833',6)
    post(s,3.712,41.045,1.078,.194,.27,'614838',6)
    box(s,4.1,42.958,1.461,1.566,.319,.102,WOOD,1)
    for j in range(4):post(s,3.535+j*.326,42.9,1.669,.104,.319,'876C4B',1)
    box(s,5.,41.01,2.64,.189,.188,.174,'BB8759',4)
    box(s,5.,41.01,2.852,.033,.033,.373,COAL,6)
LEAD='3B4042'

def washing(s,m):
    rr=random.Random(3610)
    # A single standpipe supplies three household tubs via a gully.
    box(s,-1.8,21.42,.206,3.83,2.185,.158,'72665A',0)
    post(s,-1.85,21.43,.869,.138,1.244,'31423C',6)
    for z in (.404,1.21,1.484):post(s,-1.85,21.43,z,.184,.094,'806240',2)
    rod(s,(-1.84,21.43,1.302),(-1.84,20.889,1.302),.061,'36483C',6)
    post(s,-1.84,20.888,1.24,.064,.227,COAL,6)
    ball(s,-1.85,21.42,1.589,(.173,.173,.137),'41493B',6)
    rod(s,(-1.85,21.43,1.538),(-1.185,21.43,1.7),.046,COAL,6)
    rod(s,(-1.185,21.43,1.7),(-.943,21.43,1.42),.045,WOOD,1)
    post(s,-1.84,20.888,.882,.013,.529,'A5A492',12)
    bucket(s,-1.84,20.889,.29)
    for j in range(2):
        bucket(s,-3.35+j*.494,20.596,.287)
    for j in range(18):box(s,-.379,20.22+j*.138,.284,.452,.054,.032,'393532',6)
    for j in range(23):
        box(s,-.375,17.97-j*.627,.141,.52,.619,.043,'292724',13)
        for sg in [-1,1]:box(s,-.379+.293*sg,17.963-j*.627,.174,.089,.617,.098,'675F53',0)
    for i,(x,y) in enumerate(((-4.16,25.14),(-4.17,27.57),(-1.35,25.38))):
        tub(s,x,y,.569,.135)
        # Angled wooden washboard with ridged zinc face.
        box(s,x,y+.24,.969,.519,.088,.863,'8E6944',1,xrot(-.632))
        for j in range(14):
            dz=(j-6.5)*.048
            box(s,x,y+.203+sin(.632)*dz,.984+cos(.632)*dz,.42,.035,.022,'827768',32,xrot(-.632))
        ball(s,x+.195,y-.186,.77,(.28,.223,.146),['B9AC8E','938A76','635C5C'][i])
        bucket(s,x+.708,y+.807,.137)
    # Sorting bench, bundles, pulley and patched garments.
    for x in [1.22,3.48]:
        for y in [24.816,25.754]:box(s,x,y,.561,.099,.115,.834,OAK,33)
    box(s,2.36,25.31,1.0,2.681,1.29,.145,OAK,33)
    # A covered corner, thorny film of steam and cinders, not a decorative promenade.
    for x in (-6.71,5.41):
        for y in (23.164,29.613):post(s,x,y,1.764,.081,3.351,WOOD,1)
    for y in (23.149,29.635):
        box(s,-.69,y,3.434,12.334,.148,.168,WOOD,1)
    for i in range(15):
        if i in (6,9):continue
        box(s,-6.582+i*.86,26.39,3.601,.836,6.844,.129,'65513C',1,xrot(.032))
    for x in (-6.647,5.37):
        rod(s,(x,23.182,2.421),(x,24.633,3.526),.061,OAK,1)
    # Communal clothes on lines within the deep court, separate from street laundry.
    for k,yy in enumerate((11.77,16.51,31.117,35.51)):
        sag=.802+k*.111
        def pt(u,z):return (-9.65+19.3*u,yy+.326*sin(u*4.7+k)+.07*z,5.763+1.82*(k%2)-sag*sin(pi*u)+z)
        for i in range(21):rod(s,pt(i/21,0.),pt((i+1)/21,0.),.015,'70543E',1)
        for j in range(12):
            u=.039+j*.078;ww=rr.uniform(.036,.068);height=rr.uniform(.581,1.529)
            color=rr.choice(['735644','B5AF9A','908C7A','6D7572','B0A58A','917962','575A4B'])
            for i in range(6):
                def low(q,b):
                    t=u+q/6*ww;x,y,z=pt(t,-b*height)
                    return P(x,y+.096*sin(q*3.2+j*.86)*b,z+.063*b*sin(q*2.37))
                m.q(low(i,0.),low(i,1.),low(i+1,1.),low(i+1,0.),color)
            if j%4==1:
                # Visible darn where a hem has worn through.
                x,y,z=pt(u+.017,-height*.62)
                box(s,x,y-.107,z,.201,.018,.223,'655D4F',10)
    for j,x in enumerate((3.06,3.95,4.84)):
        tub(s,x,13.04,.37,.138,False)
    for i in range(15):
        x=5.71+rr.random()*1.2;y=12.63+rr.random()*.85
        ball(s,x,y,.222+rr.random()*.243,(.198,.184,.168),'262629',15)
    for x,y,angle,style,cloth,job,seed in [
        (3.598,22.19,2.66,'dress','5B423A','basket',2),
        (5.64,31.23,3.033,'porter','353F44','sack',3),
        (1.98,14.926,1.66,'porter','493932','none',6),
        (-5.948,16.914,-.11,'dress','6A4C40','basket',5),
        (6.96,16.824,1.66,'porter','4F4543','none',18)]:
        person(s,m,x,y,.14,angle,style,cloth,job,seed)
    person(s,m,-10.44,17.67,3.19,-.64,'cape','563A32','none',2)
    person(s,m,10.474,25.11,6.255,3.14,'porter','443D39','sack',1)

def labor(s,m):
    # Workers' postures are fitted to the boards, table and cast-iron pump, not generic passers-by.
    def handwork(x,y,a,coat,apron,reach,tilt=.31,skirt=True):
        f=V([cos(a),sin(a),0.]);g=V([-sin(a),cos(a),0.]);up=V([0.,0.,1.])
        def here(dx,dy,z):return P(x,y,.143)+dx*f+dy*g+z*up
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
        shell([(.82,.174,.176,.017),(.994,.129,.149,.039),(1.152,.17,.206,tilt*.45),(1.322,.146,.23,tilt),(1.41,.116,.128,tilt+.038)],coat)
        # Apron and waist tie.
        for i in range(6):
            def p(k,v):
                w=(k-3)/3
                return here((.173+.052*v)+.028*cos(k*2.2),w*(.133+.047*v),.973-v*.589)
            m.q(p(i,0.),p(i+1,0.),p(i+1,1.),p(i,1.),apron)
        for j in (-1,1):
            shoulder=here(tilt,.201*j,1.312)
            hand=P(*reach[int(j==1)])
            elbow=.53*shoulder+.47*hand-.106*f+.074*j*g-.079*up
            s.line(shoulder,elbow,.084,coat,10)
            s.sphere(elbow,.081,coat,10,low=True)
            s.line(elbow,hand,.059,'AE8365',11)
            s.line(elbow,.61*elbow+.39*hand,.074,apron,10)
            s.line(.612*elbow+.388*hand,.57*elbow+.43*hand,.081,apron,10)
            s.sphere(hand,(.053,.043,.057),'A97E5E',11)
            s.sphere(hand-.035*f+.019*g+j*.025*g,.024,'A87A5A',11,low=True)
            s.sphere(elbow-.014*f,.083,coat,10,low=True)
        s.sphere(here(tilt+.131,.0,1.451),(.115,.108,.144),'916E56',11,zrot(a),True)
        s.sphere(here(tilt+.067,.0,1.523),(.136,.117,.127),'514132',10,zrot(a),True)
        s.sphere(here(tilt+.131,.0,1.579),(.134,.132,.083),apron,31,zrot(a))
        s.sphere(here(tilt+.071,.0,1.479),(.119,.123,.122),apron,31,zrot(a),True)
        s.sphere(here(tilt+.215,.0,1.446),(.061,.067,.06),'A27B5C',11,zrot(a))
        if skirt:s.sphere(here(tilt-.031,.0,1.51),.091,'382E2A',10,low=True)
    handwork(-4.162,24.309,pi*.5,'704236','AB9A79',[(-3.985,25.189,1.022),(-4.304,25.161,.986)])
    handwork(2.151,24.23,pi*.5,'355656','A5977C',[(2.386,25.056,1.406),(1.97,25.11,1.469)],.28)
    handwork(-.606,21.970,-2.09,'453F38','705942',[(-.97,21.437,1.463),(-1.017,21.43,1.56)],.11,False)
    handwork(-4.06,28.384,-pi*.5,'5A3D3B','876B4D',[(-4.26,27.85,1.14),(-4.03,27.857,1.177)])
    for k in range(8):
        def q(j,h):return P(-4.31+j*.048,25.211-h*.265+.026*sin(j*2.776),1.07-.384*h-.036*sin(j*.522+1.32*h))
        m.q(q(k,0),q(k,1.),q(k+1,1.),q(k+1,0.),'BBAA89')
    for z in [1.207,1.368]:box(s,2.149,25.129,z,.728,.434,.126,'B6AA98',10)
def domestic(s,m):
    # Cast-off newspapers and a small coal rake, tools stored in easy reach by the only warm corner.
    box(s,3.676,40.692,.55,.377,.092,.249,'241F19',6)
    for j in range(5):box(s,3.535+j*.072,40.639,.561,.024,.037,.146,'AB6033',7)
    for j in range(9):ball(s,3.396+.16*(j%3),40.217+.135*(j//3),.252,(.109,.13,.097),'302A24',15)
    post(s,3.756,41.041,1.218,.215,.038,COAL,6)
    post(s,3.771,41.049,1.271,.058,.096,'746452',1)
    bucket(s,3.645,39.14,.217)
    box(s,5.489,40.583,1.146,.307,.731,.209,'5E4340',10,zrot(.094))
    box(s,5.854,41.021,1.108,1.379,.289,.053,'9F8C77',10,zrot(.035))
    box(s,6.167,39.348,.531,.571,.533,.698,'6F523B',1)
    for j in range(5):box(s,6.167,39.042,.284+.11*j,.568,.055,.055,OAK,1)
    for j in range(4):box(s,6.17+.023*j,39.396,.91+.015*j,.478,.286,.014,'B8AA8D',10,zrot(.145*j))
    post(s,6.277,39.109,.974,.086,.173,'998B79',3)
    box(s,4.122,42.941,1.454,1.619,.453,.068,OAK,1)
    for j in [-1,1]:
        box(s,4.9+j*1.404,38.229,1.491,.122,.368,2.644,'463D34',1)
        for k in range(4):
            x=4.986+j*(1.269-.067*k)
            box(s,x,38.153+.061*cos(k*2.812),1.553,.076,.071,2.33,'735447' if k%2 else '635444',10)
    # A children's pallet under the work shelf avoids claiming this was a private apartment.
    box(s,4.28,42.494,.437,1.534,.641,.461,OAK,1)
    ball(s,4.315,42.523,.721,(.682,.245,.165),'8E845F')
    for j in range(4):box(s,-4.122+j*.226,18.069,.274,.205,.435,.293,'675849',8)
    # Wooden hand barrow parked inside the tunnel, leaving a continuous walker path.
    x=1.02;y=5.42
    box(s,x,y,.588,.744,1.222,.137,OAK,1)
    for j in (-1,1):
        ring(s,x+j*.435,y,.489,.322,.029,COAL,6,yrot(pi/2),16)
        for a in np.arange(0,pi,.53):
            rod(s,(x+j*.435,y+.3*cos(a),.489+.3*sin(a)),(x+j*.435,y-.3*cos(a),.489-.3*sin(a)),.018,WOOD,1)
        rod(s,(x+j*.299,y+.67,.551),(x+j*.299,y-1.73,.921),.042,OAK,1)
    for k in range(3):ball(s,x,y+.19-.19*k,.761+.093*k,(.33,.263,.164),'776653')


def folded_textiles(s,m):
    # Longitudinal and cross folds on the wet load over the rim of each tub.
    from linen import bale
    for k,(x,y) in enumerate(((-4.16,25.14),(-4.17,27.57),(-1.35,25.38))):
        # An actual hollow stave rim, iron nail heads and visibly wet metal washboard slats.
        for j in range(20):
            a=tau*j/20
            for z in (.265,.758):ball(s,x+.606*cos(a),y+.606*sin(a),z,.012,'7B6957',2)
        for j in [-1,1]:
            box(s,x+.271*j,y+.244,.992,.061,.091,1.036,'694431',33,xrot(-.632))
        box(s,x,y+.528,1.387,.606,.087,.105,'714F34',33,xrot(-.632))
        def v(i,j):
            u=i/22.;t=j/24.;a=(u-.5)*.433
            wrinkle=.033*sin(20.*u+2.91*t)+.014*cos(u*47.-t*3.)
            # Draped out of the basin over the rim, ending in a hanging wet hem.
            d=.374+.223*sin(t*1.981)+.041*t
            h=.905-.48*max(0.,t-.55)-.102*(1.-min(1.,t/.487))
            return P(x+a+.047*k,y-d+.68*wrinkle,h+.65*wrinkle+.061*sin(t*3.14))
        for i in range(22):
            for j in range(24):
                color='7D4434' if i in (3,5) and k==2 else ['B1A58D','7D7869','A98F77'][k]
                m.q(v(i,j),v(i+1,j),v(i+1,j+1),v(i,j+1),color,31)
    # Ready for the handcart: cross-tied with two narrow faded red selvedge lines.
    bale(s,P(2.993,25.36,1.073),.924,.094)
    bale(s,P(3.012,25.376,1.334),.865,-.054)
    for x in [4.922,5.65]:
        for y in [25.61,26.187]:box(s,x,y,.395,.094,.079,.523,OAK,33)
    box(s,5.272,25.87,.683,.935,.724,.09,OAK,33)
    bale(s,P(5.262,25.869,.733),1.03,.006)
    # The last crease is pressed flat under both hands. Weight drops the free edge below the bench.
    def point(i,j):
        u=(i/31.);t=(j/24.)
        x=1.13+1.293*u
        y=24.747+1.024*t
        z=1.092+.025*sin(31.*u+t*5.42)*(.2+.8*t)+.012*sin(29.3*t-21.*u)
        if u>.66:z+=.283*smooth((u-.62)/.27)
        if t<.20:z-=.15*max(0.,(.20-t)/.2)
        return P(x,y,z)
    for i in range(31):
        for j in range(24):
            col='774A3A' if i in (4,6) else 'C2B59B'
            m.q(point(i,j),point(i+1,j),point(i+1,j+1),point(i,j+1),col,31)
    # Individual planks, edge wear and dark nails on the old sorting bench.
    for j in range(7):
        y=24.748+j*.184
        box(s,2.365,y,1.074,2.692,.181,.016,['604532','714C30','64452E'][j%3],33)
        for q in (1.218,3.438):post(s,q,y,1.086,.014,.008,'433B33',32)
    for i in [-1,1]:
        x=2.34+1.105*i
        rod(s,(x,24.795,.503),(x,25.334,.936),.041,'684632',33)
        rod(s,(x,25.777,.548),(x,25.374,.934),.046,'725035',33)

@lru_cache(1)
def make():
    s=Shapes();m=craft.Mesh();floorplate(s,m);washing(s,m);labor(s,m);domestic(s,m);folded_textiles(s,m)
    return s.freeze(),m.packed()
def fixed(s):
    for a,b in zip(s.parts,make()[0]):a.extend(b)
def mesh():return make()[1]
def billboards(t):
    q=[]
    for j in range(3):
        for i in range(12):
            u=(t*.537+i/12.+.1*j)%1.
            q.append((X+[-4.16,-4.17,-1.35][j]+u*.29+.167*sin(t*1.3+j+u*6.1),Y+[25.14,27.57,25.38][j]+u*.277,.74+1.511*u,.298+.723*u,.832,.792,.725,.079*(1.-u),1.))
    return np.asarray(q,'f4')
def steps():
    from visits import walk
    def eye(x,y,z,q):return walk(X+x,Y+y,z,P(*q),t=49.35,id=7)
    return [('red brick | household passage',eye(-7.6,-10.0,0.,(-.61,0.,3.21))),('tunnel | looking into shared court',eye(-.39,-2.26,.138,(.81,8.,1.981))),('gallery | borrowed daylight',eye(.34,9.759,.137,(.0,21.688,4.681))),('standpipe | one supply',eye(-2.98,17.89,.137,(-1.26,21.54,1.224))),('linen | washing under lean-to',eye(.851,23.17,.137,(-3.393,25.7,1.162))),('finishing | paid bundles',eye(6.417,24.399,.137,(2.781,25.326,1.132))),('rear room | one hearth',eye(5.11,36.07,.137,(5.04,40.29,1.231))),('upper gallery | stair to landing',eye(-8.32,18.425,3.22,(2.178,26.79,2.935)))]

