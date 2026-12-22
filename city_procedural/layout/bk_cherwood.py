"""15 Minsk Street. An invented rentable study at a textual address, not a canonical floor plan."""
from coal import *
X,Y=-194.,414.
PLINTH=.545
INK='232A2E'; WOOD='513629';WALNUT='6C4831';VENEER='8E6543';IVORY='D0BFA3';STONE='938877'
BRASS='A37B44';GLASS='E5C486';LEAD='393E43';IRON='2F3332';WAX='8F3A2C'
NORTH='6B5342';PINE='4B5C54'
@lru_cache(1)
def make():
    s=Shapes()
    raw=[]
    def P(x,y,z):return V((X+x,Y+y,z))
    def B(x,y,z,w,d,h,col,m=0,R=None):s.box(P(x,y,z),(w,d,h),col,m,R)
    def L(a,b,r,col,m=0,cheap=True):s.line(P(*a),P(*b),r,col,m,cheap)
    def C(x,y,z,r,h,col,m=0,R=None):s.cyl(P(x,y,z),r,h,col,m,R)
    def S(x,y,z,r,col,m=0):s.sphere(P(x,y,z),r,col,m,low=True)
    def E(x,y,z,r,e,col,m=0,R=None,n=18,a=0,b=tau):s.loop(P(x,y,z),r,e,col,m,R,n,a,b)
    def tri(a,b,c,col,m):
        a,b,c=P(*a),P(*b),P(*c);n=norm(np.cross(b-a,c-a))
        for p in (a,b,c):raw.append([*p,*n,*rgb(col),m])
    def number(x,y,z,height):
        # Narrow engraved figures in old brass; no billboard text.
        h=height;w=.47*h
        B(x,y,z,h*1.93,.044,h*1.59,'372D26',1)
        B(x,y-.024,z,h*1.78,.016,h*1.475,'B89556',2)
        B(x,y-.034,z,h*1.69,.016,h*1.39,'192A2F',14)
        for sign in [-1,1]:S(x+sign*h*.739,y-.049,z,.011,'B59053',2)
        for dx,pts in [(-.314,[(-.36,.297),(0,.5),(0,-.49)]),(-.314,[(-.37,-.5),(.39,-.5)]),(.292,[(.44,.5),(-.41,.5),(-.47,.06),(-.28,.12),(.19,.12),(.449,-.01),(.449,-.29),(.25,-.456),(-.137,-.498),(-.471,-.422)])]:
            for (u,v),(a,b) in zip(pts,pts[1:]):
                L((x+dx*h+u*w,y-.05,z+v*h),(x+dx*h+a*w,y-.05,z+b*h),.011,'F1D089',2)
    def sash(x,y,z,w,h,sg,col,full=False):
        if not full:B(x,y-sg*.047,z,w,.09,h,col,4 if col==GLASS else 12)
        for i in (-1,1):
            B(x+i*w*.507,y-sg*.12,z,.083,.165,h+.18,WOOD,1)
            B(x,y-sg*.122,z+i*h*.51,w+.21,.157,.088,'B3A180',1)
        B(x,y-sg*.146,z,w,.119,.071,'AD9774',1)
        for i in (-1,1):B(x+i*w*.161,y-sg*.151,z,.031,.069,h,'AA9679',1)
        for i in (-1,1):B(x,y-sg*.149,z+i*h*.243,w,.061,.034,'BAAC8E',1)
        B(x,y-sg*.122,z-h*.5-.132,w+.424,.451,.158,STONE,3)
        B(x,y-sg*.082,z+h*.5+.133,w+.41,.317,.161,'A58F73',3)
    def entry(x,y,level,opened=False):
        # Ash timber panels pivot about the right hinge; the genuinely open hall continues to the stairs.
        a=-1.213 if opened else .0
        def door(dx,dz,w,h,dep,c,m,off=.0):
            px=dx-.68;py=-off
            B(x+.68+px*cos(a)-py*sin(a),y+px*sin(a)+py*cos(a),level+dz,w,dep,h,c,m,zrot(a))
        door(.0,1.162,1.36,2.324,.116,'313C38',1)
        for i in [-1,1]:
            for h,zz in [(.716,.55),(.97,1.655)]:
                door(i*.307,zz,.519,h,.066,'664E36',1,.048)
                door(i*.307,zz,.458,h-.063,.062,'243633',1,.071)
        door(0,1.038,.533,.106,.044,BRASS,2,.112)
        door(0,1.044,.418,.049,.047,INK,1,.120)
        # Stone jambs, lintel, transom and doorbell.
        for i in [-1,1]:
            B(x+i*.777,y-.09,level+1.393,.167,.299,2.79,'A08F74',3)
            B(x+i*.777,y-.15,level+.196,.237,.381,.34,STONE,3)
        B(x,y-.105,level+2.823,1.91,.396,.185,STONE,3)
        B(x,y-.201,level+2.954,2.073,.6,.109,'77705F',3)
        B(x,y-.066,level+2.55,1.36,.101,.419,'F1C67B' if opened else '9C7B55',4 if opened else 12)
        for i in [-1,0,1]:B(x+i*.347,y-.137,level+2.55,.034,.056,.451,WOOD,1)
        B(x-.833,y-.279,level+1.17,.098,.051,.188,'5C4B35',2)
        S(x-.834,y-.321,level+1.204,.044,'E0BE6F',2)
        if opened:number(x-1.214,y-.282,level+1.674,.262)
        if opened:
            B(x-1.214,y-.143,level+1.674,.53,.344,.458,STONE,3)
        for j in range(3):
            h=(j+1)*level/3
            B(x,y-1.18+j*.411,h*.5,2.13,.435,h,'796D5F',0)
        B(x,y-.039,level*.5,1.552,.314,level,'837668',3)
        B(x,y-.068,level+.011,1.369,.15,.022,'8C6B42',2)
        for k in [-1,1]:
            L((x+k*.998,y-1.41,.035),(x+k*.998,y-1.41,.986),.035,INK,6)
            L((x+k*.998,y-1.41,.986),(x+k*.998,y-.07,1.393),.031,INK,6)
            S(x+k*.998,y-1.41,1.039,.062,BRASS,2)
    def fence(x1,x2,y):
        if x2-x1<.1:return
        B(.5*(x1+x2),y,.161,x2-x1,.316,.319,'857763',0)
        B(.5*(x1+x2),y,.318,x2-x1,.351,.067,'AEA18D',0)
        for z in (.493,1.101):B(.5*(x1+x2),y,z,x2-x1,.052,.044,IRON,6)
        for x in np.arange(x1+.094,x2,.162):
            B(x,y,.784,.032,.041,.9,IRON,6)
            S(x,y,1.273,(.034,.033,.071),IRON,6)
        for x in (x1,x2):
            B(x,y,.736,.303,.342,1.47,'877665',8)
            B(x,y,1.455,.381,.385,.116,'B4A68D',3)
    def bed(xx,y,seed):
        a=random.Random(seed)
        B(xx,y,.098,2.45,3.19,.196,'4E4233',1)
        for i in (-1,1):
            B(xx+1.265*i,y,.151,.14,3.28,.295,'6E5544',8)
            B(xx,y+1.61*i,.145,2.41,.12,.289,'675847',8)
        for i in range(17):
            px=xx+a.uniform(-.96,.96);py=y+a.uniform(-1.37,1.37)
            h=a.uniform(.17,.46)
            S(px,py,.232+h*.6,(h*.79,h*.88,h),a.choice(['435138','4D553B','4B553F','485143','334D3B']),10)
    def house(x,y,w,sg,k,hero=False):
        r=random.Random(k+171);d=11.8;z=[7.71,8.13,8.03][k%3]
        col=['926854','866657','887063','8E6E59','8D7969','805C4D'][k%6]
        B(x,y+sg*d*.5,.271,w,d,.542,'837968',0)
        if not hero:
            B(x,y+sg*d*.5,z*.5,w,d,z,col,8)
            sash(x-1.68,y,2.08,2.488,1.941,sg,GLASS if k%3!=2 else '3C4446')
            if sg==1:entry(x+2.28,y-.147,.545)
            else:B(x+2.114,y+.094,1.7,1.259,.154,2.308,WOOD,1)
        else:
            # Exterior shell with no fictitious opaque plate in front of the working room.
            B(0,d-.11,z*.5,w,.222,z,col,8)
            for f in [-1,1]:B(f*(w*.5-.112),d*.5,z*.5,.224,d,z,col,8)
            for lo,hi in [(-w*.5,-3.371),(.692,1.69),(3.127,w*.5)]:
                B((lo+hi)*.5,.13,2.04,hi-lo,.253,3.81,col,8)
            B(-1.339,.1,.864,4.066,.211,.738,col,8)
            B(-1.339,.1,3.563,4.066,.211,.726,col,8)
            B(0,.09,(3.5+z)*.5,w,.191,z-3.5,col,8)
            entry(2.408,-.074,.545,True)
            # Polygonal shaded bay: actual returns, moulded frame, slot for looking inside.
            cc=-1.34
            sash(cc,-.91,2.213,2.61,1.933,1,'352F2C',True)
            for sgn in [-1,1]:
                left=cc+sgn*1.385;right=cc+sgn*2.016
                L((left,-.921,1.176),(right,.052,1.176),.118,'A4947D',3)
                L((left,-.921,3.22),(right,.052,3.22),.133,'A5947B',3)
                L((left,-.912,2.22),(right,.035,2.22),.043,'BCAB8F',1)
                L((left,-.923,1.153),(left,-.923,3.262),.084,'66513B',1)
                L((right,.028,1.14),(right,.028,3.281),.078,'725640',1)
                L((left,-.923,.673),(right,.028,.673),.19,col,8)
                B((left+right)*.5,-.438,.631,1.171,.152,1.17,col,8,zrot(sgn*.991))
                B((left+right)*.5,-.438,3.412,1.18,.14,.35,'483E31',1,zrot(sgn*.991))
            B(cc,-.914,.601,2.77,.194,1.19,col,8)
            B(cc,-.932,3.4,2.818,.297,.337,'6E5C4B',1)
            B(cc,-.481,3.618,3.79,1.154,.169,'453D38',9,xrot(.15))
            study()
        for j in [-1,0,1]:sash(x+j*w*.313,y,5.771,1.464,1.934,sg,GLASS if (j+k)%4==0 else '4F5354')
        B(x,y-sg*.109,3.93,w+.075,.215,.168,'AA967A',3)
        B(x,y-sg*.165,z,.2+w,.442,.245,'A28D73',3)
        # The modest back stairs are used daily by coalmen and cleaners; front gardens do not repeat here.
        rear=y+sg*d
        for xx in (-2.87,.06,2.581):
            sash(x+xx,rear,5.576,1.164,1.662,-sg,GLASS if r.random()<.24 else '363E3D')
        sash(x+2.34,rear,2.116,1.742,1.767,-sg,GLASS if r.random()<.37 else '494F4D')
        B(x-1.567,rear+sg*.087,1.721,1.338,.155,2.431,PINE if r.random()<.5 else WALNUT,1)
        B(x-1.567,rear+sg*.172,2.466,1.004,.078,.662,'BA9D69' if k%2 else '373F3A',12)
        for j in [-1,0,1]:B(x-1.567+j*.47,rear+sg*.232,2.425,.049,.064,.73,'8B7356',1)
        B(x-1.567,rear+sg*.395,3.131,1.834,.922,.167,'5B544A',9,xrot(-.18*sg))
        B(x-1.567,rear+sg*.252,.341,1.458,.492,.355,'786A57',3)
        B(x-1.567,rear+sg*.538,.248,1.508,.351,.157,'7A6E5F',3)
        B(x,rear+sg*.12,z,w+.051,.289,.219,'594D40',1)
        C(x-4.161,rear+sg*.165,z*.51,.083,z+.22,LEAD,6)
        B(x+3.575,rear+sg*.33,.476,1.253,.651,.61,'6A5943',1)
        B(x+3.575,rear+sg*.33,.805,1.284,.728,.072,'443932',1,xrot(.148*sg))
        # Ridge and flues.
        for j in [-1,1]:
            B(x,y+sg*d*(.5+j*.25),z+1.281,w+.13,6.646,.198,'41494D',9,xrot(-sg*j*.418))
        for j in [-1,1]:
            xx=x+j*w*.5
            tri((xx,y,z),(xx,y+sg*d,z),(xx,y+sg*d*.5,z+2.61),col,8)
        B(x+w*.41,y+sg*5.71,z+1.83,1.33,.889,3.71,col,8)
        B(x+w*.41,y+sg*5.71,z+3.67,1.51,1.1,.22,'856F5C',3)
        for i in [-1,0,1]:C(x+w*.41+i*.432,y+sg*5.71,z+4.12,.141,.814,'6B4E40',8)
        if sg>0:
            C(x-w*.5+.226,y-.26,z*.5,.076,z,'403F37',6)
            B(x+2.3,y-4.11,.079,1.45,5.69,.159,'837967',3)
            fence(x-w*.5+.12,x+1.42,y-6.89)
            fence(x+3.28,x+w*.5-.12,y-6.89)
            bed(x-1.68,y-3.995,k)
            for j in range(9):
                B(x+2.3,y-6.66+j*.61,.162,1.404,.592,.019,'887E6E',0)
        B(x,y+sg*12.42,.089,w,1.36,.178,'615C4F',0)
    def study():
        # Four metres of room behind the glass. Floor, partition and landing are traversable.
        for j in range(42):
            B(-4.61+j*.224,5.73,.554,.22,11.4,.028,['795538','76543A','785138'][j%3],1)
        B(-1.798,5.263,2.146,5.46,.206,3.177,'777656',10)
        B(-1.82,2.574,3.968,6.12,5.36,.118,'87765B',10)
        for a,b in [(.0,2.22),(3.44,5.27)]:
            B(.996,(a+b)*.5,2.202,.167,b-a,3.285,'776647',10)
        B(.991,2.83,3.39,.157,1.33,.975,'776647',10)
        for x,lo,hi in [(-4.583,.173,5.263),(.892,.173,2.21),(.892,3.45,5.263)]:
            B(x,(lo+hi)/2,.988,.108,hi-lo,.854,'5A3824',1)
            B(x,(lo+hi)/2,1.445,.17,hi-lo,.101,'8C5C37',1)
        B(-1.846,5.13,1.005,5.43,.087,.892,'63432A',1)
        B(-1.524,2.14,.583,3.645,2.846,.022,'684642',10)
        for j in [-1,1]:
            B(-1.524+j*1.714,2.14,.599,.051,2.64,.009,'AD8D63',10)
            B(-1.524,2.14+j*1.314,.6,3.46,.049,.009,'AD8D63',10)
        # Index shelves: shadowed recesses, individual folios and book bands.
        rng=random.Random(335)
        for i in (0,1):
            u=-3.821+i*3.911
            B(u,4.887,1.923,1.38,.118,2.737,'2C2118',1)
            for j in [-1,1]:B(u+j*.703,4.719,1.923,.084,.48,2.777,WALNUT,1)
            for row in range(7):B(u,4.677,.774+row*.403,1.349,.431,.048,VENEER,1)
            for row in range(6):
                x=u-.643
                while x<u+.556:
                    w=rng.uniform(.052,.119);h=rng.uniform(.224,.346);v=.807+row*.403
                    co=rng.choice(['4F3432','34504C','916942','582E24','374341','4B3E35','84623F'])
                    B(x+w*.5,4.661,v+h*.5,w,.284,h,co,1)
                    B(x+w*.5,4.51,v+h*.814,w*.78,.011,.013,'BA8F5A',2)
                    x+=w+.012
        # An inexpensive mantel and a framed print catching the lamp.
        B(-1.914,4.851,1.148,1.758,.475,1.197,'594337',8)
        B(-1.914,4.605,1.107,1.081,.119,.797,'231D18',15)
        B(-1.914,4.737,1.772,1.967,.607,.143,'775637',1)
        for k in range(9):B(-2.38+k*.116,4.512,.866,.032,.064,.304,INK,6)
        B(-1.914,4.987,2.601,1.32,.158,.913,'6E502D',1)
        B(-1.914,4.898,2.601,1.221,.037,.816,'605C46',10)
        B(-1.914,4.869,2.394,1.211,.028,.383,'373E39',10)
        for j in range(5):
            B(-2.434+j*.141,4.843,2.564,.087,.022,.186+.102*sin(j*1.726),'463C30',10)
        # Hall runner and worn rear staircase to an upper landing.
        B(2.463,2.978,.575,1.094,5.014,.026,'664333',10)
        for j in range(18):
            B(2.68,5.484+j*.272,.648+j*.181,1.56,.283,.18,'624231',1)
            B(3.427,5.473+j*.272,1.128+j*.181,.047,.047,.953,'6B4425',1)
        L((3.427,5.451,1.598),(3.427,10.191,4.778),.058,VENEER,1)
        B(2.66,10.911,3.81,3.33,1.546,.24,'72573C',1)
        # The desk is close enough to see shuffled paper, a pen, cheap tea and toast through the bay.
        x=-1.41;y=.693;z=1.342
        B(x,y,z,2.066,1.011,.082,VENEER,1)
        B(x,y,z-.132,1.974,.898,.244,'583822',1)
        for a in [-1,1]:
            for b in [-1,1]:B(x+a*.854,y+b*.358,.898,.115,.118,.699,WOOD,1)
            B(x+a*.466,y-.466,z-.141,.808,.059,.174,WALNUT,1)
            S(x+a*.466,y-.517,z-.141,.031,BRASS,2)
        B(x-.037,y+.046,z+.05,1.273,.655,.019,'203936',10)
        for j in range(4):
            B(x+.103-.04*j,y+.036,.004*j+z+.066,.528,.39,.004,['B7AE91','E6D6B4','DDCBA8','E0CDB1'][j],10,zrot(.074*j-.07))
        B(x+.555,y-.274,z+.053,.482,.239,.023,'9A805D',1,zrot(-.128))
        B(x+.555,y-.274,z+.068,.461,.218,.015,'DCC79F',18,zrot(-.128))
        for j in range(7):
            B(x+.555,y-.35+.022*j,z+.078,.299-.014*(j%3),.008,.004,'4C443C',10,zrot(-.128))
        C(x-.436,y+.183,z+.101,.074,.109,'1B302E',12)
        C(x-.436,y+.183,z+.174,.049,.037,BRASS,2)
        L((x-.437,y+.184,z+.158),(x-.319,y+.126,z+.485),.009,'352818',1)
        L((x-.336,y+.135,z+.366),(x-.311,y+.113,z+.477),.018,'D3C4AB',18)
        # Warm glass library light: real metal base, shade cap and chimney.
        lx=x-.76;ly=y-.209
        C(lx,ly,z+.103,.139,.112,BRASS,2)
        C(lx,ly,z+.209,.043,.189,BRASS,2)
        S(lx,ly,z+.316,(.119,.119,.083),'99774A',2)
        C(lx,ly,z+.414,.075,.073,LEAD,2)
        S(lx,ly,z+.566,(.143,.143,.188),'F7B950',4)
        C(lx,ly,z+.778,.086,.187,'D8AE75',16)
        E(lx,ly,z+.871,.091,.009,BRASS,2)
        C(lx,ly,z+.456,.155,.032,BRASS,2)
        # Cup and saucer, triangular-cut buttered toast.
        C(x+.725,y+.113,z+.067,.148,.021,IVORY,3)
        C(x+.725,y+.113,z+.139,.088,.149,'EFE0C5',3)
        C(x+.725,y+.113,z+.219,.082,.006,'6D3B1F',1)
        E(x+.817,y+.112,z+.141,.049,.013,IVORY,3,xrot(pi*.5),12,-pi*.5,pi*.5)
        for j in range(2):
            B(x+.529,y+.261,z+.075+.038*j,.178,.133,.036,'A56A35',1,zrot(-.244*j))
        # Empty chair, inverted umbrella in a wire stand.
        B(x-.012,1.65,1.024,.539,.497,.087,'5D412D',1)
        for a in [-1,1]:
            for b in [-1,1]:B(x+a*.227,1.65+b*.214,.807,.051,.054,.464,WALNUT,1)
            B(x+a*.226,1.873,1.322,.046,.071,.644,WALNUT,1)
        B(x,1.869,1.578,.48,.09,.306,'583326',1)
        C(3.61,.64,.802,.184,.475,LEAD,6)
        L((3.6,.64,.83),(3.73,.54,1.467),.079,'283532',10,False)
        E(3.801,.54,1.474,.079,.018,WOOD,1,xrot(pi*.5),10,.0,pi)
        # Cotton curtains use small pleated panels, slightly different widths each side.
        for side in [-1,1]:
            for j in range(6):
                B(-1.346+side*(1.193+.043*j),-.72+.034*sin(j*2.92),2.248,.064,.052,1.984,'9D8365',10)
    for j in range(-3,4):house(j*9.92,0.,9.86,1,j+3,j==0)
    for j in range(-3,4):house(j*9.92+.58,56.,9.86,-1,j+16)
    # Cinder mews rather than ornamental private villa lawns.
    for j in range(-3,4):
        xx=9.92*j
        for side in [-1,1]:
            yy=17.8 if side==1 else 38.
            B(xx,yy,.055,9.71,10,.113,'605340',10)
            B(xx-4.89,yy,.82,.138,10.02,1.651,'806452',8)
            y0=yy+.277*sin(j*3+side);xc=xx+2.26+sin(j*2+side)*.293
            B(xc,y0,1.24,3.583,4.31,2.443,['5F4E43','6A4E36','524945','55483E'][int((j+side)%4)],1)
            # Clamp of split fuel and a little fenced fruit tree mark each separate rented garden.
            B(xx-3.82,yy+.3*side,.454,1.571,1.377,.71,'634B33',1)
            for i in range(6):
                C(xx-4.47+i*.258,yy+.311*side,.867+.04*sin(i*2.277),.128,1.31,'836548',1,xrot(pi*.5))
            if (j+side*2)%3:
                u=xx-3.63;v=yy+2.49*side
                C(u,v,1.46,.078,2.875,'473927',1)
                for a in range(4):
                    th=a*2.391+j;px=u+.588*cos(th);py=v+.671*sin(th);h=2.366+a*.401+.216*cos(j*1.64)
                    L((u,v,1.247),(px,py,h),.036,'4D3E31',1)
                    S(px,py,h,(.71,.726,.801),['414C32','404F36','384939','46503D'][a],10)
            for i in range(2):
                wx=xx-2.47+i*1.144
                B(wx,yy+3.883*side,.156,.957,1.661,.156,'594B39',1)
                for q in range(3):B(wx-.304+q*.307,yy+3.883*side,.277,.233,1.341,.142,['536245','414F33','625A42'][(i+q+j)%3],10)
            # A short peg line, slack between a shed and boundary.
            if (j+side)%2==0:
                h=2.129+.125*sin(j);a=xx-4.884;f=y0-1.847*side
                C(a,f,1.212,.038,2.41,WOOD,1)
                L((a,f,2.297),(xx-2.123,f,h),.018,'674331',1)
                L((xx-2.123,f,h),(xc-1.688,f,2.34),.018,'674331',1)
                for n in range(3):
                    B(xx-3.973+n*1.322,f,h-.384+(.085 if n!=1 else .0),1.04,.047,.829,['A89875','7B8072','8C826D'][(j+n)%3],10,zrot(.059*sin(j*2.92+n)))

            B(xc,y0,2.62,3.943,4.662,.233,'433B35',9,xrot(-.128*side))
            B(xc,y0+2.19*side,1.097,1.729,.069,2.18,'4A4238',1)
    return s.freeze(),np.asarray(raw,dtype='f4').reshape(-1,10)
def fixed(s):
    for group,rows in zip(s.parts,make()[0]):group.extend(rows)
def mesh():return make()[1]
def billboards(t):
    q=[]
    for i in range(8):
        u=(i/8.+t*.47)%1
        q.append((X-.683+.046*sin(u*4.+t*.4),Y+.801,1.56+.256*u,.035+.078*u,.917,.84,.735,.146*(1.-u),1.))
    return np.asarray(q,'f4')
def path15():
    from visits import walk
    return [('Minsk | pavement / visitor +1.65m',walk(X-7.6,396.71,.0,(X-.61,Y,3.21))),
            ('threshold | approach / +1.65m',walk(X+1.0,404.52,.14,(X+.12,Y,2.79))),
            ('stoop | numbers & aperture',walk(X+1.17,410.14,.16,(X+.81,Y,2.11))),
            ('through the bay | lived-in desk',walk(X-1.39,411.91,.13,(X-1.37,Y+.74,1.69))),
            ('workroom | desk to sash',walk(X-2.4,Y+2.91,.59,(X-1.23,Y+.41,1.5))),
            ('hall | from step into kitchen stair',walk(X+2.24,Y-1.86,.159,(X+2.42,Y+4.21,1.723)))]
if __name__=='__main__':print([len(a) for a in make()[0]])
