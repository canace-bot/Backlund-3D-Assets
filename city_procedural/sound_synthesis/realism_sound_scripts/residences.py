from steam import *
def creak(b,a,d,p,q,h,g,arc=1.):
    # low-speed stick-slip, competing body modes
    t=ts(d);u=t/d
    hz0=h*(1+.19*np.sin(3.8*u+.23)*arc+.021*drift(b.r,t,13)+.01*drift(b.r,t,55))
    ph=phase(hz0)
    z=.49*np.sin(ph)+.38*np.sin(2.03*ph)+.11*np.sin(3*ph)+.28*noise(b.r,t,h,h*3.89)+.12*noise(b.r,t,710,1720)
    pulse=np.clip(.47+.45*drift(b.r,t,31)+.22*np.sin(phase(19+6*drift(b.r,t,4))),.017,1.18)
    b.add(a,z*pulse*taper(t,min(.066,.23*d),.29*d),g,p+(q-p)*u)
def sole(b,a,p,g,material='stone',label=None):
    h=b.u(88,123);dt=b.u(.062,.113)
    b.hit(a,h,g,p,b.u(.042,.074),material,label)
    b.hit(a+dt,1.76*h,g*.51,p,.049,material)
    b.rub(a+dt*.51,b.u(.106,.225),.179*g,p,265,2410,168,.01)
    if material=='wood':b.hit(a+.021,h*.817,g*.63,p,.13)
def paper(b,a,d,g,p,q,label=None):
    b.rub(a,d,.47*g,p,460,1870,150,.012,q,label)
    b.rub(a+.018,d*.86,.39*g,p,1790,8310,119,.007,q)
    for j in range(14):
        dt=b.u(.037,d*.893);dur=b.u(.011,.074);t=ts(dur)
        y=.58*noise(b.r,t,980,4600)+.43*noise(b.r,t,5010,9150)
        b.add(a+dt,y*taper(t,.003,dur*.69),g*b.u(.14,1.17),p+(q-p)*dt/d)
def fire(b,a,d,p,q,g):
    b.cloud(a,d,95,362,g*.393,p,q,.37,.43,[0,.37,.24,.86,.54,.49,.73,.96,.95,.44],.21,.14)
    for j in range(round(11*d)):
        tt=b.u(0,d);dur=b.u(.015,.069);t=ts(dur)
        intensity=b.u(.14,1.)**2
        z=noise(b.r,t,b.u(90,630),b.u(1903,6704))+.4*osc(t,b.u(340,910))
        pan=p+(q-p)*tt/d+b.u(-.03,.03)
        b.add(a+tt,z*taper(t,.0004,.77*dur)*np.exp(-t/(dur*.36)),g*intensity*1.87,pan)
        if intensity>.71:b.hit(a+tt+.007,b.u(112,273),g*.96,pan,.026,'wood')
def latch(b,a,p,g,label):
    b.hit(a,385,g*.56,p,.08,'steel',label)
    b.rub(a+.021,.143,g*.21,p,830,5590,104,.004)
    b.hit(a+.095,111,g,p,.094)
    b.hit(a+.102,780,g*.52,p,.059,'steel')
    b.hit(a+.134,302,g*.62,p,.066,'steel')
def estates():
    b=Clip('04a-gate-and-fire',0,37.99,45.24,'hall')
    b.cloud(37.96,3.56,151,680,.008,.44,.26,.21,.51)
    for i in range(24): drop(b,b.u(38.05,41.21),b.u(-.76,.61),b.u(.003,.021),b.u(819,2813))
    fire(b,41.18,3.76,.018,.781,.041)
    b.save()
    b=Clip('04b-thresholds-and-brush',1,38.,45.19,tail=2.)
    creak(b,39.31,.87,.64,.81,147,.041)
    b.hit(39.48,276,.037,.65,.24,'steel','waiting carriage')
    for i in range(3):sole(b,39.72+.469*i,.16-i*.053,.046+i*.006)
    for i in range(3):
        b.rub(41.373+.523*i,.371,.014-i*.002,-.097+i*.07,92,790,202,.023,.07,'compressed runner pile')
        b.hit(41.426+.523*i,91,.041-i*.005,.07,.062,'wood')
    for t,d,p in [(41.889,.38,-.7),(42.717,.21,-.61),(43.12,.407,-.49),(43.98,.32,-.33)]:
        b.rub(t,d,.011,p,560,2630,326,.004,p-.18,'bristle over primed linen')
        b.rub(t,d*.97,.005,p,2134,5710,85,.004)
    b.hit(44.47,916,.031,-.17,.143,'cup','brush against jar')
    b.save([('street',[40.92,.9,41.23,.0]),('hall',[41.,0.,41.26,1.])])
    b=Clip('04c-trades-and-stairs',1,44.96,49.18,tail=2.)
    b.rub(45.21,.33,.012,-.38,350,1759,146,.019)
    b.hit(A['tradebell']-.132,263,.053,-.161,.065,'wood','bell pull cord')
    for dt,g,h in [(0,.059,982),(.088,.019,1004),(.283,.035,982),(.441,.011,1004)]:
        t=ts(1.59)
        z=modes(t,h,[1,1.0078,1.595,2.123,2.974,4.138],[1,.54,.46,.77,.35,.21],[.42,.391,.164,.232,.17,.13])
        z+=.49*modes(t,693,[1,1.237,2.081,4.017],[1,.53,.89,.33],[.157,.223,.215,.113])
        b.add(A['tradebell']+dt,z*taper(t,.001,.101),g*.61,-.202-dt*.21,'servants bell' if not dt else None)
    for i,dt in enumerate([-.609,-.269,0,.346,.681,.992,1.319,1.673]):
        sole(b,A['wood']+dt,-.13+.037*i,.073 if i<6 else .051,'stone' if dt<0 else 'wood','first timber step' if not dt else None)
    creak(b,47.54,.36,-.13,.09,147,.051)
    b.save([('kitchen',[46.78,.97,47.42,.33]),('study',[46.94,.0,47.39,.81])])
    b=Clip('04d-one-table',1,48.91,53.21,'hall')
    b.rub(49.08,.59,.014,.27,201,1906,59,.008,-.36,'linen')
    b.hit(49.672,1165,.037,-.32,.117,'cup','porcelain')
    b.hit(49.736,1278,.017,-.28,.166,'cup')
    b.rub(50.37,.415,.016,.27,233,740,124,.009,-.17,'cover travels')
    for a,h,p,g in [(50.72,316,.21,.051),(50.781,1280,.18,.029),(51.034,316,-.18,.037),(51.412,1165,-.21,.036),(51.474,1293,-.19,.023),(52.259,2117,-.12,.017),(52.321,2117,-.17,.011)]:
        b.hit(a,h,g,p,.466 if h==316 else .151,'cup' if h>340 else 'thin','same cover across cut' if h==316 else None)
        if h==316:b.hit(a+.015,h*.51,g*.83,p,.13,'steel')
    b.rub(52.461,.394,.014,.41,320,1320,168,.008,-.15)
    b.save()
    b=Clip('05a-nave',1,53.,60.27,'nave')
    for i in range(6):sole(b,53.28+i*.641+b.u(-.021,.02),-.4+i*.101,.089-i*.011,'stone','distant nave steps' if not i else None)
    b.hit(56.38,181,.064,.54,.238,'wood')
    b.hit(56.446,537,.038,.54,.44,'steel','clasp inside arcade')
    b.rub(58.51,.893,.008,.01,290,1730,57,.017,-.36)
    # The lens passes the rose window from outside; stone occlusion strips attack.
    b.audio=filt(b.audio,133,1090,3)*.721
    b.save()
    b=Clip('05b-flying-buttress',0,52.94,61.38,'air')
    b.cloud(52.928,8.414,64,291,.014,-.26,.54,.41,.743,[0,.38,.33,.83,.63,1.,.88,.62],.13,.43)
    b.cloud(54.93,4.62,473,1475,.0044,.21,-.39,.83,.974,grain=.176,spread=.59)
    b.save()
def lodgings():
    b=Clip('06a-street-through-glass',0,60.85,84.52,'yard')
    c=[0,.83,.128,.91,.143,.46,.233,.23,.308,.12,.389,.26,.476,.41,.511,.18,.722,.33,.778,.89,.923,.67,1,.71]
    for a,d,p,q,g,low,hi in [(60.96,7.4,.77,-.57,.017,94,360),(67.71,8.24,-.62,.43,.016,82,406),(74.81,9.61,-.71,.35,.018,129,525)]:
        points=np.linspace(a,a+d,24)
        env=np.interp((points-60.95)/23.5,c[::2],c[1::2])
        b.cloud(a,d,low,hi,g,p,q,.59,.87,np.column_stack(((points-a)/d,env)).flatten().tolist(),.27,.29)
    for a,d,start,g in [(62.03,2.8,-.67,.037),(69.02,3.53,.72,.019),(76.68,4.62,-.68,.035)]:
        for i in range(int(d/.291)):
            p=start*(1-2*.291*i/d)
            b.hit(a+i*.291,93,g,p,.053,'stone')
            b.hit(a+i*.291+.071,141,g*.69,p,.057,'wood')
        b.cloud(a,d,71,273,g*.37,start,-start,.39,.6)
    for a,p,k in [(61.04,.41,.4),(61.55,.17,1.),(62.25,.34,.53),(62.43,.32,.45),(63.01,.22,.57),(63.88,.21,.41),(72.36,-.58,.29),(76.74,-.34,.43),(78.62,-.57,.75),(79.14,.1,.81),(79.81,.33,.33),(81.35,.31,.36),(82.31,.52,.6)]:
        t0=a if a!=61.55 else A['eaves']
        drop(b,t0,p,k*.086,b.u(538,1420))
        for j in range(4):drop(b,t0+b.u(.021,.13),p+b.u(-.14,.15),k*.023,b.u(1217,2956))
    b.save()
    b=Clip('06b-Minsk',1,61.36,69.96,'study')
    latch(b,62.73,.33,.044,'wrought iron')
    for i in range(6):sole(b,A['stair']+i*.368+b.u(-.015,.018),.134-.041*i,.047-.002*i,'wood','Minsk stair' if not i else None)
    creak(b,64.927,.54,.28,-.05,126,.046)
    for j in range(5):b.rub(64.241+.37*j,.286,.010,.128-.041*j,125,657,162,.016)
    b.rub(66.814,.42,.015,.37,250,1521,254,.007,.21,'napkin')
    b.hit(A['tea'],1131,.041,-.32,.19,'cup','breakfast')
    b.hit(A['tea']+.037,1397,.031,-.27,.193,'cup')
    b.hit(A['tea']+.063,216,.067,-.31,.088)
    b.rub(A['tea']+.11,.29,.012,-.33,740,2730,130,.006)
    b.hit(68.72,1831,.013,.09,.121,'thin')
    b.save()
    b=Clip('06c-shared-door',1,69.98,72.56,'narrow')
    latch(b,A['latch'],-.31,.11,'shared landing thumb-latch')
    open0=A['latch']+.163;d=A['open']-open0
    creak(b,open0,d,.39,.67,211,.051)
    b.rub(open0,d,.017,.12,170,790,62,.014,.63,'wood over threshold')
    b.hit(A['open'],113,.075,.65,.116,'wood','stopped leaf')
    b.hit(A['open']+.028,578,.027,.66,.061,'steel')
    sole(b,71.83,.01,.059,'wood')
    b.save()
    b=Clip('06d-cast-iron-and-paper',1,72.07,79.1,'narrow')
    fire(b,A['stove'],3.615,-.342,.266,.024)
    # Iron range in a short, tile-lined room. Hinged access to the adjoining desk,
    # with a J-cut of paper at 75.90 before its first visible frame at 76.25.
    b.cloud(73.19,3.097,151,319,.011,-.084,.19,.57,.32,grain=.141,spread=.21)
    b.hit(A['stove'],275,.073,-.47,.108,'steel','cast iron stove')
    b.hit(A['stove']+.133,162,.042,-.53,.086,'steel')
    creak(b,74.25,.7,-.37,-.46,123,.051)
    paper(b,75.22,.295,.009,.26,.21)
    paper(b,A['papers'],.723,.041,.19,-.184,'paper edge')
    paper(b,76.87,.327,.027,-.184,-.26)
    b.hit(77.47,385,.03,-.21,.066,'wood','pencil touches desk')
    b.rub(77.51,.267,.008,-.24,719,4767,107,.007,-.123)
    paper(b,78.25,.491,.017,-.21,-.096)
    b.save()
    b=Clip('06e-unmarked',1,79.48,84.05,'street')
    for i in range(5):sole(b,79.71+.564*i,-.27+i*.07,.071)
    latch(b,A['lock'],.23,.114,'bolt')
    b.hit(A['lock']+.153,129,.132,.18,.104,'wood')
    b.save()
def brick():
    b=Clip('07a-brick-and-water',0,83.73,99.54,'yard')
    for a,d,p,q,g in [(83.88,4.2,-.5,.33,.017),(88.31,4.15,.52,-.34,.013),(92.03,4.9,-.31,.51,.009),(95.1,4.51,-.52,.45,.017)]:
        b.cloud(a,d,125,512,g,p,q,.39,.74,grain=.36)
        for j in range(round(5*d)):
            v=b.u(0,1);x0=p+(q-p)*v
            drop(b,a+v*d,x0,b.u(.003,.024),b.u(610,1851))
    b.save()
    b=Clip('07b-borrowed-daylight',1,84.01,99.03,'yard')
    for i in range(10):
        a=A['puddle']+(i-5)*.481+b.u(-.027,.024)*(i!=5);p=-.61+.119*i
        sole(b,a,p,.082 if i==5 else .059)
        if i in [4,5,6]:
            g=[.036,.113,.044][i-4]
            ripple(b,a-.013,.413,g,p,p+.23)
            b.rub(a,.21,.27*g,p,370,6724,256,.006,label='puddle' if i==5 else None)
    b.hit(89.57,113,.068,.38,.103)
    for k in range(5):sole(b,89.136+k*.411,.24-.075*k,.048 if k<3 else .036)
    b.rub(89.74,.553,.009,.33,106,482,164,.015,.62,'barrow at passage mouth')
    creak(b,90.21,.61,.37,.41,136,.064)
    b.rub(91.47,.581,.018,-.42,260,1730,159,.009,.15)
    for j in range(9):
        a=A['wash']+.332*j+b.u(-.013,.015)*(j!=0)
        d=b.u(.23,.302);g=.031 if j%2==0 else .021
        p=-.29 if not j%2 else -.11
        b.rub(a,d,.63*g,p,257,809,57,.009,-.4-p,'washboard' if not j else None)
        b.rub(a,d,.39*g,p,800,3330,92,.007,-.4-p)
        for i in range(8):b.hit(a+d*(i/8)**.82,b.u(171,223),g*.21,p,.018)
        ripple(b,a,.38,g*.83,p,p-.29)
        if j%2==0:drop(b,a+.218,p-.15,g*1.32,b.u(278,511))
    b.hit(95.79,171,.092,.41,.092,'wood')
    creak(b,A['laundry'],.411,-.36,-.21,251,.089)
    b.rub(A['laundry']-.143,.736,.019,-.43,351,1880,125,.009,.19,'linen pulled tight')
    for a,p in [(97.23,-.32),(97.55,-.23),(98.1,.26)]:
        b.hit(a,537,.053,p,.046,'wood')
        drop(b,a+.114,p,.042,1470)
    b.save([('yard',[88.82,1.,89.23,.31,90.62,.41,91.21,1.05]),('under',[88.71,0.,89.52,.88,90.22,.78,91.53,0.])])
if __name__=='__main__':
    estates();lodgings();brick()
