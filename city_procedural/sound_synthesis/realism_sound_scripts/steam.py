from engine import *

def drop(b,a,p,g,h,weight=.88):
    t=ts(.176)
    z=osc(t,h*(1+b.u(.08,.24)*smooth(t,0,.049)))*np.exp(-t/(.021*weight))
    z+=.32*osc(t,1.7*h*(1+.13*smooth(t,0,.064)))*np.exp(-t/.016)
    z+=.41*noise(b.r,t,370,2700)*np.exp(-t/.019)+.19*noise(b.r,t,2400,12900)*np.exp(-t/.008)
    b.add(a,z*taper(t,.0007,.044),g,p)
def ripple(b,a,d,g,p,direction):
    t=ts(d);u=t/d;x=.37*noise(b.r,t,129,386)+.47*noise(b.r,t,510,1650)+.21*noise(b.r,t,2300,7130)
    amplitude=taper(t,d*.39,d*.54)*(.9+.126*drift(b.r,t,13)+.109*drift(b.r,t,34))
    b.add(a,x*amplitude,g,p+(direction-p)*smooth(u,.18,.95))
    for j in range(30):
        t0=b.r.triangular(.03,.41,.97);h=b.u(221.,1490.)
        drop(b,a+d*t0,np.clip(p+(direction-p)*t0+b.u(-.22,.22),-.93,.93),b.u(.18,1.23)*g,h,b.u(.35,1.1))
def whistle(b,a,d,g,p,q,f,boat=False):
    t=ts(d);u=t/d
    bend=(.937+.064*smooth(t,0,.141)-.044*smooth(u,.73,1))*(1+.0018*drift(b.r,t,4)+.00063*drift(b.r,t,61))
    if not boat:bend*=1.-.025*np.tanh(5*(u-.54))
    z=np.zeros_like(t)
    for j,(r,v) in enumerate([(1.,1.),(1.504 if boat else 1.178,.62),(1.993 if boat else 1.512,.49)]):
        fundamental=phase(bend*f*r*(1+.00082*drift(b.r,t,9)))
        note=np.zeros_like(t)
        for k,c in enumerate([1,.46,.29,.32,.18,.083,.076,.05,.022,.048][:6 if boat else 10],1):
            note+=np.sin(k*fundamental+.3*k)*c
        z+=v*note*taper(t,.064+j*.07,(.34 if boat else .18)+.06*j)
    z+=noise(b.r,t,440,1770 if boat else 5500)*(.23 if boat else .348)*taper(t,.022,.21)
    if not boat:
        z+=noise(b.r,t,2200,7500)*(.21+.053*drift(b.r,t,21))*taper(t,.045,.171)
        pressure=1+.044*drift(b.r,t,28)
        z*=pressure
    z*=.87+.052*drift(b.r,t,10)
    z=filt(z,66,2440 if boat else 6000)
    b.add(a,z,g,p+(q-p)*smooth(u,.13,.91),'river whistle' if boat else 'rail whistle')
    b.add(a+(.187 if boat else .105),filt(z,155,1700 if boat else 3600),g*(.35 if boat else .23),-.67*p)
def breath_valve(b,a,d,p,g,whine=None):
    t=ts(d);u=t/d
    pressure=levels(u,0,0,.044,1,.213,.72,.356,.85,.674,.49,.85,.376,1,0)*taper(t,.01,.077)
    p0=pressure*(.92+.083*drift(b.r,t,16)+.038*drift(b.r,t,85))
    z=.38*noise(b.r,t,188,637)+.68*noise(b.r,t,630,2770)+.37*noise(b.r,t,3181,8790)
    if whine:z+=.34*osc(t,whine*(.92+.079*pressure+.006*drift(b.r,t,7)))
    b.add(a,z*p0,g,p-.19*u,'valve opens')
    b.hit(a,151,g*1.67,p,.092,'wood');b.hit(a+.038,566,g*.68,p,.086,'steel')
    b.hit(a+d-.094,248,g*.64,p,.064,'steel')
def steam():
    b=Clip('02a-lighter-wake',0,9.7,20.,'river')
    b.cloud(9.71,10.51,63,206,.021,-.61,.51,.68,1.17,[0,.18,.4,.78,.72,1,1,.3])
    for j in range(12):
        a=9.9+.817*j+b.u(-.11,.13)
        ripple(b,a,b.u(.58,1.31),b.u(.015,.041),-.61 if j%2 else .67,b.u(-.42,.42))
    b.save()
    b=Clip('02b-paddle-and-throttle',1,10.,20.,'quay')
    for j in range(21):
        a=10.21+j*.479+b.u(-.012,.012)
        p=float(np.interp(a,[10,13,18,20],[.02,.09,-.21,-.48]))
        g=.079*(.24+.76*math.exp(-.12*(a-15.97)**2))
        b.hit(a,104,g,p,.111)
        b.hit(a+.051,188,g*.51,p,.061,'stone')
        b.rub(a+.049,.27,.24*g,p,193,1100,150,.007)
        for _ in range(6):drop(b,a+b.u(.06,.32),p,g*.29,b.u(303,1220))
    b.save()
    b=Clip('02c-river-horn',3,14.875,18.5,'river')
    whistle(b,A['ship'],2.7,.089,.04,-.239,116.541,True)
    breath_valve(b,17.41,1.48,-.17,.028,334);b.save()
    b=Clip('03a-rail-pressure',3,19.82,33.,'station')
    breath_valve(b,A['engine'],1.39,.37,.082,784)
    breath_valve(b,23.77,1.13,.33,.037,426)
    whistle(b,A['steam1'],1.51,.074,.04,.09,328.8)
    whistle(b,A['steam2'],2.43,.078,.06,-.24,326.24)
    breath_valve(b,30.3,2.07,-.19,.041,529);b.save()
    b=Clip('03b-platform-and-bogies',1,19.71,33.,'station')
    for a,d,p,q,k in [(19.77,2.83,.51,-.67,1.),(22.48,2.52,.58,-.32,.47),(24.93,8.14,.14,-.41,.83)]:
        t=ts(d);u=t/d
        speed=.76+.19*smooth(u,.0,.64)+.023*drift(b.r,t,1.5)
        f=phase(56*speed)
        z=.59*np.sin(f)+.34*np.sin(f*2.14+.51)+.43*noise(b.r,t,51,175)+.17*noise(b.r,t,305,1447)
        b.add(a,z*taper(t,.26,.41),.051*k,p+(q-p)*u)
        axle=.254 if a<24 else .222
        for j in range(int(d/axle)):
            at=a+j*axle;v=j*axle/d
            pan=p+(q-p)*v;g=(.53+.47*math.sin(v*pi))*.117*k
            for dt in (0,.071):
                b.hit(at+dt,121+b.u(-8,8),g*(1 if dt==0 else .66),pan,.071,'stone')
                b.hit(at+dt+.016,b.u(334,447),g*.34,pan,.113,'steel')
            if j%3==0:b.rub(at+.059,.203,g*.31,pan,425,4290,143,.009)
        if a<21:
            b.rub(20.18,1.22,.026,.62,890,4960,308,.014,-.46,'coal draught')
        else:
            t=ts(d*.41);k=b.u(1460,1890)
            b.add(a+.37*d,osc(t,k*(1-.086*smooth(t,.03,t[-1])+.0019*drift(b.r,t,37)))*taper(t,.29,.33),.008,.51-u[:len(t)])
    b.hit(A['platform'],892,.063,.48,.27,'steel','far platform coupling')
    b.save()
    b=Clip('08a-intermittent-foundry',3,98.85,108.,'shed')
    for a,d,p,g,h in [(99.64,1.36,.32,.021,361),(101.44,.66,.41,.039,461),(101.96,.73,.47,.044,482),(104.33,1.71,.22,.076,692),(106.15,.844,-.08,.043,551),(107.12,.62,-.42,.041,452)]:
        breath_valve(b,a,d,p,g,h)
    for j in range(24):
        a=99.043+j*.361+b.u(-.014,.014);p=.43-.046*(j-8) if j>8 else .34+.014*j
        b.hit(a,87,.023+.037*min(1,j*.061),p,.129,'stone')
        b.hit(a+.133,b.u(295,320),.012+.016*min(1,j*.061),p,.077,'steel')
    b.save()
def archway():
    b=Clip('10a-river-and-vault',0,118.9,128.6,tail=2.3)
    b.cloud(118.76,10.02,73,406,.011,-.18,.42,.45,.76,[0,.39,.35,1,.63,.63,.81,.72,1,.21],spread=.59)
    for i in range(16):
        a=118.86+i*.575+b.u(-.193,.196);p=(-1)**i*b.u(.3,.78)
        ripple(b,a,b.u(.63,1.39),b.u(.019,.051),p,-.51*p)
    for a,p in [(120.53,-.57),(121.89,.58),(122.19,-.39),(123.63,.49),(125.37,-.53),(127.19,.26)]:
        for j in range(17):
            drop(b,a+b.u(.0,.328),p+b.u(-.22,.22),b.u(.013,.064),b.u(259,1831))
    b.save([('under',[119.,0.,120.55,.32,A['arch'],1.69,122.78,.95,123.38,.12,124.51,.04,A['openair'],0.]),
            ('river',[119.,1.,121.,.23,122.87,.38,123.5,.89,124.75,.91,125.21,1.12])])
    b=Clip('10b-ferry-ring',1,119.,128.5,tail=2.33)
    for a,p,g in [(119.68,-.46,.56),(120.52,-.17,.63),(122.2,-.13,1.),(123.32,.51,.66),(124.65,.68,.72),(125.68,.16,.54),(126.92,-.51,.79),(127.73,-.59,.54)]:
        b.hit(a,169,g*.072,p,.137,'wood')
        b.rub(a+.04,.44,.014*g,p,245,950,65,.012)
        b.hit(a+.198,398,.031*g,p,.231,'steel')
        for j in range(9):drop(b,a+b.u(-.03,.53),p,b.u(.011,.046)*g,b.u(403,1712))
    b.hit(125.924,624,.081,-.01,.301,'steel','ferry mooring ring')
    b.save([('under',[119,0.,121.,.42,A['arch'],1.70,122.78,.86,123.26,.14,124.46,.05,A['openair'],.0]),('quay',[124.6,.0,125.27,.83,128,1.04])])

