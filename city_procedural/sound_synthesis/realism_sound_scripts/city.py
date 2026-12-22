from residences import *
def carriage(b,a,d,vel,cycle,p,q,g,moving=True):
    t=ts(d);u=t/d
    lane=p+(q-p)*(smooth(u,.07,.97) if moving else u)
    energy=(.35+.65*np.sin(np.pi*u)**.62) if moving else levels(u,0,.76,.27,.96,.65,.78,.88,1,1,.55)
    road=.68*noise(b.r,t,69,294)+.21*noise(b.r,t,307,1212)+.16*noise(b.r,t,1231,4300)
    phase0=t*(vel/3.318)*tau
    rolling=(.86+.16*np.cos(phase0)+.12*np.sin(2*phase0)+.141*drift(b.r,t,46))
    b.add(a,road*rolling*taper(t,.089,.34),g*energy*.297,lane,'wet carriage '+str(vel)+' m/s')
    for x in np.arange(.08,d*vel,3.318):
        stamp=a+x/vel
        k=int(x/vel*S);x0=lane[k];gain=energy[k]*g
        b.hit(stamp,84,gain*.49,x0,.081,'wood')
        b.hit(stamp+.043,188,gain*.36,x0,.074,'steel')
        if b.u(0,1)>.72:b.rub(stamp+.035,.122,gain*.11,x0,501,2900,232,.009)
    for j in range(math.ceil(d/cycle)):
        for step,(off,l,k) in enumerate([(0,.72,-1),(.194,1,1),(.364,.67,-1),(.589,.87,1)]):
            dt=(j+off)*cycle+b.u(-.004,.004)
            if dt>=d or dt<0:continue
            idx=int(dt*S);x0=lane[idx]+.14*k;stamp=a+dt
            gain=energy[idx]*g*l*b.u(.87,1.13)
            b.hit(stamp,b.u(103,128),gain,x0,.039,'stone')
            b.hit(stamp+.009,b.u(188,234),.64*gain,x0,.056,'wood')
            b.hit(stamp+.014,b.u(603,810),.24*gain,x0,.036,'steel')
            b.rub(stamp+.012,.106,.19*gain,x0,376,3650,177,.009)
            if not moving and step==1:
                b.hit(stamp+.096,985,gain*.147,x0,.163,'thin')
                b.hit(stamp+.121,1331,gain*.114,x0,.119,'thin')
                ripple(b,stamp+.021,.217,.32*gain,x0,x0-.22)
def road():
    b=Clip('04e-avenue-rain',0,32.91,38.57,'street')
    b.cloud(32.87,5.68,253,1360,.011,.81,.13,.39,.76,grain=.17,spread=.63)
    b.cloud(32.95,5.56,1693,6750,.006,.26,-.14,.42,.77,grain=.14,spread=.57)
    for j in range(49):
        a=b.u(33.15,38.19);drop(b,a,b.u(-.78,.85),b.u(.003,.031),b.u(601,1741))
    b.save()
    b=Clip('04f-avenue-wheels',1,32.99,38.34,'street')
    carriage(b,32.956,3.281,5.62,.716,.035,.699,.097)
    carriage(b,36.061,2.321,4.27,.846,.174,.477,.088)
    b.save()
    b=Clip('12a-under-hire',1,151.,160.14,'street')
    b.rub(151.018,.477,.026,.48,370,1592,121,.009,.12,'harness')
    b.hit(151.44,165,.097,-.19,.131,'wood')
    b.hit(151.56,608,.046,.19,.147,'thin')
    b.hit(151.617,1486,.019,.21,.13,'thin')
    carriage(b,A['horse'],8.,11.75,.5,.15,-.07,.126,False)
    b.save()
def soot():
    b=Clip('09a-bend-and-coal',1,107.97,113.27,'street')
    carriage(b,108.01,3.46,4.27,.712,.127,.58,.056)
    b.rub(110.88,.56,.023,.46,197,1362,193,.009,.69,'sacking')
    b.rub(111.29,.872,.024,.49,143,1722,72,.012,.71,'coal shifts')
    for j in range(49):
        b.hit(b.r.triangular(111.26,111.65,112.34),b.u(181,592),b.u(.006,.042),b.u(.42,.71),b.u(.023,.068),'stone')
    b.hit(112.436,137,.093,.59,.151,'wood')
    b.hit(112.471,311,.059,.64,.111,'steel')
    b.save()
    b=Clip('09b-gas-mantle',3,112.95,116.5,'street')
    a=A['gasoff'];t=ts(a-112.97+.014)
    v=.67*noise(b.r,t,414,1206)+.52*noise(b.r,t,1440,5500)
    f=.77+.17*drift(b.r,t,13)+.14*drift(b.r,t,57)
    b.add(112.97,v*f*taper(t,.72,.019),.021,.03+.31*(t/t[-1]),'gas jet')
    t=ts(.27)
    z=.47*noise(b.r,t,89,342)+.37*noise(b.r,t,380,1850)+.48*osc(t,196-91*smooth(t,0,.113))
    b.add(a,z*taper(t,.012,.193)*np.exp(-t/.083),.071,.31,'mantle snuff')
    b.save()
    b=Clip('09c-wing-flock',3,113.,119.24,'street')
    for a,p,g,h,d in [(113.48,-.55,.013,591,.37),(114.11,.35,.017,496,.46),(117.58,-.39,.024,472,.31),(117.71,.46,.015,599,.44),(118.43,.14,.012,494,.48)]:
        t=ts(d);u=t/d
        f=phase(h*(1+.08*np.sin(pi*u)-.17*smooth(u,.35,1)+.039*drift(b.r,t,53)))
        w=np.sin(f)+.7*np.sin(2.06*f)+.41*np.sin(3.1*f)
        z=(.54*w+.57*noise(b.r,t,573,1586)+.23*noise(b.r,t,1277,3475))*(.73+.26*drift(b.r,t,64))
        b.add(a,z*taper(t,.024,.09),g,p)
    for j in range(11):
        a=A['wing']+(1.302 if j==0 else 1.146 if j==1 else .0 if j==2 else b.u(-.02,.73))
        p0=b.u(-.76,.81);p1=-p0+b.u(-.15,.15)
        cycle=b.u(.237,.335);n=4 if j<2 else b.r.integers(4,8)
        for k in range(n):
            v=k/n;p=p0+(p1-p0)*v;g=(.79+.21*np.cos(5*v-2.1))*(.029 if j==0 else .023 if j==1 else .012)
            a1=a+k*cycle+b.u(-.012,.012)*(k>0)
            b.rub(a1,.172,g,p,146,809,351,.008,p+.06,('near wing' if not j else 'flock rises' if j==2 else None) if not k else None)
            b.rub(a1+.023,.121,.34*g,p,860,4630,87,.009,p-.04)
            b.rub(a1+cycle*.55,.084,.32*g,p,363,1579,204,.006)
    b.save()
def skyrain(b,a,d,g):
    b.cloud(a,d,53,173,g*.77,-.53,.29,1.13,1.17,[0,.41,.24,1,.45,.55,.66,.87,1,.32],.16,.64)
    b.cloud(a+.09,d-.03,384,1170,g*.31,.37,-.42,1.42,1.29,[0,.47,.43,.89,.68,1.,1,.27],.18,.81)
    b.cloud(a+.23,d-.67,1100,6510,g*.25,-.46,.03,1.73,1.39,[0,.38,.29,1,.75,.61,1,.36],.15,.66)
    for k in range(int(7*d)):
        at=b.u(a+.64,a+d-.62);p=b.u(-.86,.78)
        t=ts(.068)
        z=noise(b.r,t,1701,7990)*np.exp(-t/.014)
        b.add(at,z*taper(t,.001,.018),g*b.u(.21,1.12),p)
def sky():
    b=Clip('01a-rain-above-the-city',0,0,10.55,'air')
    skyrain(b,-.07,10.76,.025)
    b.save()
    b=Clip('13a-roof-air',0,159.71,172.7,'air')
    for a,d,p,q,g in [(159.78,6.92,.23,-.49,.018),(164.69,5.41,-.73,.38,.017),(168.76,3.91,.41,-.39,.012)]:
        b.cloud(a,d,66,251,g,p,q,.81,.91,grain=.19,spread=.63)
        b.cloud(a+.39,d-.55,331,990,g*.39,p,q,.61,.62,grain=.11,spread=.52)
    for a,p in [(161.23,.45),(162.76,.36),(165.13,-.37),(166.77,-.53),(168.61,.33)]:
        drop(b,a,p,.039,b.u(691,890));drop(b,a+.092,p-.11,.018,b.u(1177,1924))
    b.save()
    b=Clip('15a-shadow-air',0,177.54,183.66,'air')
    b.cloud(177.61,5.98,64,139,.013,.14,-.53,.68,1.09,[0,.39,.51,1,.63,.93,1,.49],.19,.47)
    b.cloud(178.33,4.76,324,1184,.006,-.77,.43,.93,.87,grain=.14,spread=.37)
    b.save()
    b=Clip('16a-rain-returns',0,182.61,194.22,'air')
    skyrain(b,182.61,11.61,.023)
    b.save()
def bell():
    b=Clip('14a-escapement',1,169.,172.5,'bronze')
    for j in range(6):
        a=169.12+j*.5
        g=.021+j*.004
        b.hit(a,235 if j%2 else 176,g,.37-.09*j,.093,'steel','escapement')
        b.hit(a+.057,520,g*.69,.13-.07*j,.065,'steel')
        b.rub(a+.022,.128,.12*g,.11,278,2690,128,.012)
    b.rub(171.83,.407,.015,.23,119,611,117,.019,-.06,'hammer arm')
    b.save()
    b=Clip('14b-tower-bell',3,172.25,184.21,'bronze',tail=5.4)
    a=A['bell'];d=12.84;t=ts(d)
    hum=82.4069
    # Hum, prime, tierce, quint, nominal and late bronze modes. Each opposing
    # anti-node has a slightly different frequency, Q, pan and build-up.
    partials=[(1.,.77,4.19,.381,.058),(2.001,.91,3.84,.589,.031),(2.397,.73,3.47,.757,.027),(2.996,.39,2.67,1.106,.023),
           (4.015,.69,2.81,.903,.019),(5.32,.29,1.34,1.57,.013),(6.09,.35,2.19,1.21,.011),
           (7.014,.19,1.02,2.52,.009),(8.138,.34,1.89,2.107,.009),(11.391,.25,.748,3.465,.007),
           (12.87,.23,.59,3.14,.006),(16.02,.137,.337,4.89,.005),(20.48,.114,.231,6.41,.003),
           (23.77,.097,.251,6.63,.002),(34.52,.071,.117,8.82,.001)]
    for j,(r,g,decay,delta,rise) in enumerate(partials):
        phi=b.u(.0,tau);pan=b.u(-.37,.43)
        depth=.085*np.cos(tau*.251*t+phi)+.057*np.sin(tau*.53*t+3.117*phi)
        for k in (0,1):
            freq=hum*r+delta*k
            x=np.sin(freq*t.astype('d')*tau+phi+.51*k).astype('f')
            x*=np.exp(-t/(decay*(.93 if k else 1.)))*taper(t,rise,.931)
            b.add(a,x*(1+depth),g*(.044 if k else .089),depth+(pan if k else -.71*pan),'strike' if not j+k else None)
    b.hit(a,113,.112,-.16,.086,'steel')
    for i,r in enumerate([2.001,2.397,6.04,8.11,10.74,13.573,16.61,20.13,25.25]):
        t1=ts(4.7);f=hum*r
        x=noise(b.r,t1,.966*f,1.034*f)*taper(t1,.045,.49)*np.exp(-t1/(1.1+.34*np.cos(i)))
        b.add(a+.069,x,.013-.0009*i,b.u(-.62,.62))
    # The distant facades take a second to answer, distinct from the strike.
    y=b.audio[round((a-b.at)*S):round((a-b.at+6.13)*S)].copy()
    y=filt(y,139,2517)
    t2=ts(len(y)/S)
    y*=taper(t2,.11,.8)[:,None]
    b.add(a+.344,y[:,::-1],.27)
    b.add(a+.491,y,.18)
    b.rub(a,.116,.017,-.12,960,7130,251,.006)
    # One change of perspective on the standing field at the orbit turn. Not a second strike.
    echo=filt(b.audio[round(S*(a-b.at)):].copy(),98,1070)
    u=ts(len(echo)/S)
    echo=echo[:,::-1]*taper(u,.511,1.23)[:,None]
    b.add(A['bell_return'],echo,.203,0,'orbit opens the reflection')
    b.save()
if __name__=='__main__':bell();sky();road();soot()
