from luft import *
from rain import drop

def boot(B,a,p,g):
    f=U(83,137)
    strike(B,a,.27,p,g,f,(1,1.89,2.37,4.4),.041,.42,171,1100)
    grate(B,a-.015,.119,p,g*.44,411,3200,95,.009)
    strike(B,a+U(.054,.093),.22,p,g*.68,f*1.23,(1,2.3,5.1),.036,.66,190,1800)
    wash(B,a+.012,.19,p,p,1120,5910,g*.119,.34,24)
    for j in range(5):
        drop(B,a+U(.024,.13),p,g*U(.05,.19),U(451,1401))
def hoof(B,a,p,g,v):
    # Cradle and rim: two short resonances of iron-shod hardwood over wet sets.
    base=U(299,384)*v
    strike(B,a,.156,p,g,base,(1,1.62,1.89,3.56,5.44),.032,.45,531,4400,.12)
    strike(B,a+.006,.222,p,g*.58,112*v,(1,1.56,2.31,4.41),.067,.21,194,1310)
    strike(B,a+U(.013,.019),.14,p,g*.62,base*1.52,(1,1.71,3.15),.027,.38,1010,5500)
    grate(B,a+.003,.079,p,g*.18,744,4910,132,.006)
def splash(B,a,p,g):
    wash(B,a-.04,.54,p,p*.61,128,2020,g*.84,.18,19)
    wash(B,a,.445,p,p*.48,1200,6800,g*.68,.16,13)
    grate(B,a,.38,p,g*.71,672,7700,133,.009)
    for _ in range(65):
        drop(B,a+U(0,.40)**1.31,np.clip(p+U(-.36,.36),-.93,.93),g*U(.16,.8),U(408,1987))
def cart(B,a,d,v,p,q,fast=False):
    t=T(d);k=t/d
    mv=s(k,.17,.78)
    e=ease(t,.21,.43)*v
    if not fast:e*=.24+.76*np.exp(-((k-.58)/.23)**2)
    panning=p+(q-p)*mv
    put(B,a,e*noise(len(t),54,326)*(.68+.22*sine(t*2*pi*(2.78 if fast else 1.26))+.19*drift(t,31)),.028,panning)
    put(B,a,e*noise(len(t),441,2130)*(.63+.21*drift(t,17.8)),.011,panning)
    for i in range(round(d*(27 if fast else 18))):
        off=U(.05,d-.06);n=round(off*SR)
        strike(B,a+off,.15,panning[n],e[n]*U(.008,.036),U(105,224),(1,1.83,3.25,4.31),.031,.58,510,2850)
    # Leather and axle squeak.
    for off in np.arange(.19,d-.3,(.78 if fast else 1.24)):
        z=T(U(.16,.33));n=round(off*SR)
        ph=phase(z,U(471,676)*(1+.054*sine(z*14)+.006*drift(z,31)))
        put(B,a+off,(sine(ph)+.39*sine(ph*1.89)+.12*sine(ph*3.05))*ease(z,.07,.13),e[n]*.0068,panning[n])
    if fast:return
    for off in np.arange(0.,d-.21,.345):
        for off2,amp in [(0,1),(.047,.65)]:
            n=round((off+off2)*SR)
            hoof(B,a+off+off2+U(-.009,.009),panning[n],e[n]*.094*amp,U(.89,1.11))
def paving(B):
    cart(B,31.35,4.31,.73,.08,.92)
    cart(B,35.71,3.72,.57,-.18,-.82)
    cart(B,37.54,3.31,.49,.15,.81)
    splash(B,33.7221,.73,.024)
    splash(B,36.91,-.71,.017)
    for a,p,n,g in [(32.29,.77,4,.045),(35.82,-.51,4,.052),(38.01,.62,3,.048),(40.61,-.46,3,.047),(51.22,-.29,4,.037),(54.14,.42,4,.041),(59.68,-.29,5,.076),(64.17,-.74,5,.068),(65.1,.74,8,.055),(66.79,-.52,5,.084),(69.22,.66,4,.042),(87.91,-.56,6,.049),(104.78,.81,4,.04),(109.13,-.46,4,.052)]:
        for i in range(n):
            boot(B,a+i*.547+U(-.021,.021),p+(-1)**i*.072,g*U(.83,1.1)*(.48+.52*np.sin(pi*(i+.5)/n)))
    cart(B,64.06,4.55,.31,-.1,-.73)
    cart(B,115.88,2.89,.55,-.51,-.88)
    cart(B,117.72,9.56,.74,.12,.36,True)
    # Canter at animation offsets 0, .125 (coincident pair), .25, suspension.
    for i in range(18):
        for step,w,v in [(0,1,.87),(.125,.64,1.17),(.128,.59,1.11),(.25,1.,1.02)]:
            a=118.+i*.5+step
            p=float(env(np.array([a]),118,-.14,120.8,-.32,122.75,-.52,123.4,-.49,126,-.21)[0])
            loud=float(env(np.array([a]),118,.47,118.7,.64,120,.84,122.8,1,123.7,.83,125.5,.59,126.58,.05)[0])
            hoof(B,a,p,loud*.118*w*U(.84,1.08),v)
        if i%2==1:
            a=118.+i*.5+.276
            strike(B,a,.446,.4,.019,1306,(1,1.241,1.631,2.59),.097,.43,2135,5291)
    for a,p,v in [(118.37,.21,.016),(120.62,.36,.024),(122.21,-.45,.021),(124.65,-.6,.021),(125.88,-.75,.014)]:splash(B,a,p,v)
    # Snorting horse, the brief loose-jowl bursts over a jet of breath. Harness rings call across the street.
    for a,p,d,g in [(32.7927,.39,.52,.018),(119.59,.27,.67,.027),(124.05,-.19,.53,.022)]:
        t=T(d);u=t/d
        air=noise(len(t),157,1150)+.41*noise(len(t),1108,4820)
        loose=phase(t,31-16*u+1.7*drift(t,27))
        pulse=(.5+.5*sine(loose))**1.55
        put(B,a,ease(t,.061,.29)*(air*(.26+1.26*pulse)+.46*sine(5*loose)+.24*sine(7*loose)),g,p)
        for j in range(5):
            strike(B,a+U(.15,.6),.45,p,.014,U(1430,2110),(1,1.41,2.71,4.43),.124,.34,2270,7100)
    wash(B,126.05,1.36,-.06,-.76,64,460,.019,.18)
    return space(B,1.13,.33,3148,.017,[(.036,.63),(.063,.41),(.108,.22)])
def valve(B,a,p,v):
    # Nickel valve chirps, opening transient, vapor decay and two condensation ticks.
    strike(B,a-.19,.31,p,.056*v,549,(1,2.87,4.44,7.01),.087,.5,870,5900)
    t=T(.43)
    ph=phase(t,571*(1+.114*sine(t*11)+.012*drift(t,46)))
    put(B,a-.321,(sine(ph)+.5*sine(2*ph)+.21*sine(3.13*ph))*ease(t,.09,.08)*(.7+.26*drift(t,62)),.015*v,p)
    strike(B,a,.432,p,.111*v,172,(1,1.87,2.5,5.4),.076,.73,345,3110)
    for lo,hi,d,j in [(271,1890,1.15,.026),(2101,8140,.78,.018),(85,280,1.63,.021)]:
        wash(B,a-.023,d,p,p*.78,lo,hi,j*v,.11,18)
    for j in [.88,.97,1.15]:drop(B,a+j,p,.024*v,U(680,1340))
def works(B):
    # Pump at 71rpm, out-of-phase cylinder, irregular worn tooth.
    t=T(9.81);e=ease(t,.703,.46)*env(t,0,.38,1.125,.65,5.18625,1,6.75,.85,9.8,.34)
    p=.65-1.36*s(t,2.025,7.9875)
    ph=phase(t,42.75*(1+.013*sine(tau*t*1.18667)+.002*drift(t,5.33)))
    put(B,77.58375,e*(sine(ph)+.53*sine(ph*2)+.29*sine(ph*4)+.18*sine(ph*7))*(1+.21*sine(tau*1.18667*t)),.028,p*.29)
    put(B,77.58375,e*noise(len(t),77,550)*(.94+.19*drift(t,14)),.022,p)
    for i in range(12):
        a=77.73+i*.842625;n=round((a-77.58375)*SR)
        v=e[n];m=p[n]
        for r,bal in [(0,1),(.053,.49),(.393,.74),(.597,.29)]:
            strike(B,a+r,.48,m,.112*v*bal,101*U(.93,1.06),(1,1.54,2.1,4.01,8.7),.106,.52,211,2050,.041)
            strike(B,a+r+.017,.24,m,.051*v*bal,330*U(.92,1.1),(1,1.93,3.04,5.58),.067,.39,572,5100)
        wash(B,a+.011,.4,m,m,521,2721,.016*v,.21,8)
        grate(B,a+.276,.266,m,.02*v,424,3557,144,.004)
    valve(B,79.8225,.61,.64)
    valve(B,83.625,-.06,1.0)
    valve(B,85.7625,-.78,.52)
    # Loading bay: tensioned pulley trills, ringing hooks and cargo on damp timber.
    for a,v,p in [(105.19,.64,.39),(106.74,.93,.67),(109.27,.47,.41)]:
        t=T(1.47)
        ph=phase(t,313*(1+.08*sine(8.1*t)+.018*drift(t,28)))
        put(B,a,ease(t,.24,.47)*(sine(ph)+.43*sine(ph*1.95)+.26*sine(ph*4.08))*(.67+.32*sine(t*22)),.015*v,p)
        wash(B,a,1.66,p,p*.4,94,539,.021*v,.53)
        for m in range(15):
            d=m*.091+U(-.008,.008)
            strike(B,a+d,.17,p,U(.014,.047)*v,U(292,445),(1,1.71,3.01,5.31),.049,.39,583,4648)
        for k in range(6):
            strike(B,a+1.26+U(.01,.2),.71,p,U(.009,.025)*v,632*U(.71,1.48),(1,1.58,3.14,5.19),.184,.36,870,6300)
        strike(B,a+1.41,.89,p,.169*v,71,(1,1.67,2.41,4.37,9.61),.164,.61,97,1501)
        strike(B,a+1.48,.56,p,.090*v,146,(1,2.47,3.4,5.76),.098,.51,186,1700)
    return space(B,2.42,.38,3530,.021,[(.061,.43),(.156,.21)])
def flutter(B,a,d,p,q,g,birds=False):
    t=T(d)
    r=t/d
    f=U(4,6) if birds else U(2.5,7.5)
    flap=(.15+.85*(.5+.5*sine(tau*f*t+.31*drift(t,12)))**2)
    edge=flap**1.84
    x=noise(len(t),63,473)*flap+noise(len(t),627,3681)*edge*.51+.14*noise(len(t),2840,7100)*edge
    put(B,a,x*ease(t,d*.24,d*.36),g,p+(q-p)*s(r,.02,.96))
def raven(B,a,p,g,d):
    t=T(d); x=t/d
    gl=phase(t,env(x,0,363,.11,494,.34,476,.6,429,.75,410,1,342)*(1+.012*drift(t,39)+.021*drift(t,103)))
    grain=sine(phase(t,71+5*drift(t,21)))
    z=(sine(gl)+.68*sine(2*gl)+.31*sine(3*gl)+.23*sine(4*gl)+.08*sine(6*gl))*(.63+.36*grain)
    v=bp(z,435,3018)+noise(len(t),521,2910)*(.39+.18*grain)
    put(B,a,v*ease(t,.043,.104)*(.88+.14*drift(t,21)),g,p)
def omens(B):
    # Four valves along the broad road, irregular crosswind over each flame.
    for a,p in [(32.19,-.64),(33.98,.71),(36.79,-.85),(39.17,.81),(60.145,.58),(62.23,-.63),(89.315,.67)]:
        wash(B,a-.25,.77,p*.35,p,1012,6662,.007,.47,27)
        grate(B,a-.1,.48,p,.009,413,2770,46,.011)
    # In front of a shut door: keyhole tremor and latch without opening.
    for a,p,g in [(60.93,.35,.023),(61.11,.4,.016),(63.20,.07,.059),(63.27,.1,.033)]:
        strike(B,a,.39,p,g,506,(1,2.31,4.73,6.2),.086,.54,1003,6576)
        strike(B,a+.033,.48,p,g*.98,128,(1,1.63,3.1,4.11),.105,.4,315,1309)
    t=T(2.67);e=ease(t,1.41,.77)
    put(B,61.52,e*(noise(len(t),163,367)+.39*noise(len(t),706,2320)),.012,.12)
    # Laundry wire flexing above a narrow passage.
    for a,p in [(64.68,-.68),(65.59,.75),(66.44,-.91),(67.88,.74),(69.33,-.57),(70.50,.83),(71.22,-.78)]:
        flutter(B,a-.35,U(.91,1.5),p,-p*.63,U(.018,.033))
        grate(B,a-.15,.55,p,.012,561,3300,67,.011)
        strike(B,a+.083,.22,p,.031,194,(1,2.11,3.27),.046,.76,92,1430)
        if a>67:
            strike(B,a+.227,.62,p,.012,U(610,882),(1,1.67,2.64),.13,.28,529,5900)
    # Burning gas sputters to extinction at 92.09167; let the ear search for the returning air.
    t=T(2.47);e=env(t,0,0,.4,.28,1.91,.71,2.05,1,2.27,.94,2.31,.16,2.34,.74,2.43,.82,2.45,0)
    put(B,89.64167,e*(noise(len(t),1281,6810)+.58*noise(len(t),413,831))*(1+.17*drift(t,21)),.012,.55)
    for a,v in [(91.625,.73),(91.76033,.48),(91.933,.46),(92.0916667,1)]:
        strike(B,a,.165,.53,.079*v,163,(1,2.2,3.93),.031,.86,609,3430)
        wash(B,a-.016,.123,.53,.52,871,4900,.013*v,.23,44)
    for a,p,q,g,d in [(92.395,-.61,.76,.034,1.06),(92.698,.51,-.70,.042,1.21),(92.885,-.4,.84,.035,.92),(93.08333,.68,-.91,.023,1.04),(92.722,.15,-.36,.016,1.98),(93.258,-.41,.34,.023,1.84),(93.853,.38,-.61,.014,1.55)]:
        flutter(B,a,d,p,q,g*.66,True)
    raven(B,92.862,.47,.049,.41)
    raven(B,93.643,-.43,.038,.37)
    raven(B,94.542,-.72,.029,.45)
    raven(B,95.23,.69,.016,.28)
    # The barely visible impression of something breathing, no vocal recording.
    wash(B,144.493,2.865,-.65,.53,253,960,.011,.68,3)
    wash(B,145.15,2.12,.72,-.71,853,2780,.004,.49,4)
    t=T(3.04);ph=phase(t,55*(1-.067*s(t,.021,3.00)))
    put(B,144.657,ease(t,1.73,1.20)*(sine(ph)+.41*sine(2.02*ph)+.19*sine(3.98*ph)+.07*sine(7.01*ph)),.026,.01)
    return space(B,1.64,.33,3310,.026,[(.031,.39),(.071,.21),(.136,.19)])
def toll(B,a,m,g,p,d=7.5):
    # Cast bronze: hum, prime, tierce, quint and stationary nominal, separately beating pairs.
    t=T(d); x=np.zeros_like(t); f=hz(m)
    for k,w,tail in [(.499,.48,2.74),(.998,.73,2.04),(1.194,.73,2.18),(1.507,.34,1.68),(2.004,1.,1.76),(2.732,.39,1.13),(3.006,.51,1.25),(3.923,.46,1.09),(4.676,.34,.91),(5.381,.29,.73),(6.764,.25,.65),(8.491,.17,.55),(11.36,.12,.49),(13.10,.08,.30),(14.81,.068,.29),(18.6,.042,.17)]:
        driftHz=U(.15,1.18)
        pair=sine(tau*k*f*t+U(-.28,.28))+.66*sine(tau*(k*f+driftHz)*t+U(-.28,.28))
        x+=pair*w*np.exp(-t/tail)
    strike(B,a-.004,.41,p,.96*g,f*.65,(1,1.31,2.31,5.76),.058,.65,703,4281)
    strike(B,a+.012,.78,p,.91*g,f*6.4,(1,1.39,1.74,2.56,3.63),.145,.31,1486,6000)
    put(B,a,(x+noise(len(t),131,719)*np.exp(-t/.091)*.49)*ease(t,.009,.62),g,p)
def bells(B):
    for a,m,g,p in [(.69,47,.010,-.59),(6.71,52,.006,-.35),(42.94,52,.037,.06),(45.37,55,.027,-.48),(47.64,59,.022,.48),(68.825,47,.006,.57),(98.39,52,.011,-.26),(128.374,55,.014,.73),(135.259,59,.018,-.51),(136.8,55,.014,.68),(138.2625,47,.042,.08),(141.04125,52,.023,-.43),(149.46,47,.010,.56)]:
        toll(B,a,m,g,p)
    return space(B,6.72,.63,3440,.073,[(.08,.38),(.153,.25),(.279,.17)],.29)

