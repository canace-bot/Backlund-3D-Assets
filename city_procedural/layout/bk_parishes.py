"""Connected parish families: from terraced landmark gates into modest rows and common services."""
from city import *
from linen import bale
IRON='313331';SLATE='404247';DUST='806E55';GRASS='425137';STONE='8E8170'
def transition(s,near,hearth):
    for orig,new in zip(ORIGINAL,H):
        style=tissue(orig)
        if style=='unaltered':continue
        x,y,w,h,z,sg,f,r,seed,d=new
        front=y-sg*h*.5;back=y+sg*h*.5
        curb=orig[1]-sg*orig[3]*.5
        gap=abs(front-curb)
        ranch=style=='garden';rent=style=='rental'
        rng=random.Random(seed)
        pad=.43 if rent else z-f*4.15 if ranch else .0
        housecol=rng.choice(['AF997C','A89582','B09E89','9A9085']) if ranch else rng.choice(['87634B','815B48','957862','766054']) if rent else rng.choice(['774538','6C4537','683F35'])
        s.box((x,y,(z+pad)*.5),(w,h,z-pad),housecol,(21 if ranch or rent else 22)+f*.01)
        if rent or ranch:
            # Private levels rise from a single uninterrupted street datum.
            s.box((x,y,pad*.5),(w+.083,h+.16,pad),STONE,0)
            edge=front-sg*gap*.5
            s.box((x,edge,.086),(w,gap,.172),'505638' if ranch else '5E573D',10)
            foot=1.32 if rent else 2.03
            n=max(2,round((pad-.165)/.174))
            step_d=.29 if rent else .369
            for j in range(n):
                top=.172+(pad-.172)*(j+1)/n
                near.box((x,front-sg*step_d*(n-j-.5),top*.5),(foot+.33,step_d+.007,top),'877966',0)
            length=max(.18,gap-step_d*n)
            s.box((x,curb+sg*length*.5,.105),(foot+.1,length,.201),'8D8170',0)
            for sign in [-1,1]:
                pos_x=x+sign*(.245*w+foot*.29)
                length=w*.5-foot*.66
                s.box((pos_x,curb+sg*.171,.301),(length,.287,.604),'806951',8)
                near.box((pos_x,curb+sg*.171,.633),(length+.07,.385,.108),'A79376',0)
                near.box((pos_x,curb+sg*.171,1.247),(length,.05,.061),IRON,6)
                for loc in np.arange(-.48*length,.5*length,.277):
                    near.box((pos_x+loc,curb+sg*.171,.983),(.026,.031,.693),IRON,6)
                near.box((x+sign*(foot*.71),curb+sg*.171,.779),(.341,.361,1.562),'716354',8)
                if ranch:
                    # Two-storey cream houses, clipped topiary and deep gate recesses.
                    tr=1.43 if gap>4.1 else .911
                    sx=x+sign*w*.365;sy=curb+sg*gap*.43
                    s.box((sx,sy,tr*.753),(.126,.116,1.51*tr),'574439',1)
                    s.sphere((sx,sy,tr*1.94),(.851*tr,.758*tr,1.271*tr),'485735',10,low=True)
                    s.box((x+sign*w*.474,front,z*.5),(.413,.45,z),'9F8B76',3)
                    s.box((x+sign*w*.303,front-sg*.634,pad+1.68),(w*.194,1.263,3.315),'A2907D',21.01)
                elif seed%3:
                    near.box((pos_x,edge,.271),(length*.741,.762,.361),'5E4937',1)
                    for q in [-1,0,1]:near.sphere((pos_x+q*.43,edge,.581),(.435,.346,.506),'51583B',10,low=True)
            # Secondary utility enclosure for coal, not a matching public facade.
            if gap>4. and seed%4==0:
                sy=y+sg*(.5*h-1.449)
                s.box((x-w*.34,sy,z+.63),(1.13,1.08,1.26),'695341',8)
        else:
            # Rear workshops and gallery rails recur in a patchwork rather than one isolated diorama.
            for level in (1,2):
                near.box((x,front-sg*.481,3.006*level),(w*.766,.965,.198),'4F4035',1)
                near.box((x,front-sg*.916,3.006*level+.922),(w*.766,.071,.073),IRON,6)
                for xx in np.arange(-w*.36,w*.36,.762):
                    near.box((x+xx,front-sg*.915,3.006*level+.481),(.037,.042,.96),IRON,6)
            if seed%3==1:
                s.box((x,front-sg*.738,2.79),(w*.68,1.615,.141),'5F4844',10,xrot(.165*sg))
            near.cyl((x+w*.376,front-sg*.225,z*.5),.092,z,'4A433C',6)
        # Two sorts of roof: ridge and mansard porch terraces.
        peak=min(3.8,.24*h+.14)
        for j in [-1,1]:
            s.box((x,y+j*h*.239,z+.5*peak),(w+.17,math.hypot(.5*h,peak)+.266,.215),SLATE,9,xrot(-j*atan2(peak,.5*h)))
        s.box((x,y,z+.255),(w+.045,h,.513),'5B5754',0)
        for sign in [-1,1]:
            # Fill the end gables with actual inset attic brick shelves.
            for j in range(3):
                s.box((x+sign*(w*.5-.13),y,z+peak*(.118+.27*j)),(.247,h*(.804-.266*j),peak*.269),housecol,8)
        n=2 if ranch else 1
        for i in range(n):
            xx=x+(-1 if i==0 else 1)*w*.381
            s.box((xx,y,z+.5*peak+.483),(1.03,.96,peak+1.36),'6D5140',8)
            near.box((xx,y,z+peak+1.174),(1.153,1.096,.233),STONE,3)
            if seed%5==0:hearth.append((xx,y,z+peak+1.311,.287))
        near.box((x,front-sg*.153,pad+1.194),(1.57,.305,2.37),'383F35',1)
        near.box((x,front-sg*.153,pad+2.462),(1.869,.517,.212),STONE,0)
        near.box((x,front-sg*.313,pad+1.84),(.953,.047,.404),'795C3E',4 if seed%3 else 12)
    # Realm edges: gutters and drain grates continuously connect house gates to curb level.
    for x,y,xx,yy,d in W:
        if not(-980.<x<945. and -323.<y<720.):continue
        if d=='port' and y< -269.:continue
        last=(x+xx)*.5
        for pos in (y,yy):
            near.box((last,pos,.137),(xx-x,.064,.054),'453F39',13)
        for p in (x+2.,xx-2.):
            near.box((p,y+.242,.14),(.651,.294,.033),'35373A',6)
            for v in range(6):
                near.box((p-.25+v*.1,y+.242,.156),(.03,.287,.014),'786954',2)
def fixed(s):
    for a,b in zip(s.parts,corner()[0]):a.extend(b)
    # The same double-red selvedge leaves the washhouse, crosses the quay and reaches the servants' bell.
    c=(-362.206,339.664,.098)
    s.box((c[0],c[1],.388),(.869,.611,.579),'72523B',33)
    for h in (.138,.636):s.box((c[0],c[1],h),(.914,.664,.079),'68432C',33)
    bale(s,(c[0],c[1],.681),1.005,.024)
    bale(s,(c[0],c[1],.957),.876,-.067)
    # A little bit of the same hem shows under the pot near the salon window.
    h=1.445+.857
    s.box((-413.62,345.70,h),(.521,.815,.011),'B0A18B',31)
    for u in (-.211,-.194):s.box((-413.62+u,345.70,h+.007),(.008,.815,.004),'784537',31)
    # A cinder surface between working doors belongs to the civil street, not a theatrical vacuum.
    s.box((-194.,441.6,.036),(77.5,9.4,.073),'675747',19)
    for x in (-230.456,-157.456):
        for y in (414.,423.,454.,465.):
            s.box((x,y,.524),(.191,8.971,1.048),'795543',8)
            s.box((x,y,1.089),(.277,9.033,.126),'9C846D',3)
            for k in (-1.,1.):s.sphere((x+k*.716,y+.341,.638),(.696,.817,.746),'455138',10,low=True)
    # Street trees: never in the carriage lane, circling the public cathedral square and the clerks' street.
    for i,(x,y) in enumerate([(-704.,402.),(-620.,421.),(-587.,414.),(-538.,448.),(-507.,444.),(-481.,449.),(-317.,402.),(-275.,402.),(-251.,399.),(-226.,404.),(-176.,404.),(-128.,399.),(-97.,399.)]):
        s.cyl((x,y,1.805),.141,3.61,'493D36',1)
        for k in range(5):
            a=k*2.14+i;pos=[x+1.08*cos(a),y+1.17*sin(a),3.143+k*.427]
            s.line((x,y,1.9+.277*k),pos,.074,'423C35',1)
            s.sphere(pos,(1.045,1.013,1.31),'47533E' if k%2 else '424A35',10,low=True)
@lru_cache(1)
def corner():
    # Local economy on the seam: the fuel merchant's weigh scoop and sacks meet the garden district.
    import bk_fx as craft
    m=craft.Mesh();s=Shapes();oak='654A32';br='846548';coal='23232A';stitch='AA9471'
    def b(x,y,z,w,d,h,c,k=33,R=None):s.box((x,y,z),(w,d,h),c,k,R)
    def l(a,y,r,c=IRON,k=6):s.line(a,y,r,c,k)
    def man(x,y,a,kind,coat,prop,n):
        craft.performer(s,m,0.,[x,y,a,0.,.99 if n==3 else .947,kind,coat,'272728','A77E65','785449',prop,n*1.84,n,True],0.)
    b(123.91,398.47,1.69,9.601,.206,3.119,'383F38',1)
    b(119.112,402.48,1.69,.205,8.116,3.121,'383F38',1)
    for x,y,a in [(120.654,398.324,0.),(126.447,398.324,0.),(119.024,400.231,-pi*.5),(119.024,404.092,-pi*.5)]:
        R=zrot(a)
        def f(u,v,z,w,d,h,c,k=1):s.box(V([x,y,z])+R@V([u,v,0.]),(w,d,h),c,k,R)
        f(.0,.0,1.819,2.53,.192,1.892,'373E36')
        f(.0,-.121,1.989,2.371,.081,1.613,'785B3F',4)
        f(.0,-.161,1.64,2.371,.023,.918,'6B5943',12)
        for j in range(5):f(-1.172+j*.586,-.198,1.981,.068,.096,1.655,'2F3630')
        for j in range(3):f(.0,-.219,1.184+j*.824,2.481,.119,.071,'3F4438')
        f(.0,-.186,1.092,2.76,.382,.127,'614B36')
        f(.0,-.066,2.997,2.877,.466,.217,'544936')
    b(123.64,398.236,1.529,1.406,.134,2.727,'25332E',1)
    b(123.64,398.137,2.2,1.15,.079,.927,'634B32',12)
    for j in (-1,0,1):b(123.64+j*.49,398.071,2.2,.052,.067,.926,'383F38',1)
    for j in (-1,0,1):b(123.64,398.073,2.2+.394*j,1.103,.047,.044,'383F38',1)
    s.sphere((124.116,398.089,1.281),.055,'A38244',2)
    b(123.64,398.003,.236,1.497,.481,.197,'867A6B',0)
    # Creased tarpaulin on individual pulley stays, dark selvage and tied corner.
    for i in range(23):
        x=119.289+i*.407
        b(x,397.541,3.369,.413,2.163,.068,'766551' if i%3 else '45473D',31,xrot(.301))
        b(x,396.548,2.98,.41,.079,.20+.012*sin(i*2.181),'675341' if i%3 else '45473D',31)
    for x in [119.191,123.833,128.34]:
        l((x,398.324,2.51),(x,396.557,3.047),.033)
        l((x,398.391,3.812),(x,396.557,3.047),.028)
    s.cyl((119.156,398.367,1.632),.136,3.03,'384037',6)
    l((119.32,398.46,3.717),(117.571,398.48,3.717),.046)
    l((117.573,398.48,3.717),(117.573,398.48,3.408),.032)
    s.cyl((117.572,398.48,3.14),.19,.512,'EAC07C',5)
    for z in (2.878,3.397):s.cyl((117.572,398.48,z),.24,.083,'413C35',6)
    # A parked, balanced two-wheel barrow, not one of the public coach fleet.
    x=121.454;y=397.453
    for j in (-1,1):
        py=y+j*.493
        s.loop((x,py,.592),.427,.032,IRON,6,xrot(pi*.5),24)
        s.loop((x,py,.592),.392,.026,'634731',33,xrot(pi*.5),24)
        s.cyl((x,py,.592),.082,.212,br,2,xrot(pi*.5))
        for a in np.arange(7)*pi/7:
            u=cos(a)*.385;v=sin(a)*.385
            l((x-u,py,.592-v),(x+u,py,.592+v),.017,oak,33)
        l((x-.791,y+.287*j,.654),(x+1.83,y+.329*j,1.011),.037,oak,33)
        l((x+.936,y+.296*j,.769),(x+.936,y+.326*j,.146),.036)
        for k in range(3):b(x,y+j*.389,.771+.101*k,1.89,.053,.086,oak)
    b(x,y,.679,1.939,.831,.101,'5E422E')
    rng=random.Random(174)
    for i in range(52):
        px=rng.uniform(-.837,.793);py=rng.uniform(-.297,.313)
        zz=1.08+.111*max(0.,1.-abs(px))-.181*abs(py)+.03*sin(i*11.239)
        q=rng.uniform(.094,.164)
        s.sphere((x+px,y+py,zz),(q,q*.756,q*.714),rng.choice(['2C2B29','2A2A2A','27282A','383838']),8,zrot(i*3.71),True)
    for j in range(5):
        u=125.3+j*.529;v=397.894+.041*sin(j*2.1)
        s.sphere((u,v,.593),(.246,.257,.471),'846C47',31,low=True)
        s.cyl((u,v,1.011),.101,.106,'987A56',31)
        s.loop((u,v,1.045),.103,.013,'604024',33,n=12)
    man(119.885,397.417,.142,'porter','524735','sack',1)
    man(124.304,396.981,2.836,'clerk','404645','satchel',3)
    man(128.746,397.346,2.715,'cape','514242','basket',5)
    man(95.824,396.973,.333,'clerk','39403B','umbrella',7)
    man(96.812,397.135,3.331,'porter','5E4D3A','sack',9)
    return s.freeze(),m.packed()
def mesh():return corner()[1]

