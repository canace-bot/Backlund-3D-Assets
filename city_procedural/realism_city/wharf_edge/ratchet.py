"""Continuous travelling carrier, quay to receiving room. Crate identity stays fixed.
Lengths are in metres. There is no visual substitution, transform cut, or independent second cargo.
"""
from bk_wharf_r import *
from math import *
BRANCH=Bay(None,None,791.,49.05)
TOE=12.433;HIGH=8.322;FAR=1.347
def smooth(x):return max(.0,min(1.,x))**2*(3.-2.*max(.0,min(1.,x)))
def progress(x,acc=.14):
    q=max(.0,min(1.,x))
    if q<acc:return .5*q*q/(acc*(1.-acc))
    if q>1.-acc:return 1.-.5*(1.-q)*(1.-q)/(acc*(1.-acc))
    return (q-.5*acc)/(1.-acc)
@lru_cache(1)
def beam():
    # Guideway follows an original rear circulation passage between the roofed scales and coal bins.
    Q=V([bank(772.5,-8.2,6.84),(772.5,-188.,6.84),(772.5,-202.5,6.84),
       (773.318,-206.42,6.84),(776.544,-209.71,6.81),(782.677,-212.255,6.49),
       (790.626,-215.183,5.51),(794.428,-216.85,4.288),(795.617,-218.327,3.759),
       BRANCH.p(0.,13.741,3.435),BRANCH.p(0.,TOE,3.398)])
    u=[Q[1]-Q[0]]
    for i in range(1,len(Q)-1):
        a,b=Q[i]-Q[i-1],Q[i+1]-Q[i]
        u.append(norm(norm(a)+norm(b))*min(np.linalg.norm(a),np.linalg.norm(b)))
    u.append(Q[-1]-Q[-2]);B=[]
    for i in range(len(Q)-1):
        length=np.linalg.norm(Q[i+1]-Q[i]);n=ceil(length/.195)
        for v in np.arange(n)/n:
            B.append(Q[i]*(1.+v*v*(2.*v-3.))+Q[i+1]*(v*v*(3.-2.*v))+u[i]*(v*(v-1.)**2)+u[i+1]*(v*v*(v-1.)))
    B.append(Q[-1]);B=np.array(B)
    sigma=np.r_[0.,np.linalg.norm(np.diff(B[:,:2],axis=0),axis=1).cumsum()]
    return sigma,B
def rail(u):
    s,b=beam()
    if u>=s[-1]:
        a=u-s[-1];return BRANCH.p(0.,TOE-a,3.398+.329*smooth(a/4.17))
    return V([np.interp(u,s,col) for col in b.T])
@lru_cache(1)
def schedule():
    # Continuous arclength velocity envelope. Carts brake before the inside radius, 
    # then a tension-limited take-up instead of a sudden angular impulse.
    L=beam()[0][-1];s=np.linspace(0.,L,2201);ds=s[1]
    B=np.array([rail(u) for u in s])
    vel=np.gradient(B[:,:2],ds,axis=0)
    yaw=np.unwrap(np.arctan2(vel[:,0],-vel[:,1]))
    def filt(y,extent):
        steps=int(np.ceil(extent/ds))
        d=np.arange(-steps,steps+1)*ds
        z=np.exp(-.5*(d/(.352*extent))**2)
        return np.convolve(np.pad(y,(steps,steps),mode='edge'),z/z.sum(),mode='valid')
    yaw=filt(yaw,1.608)
    curve=np.abs(np.gradient(yaw,ds))
    limit1=.524/np.maximum(curve,.0001)
    limit2=np.sqrt(.891/np.maximum(curve,.0001))
    def propose(peak):
        v=np.minimum(np.minimum(limit1,limit2),peak);v[0]=0.;v[-1]=0.
        for i in range(1,len(s)):v[i]=min(v[i],sqrt(v[i-1]**2+2.*ds*1.52))
        for i in range(len(s)-2,-1,-1):v[i]=min(v[i],sqrt(v[i+1]**2+2.*ds*1.62))
        w=.5*(v[1:]+v[:-1])
        elapsed=np.r_[0.,np.cumsum(ds/np.maximum(w,.001))]
        return elapsed,v
    low,high=1.6,5.39
    for _ in range(20):
        mid=(low+high)*.5
        if propose(mid)[0][-1]>21.312:low=mid
        else:high=mid
    clock,v=propose(high)
    # Limit speed on both primary curves; if braking needs more time, use that time from the long start.
    return clock,s,yaw,v
def path(t):
    clock,S,yaw,v=schedule()
    offset=77.40-clock[-1]
    carriage=np.interp(t-offset,clock,S)
    if t<77.40:return carriage
    # The ramp has its own lower gearing, no static jump at the transfer point.
    u=(t-77.40)/8.393
    return S[-1]+(TOE-FAR)*progress(u,.318)
def angle(u):
    a,b,c,d=schedule();end=pitch(791.)
    natural=np.interp(u,b,c)
    return natural+(end-natural)*smooth((u-(b[-1]-.79))/.79)
def lift(t):
    # An initial still pull on the sling, then up, then ease out at the travel beam.
    t0=77.40-schedule()[0][-1]
    return -3.7785+6.2845*smooth((t-50.971)/max(.61,t0-50.971))
def shoe(u):
    a=u-beam()[0][-1]
    if a<-.21:return .026
    if a<.0:return .026+.042*(1.+a/.21)
    if a<4.111:return .068+.784*(a/4.111)
    return .852+.031*smooth((a-5.89)/.71)
def pose(t):
    s=path(t);r=rail(s);a=angle(s)
    h=lift(t)
    r0=shoe(s-.423);r1=shoe(s+.423)
    ground=(r0+r1)*.5
    beta=smooth((t-70.371)/7.029)
    h=(1.-beta)*h+beta*ground
    roll=atan2((r0-r1)*beta,.846)
    return s,r,a,zrot(a)@xrot(roll),h
def tower(s,m):
    L=beam()[0][-1];x=np.r_[np.arange(.0,L+TOE-FAR,.627),L+TOE-FAR]
    for u,v in zip(x,x[1:]):
        p=rail(u);q=rail(v)
        for z,rr,col in ((.0,.096,IRON),(.19,.105,DARK),(.396,.115,BLACK)):
            s.line(p+V((.0,.0,z)),q+V((.0,.0,z)),rr,col,32,True)
        s.line(p,p+V((.0,.0,.37)),.073,IRON,6,True)
        if u<54.:
            s.line(p+V((.0,.0,.414)),q,.071,'714A34',32,True)
    for y0 in (-177.35,-190.05,-202.78):
        x=772.51
        for side in (-1.,1.):
            xx=x+2.14*side
            s.box((xx,y0,3.609),(.317,.387,7.23),IRON,6)
            s.box((xx,y0,.474),(.632,.646,.948),'594337',35)
            s.line((xx,y0,5.649),(x+.539*side,y0,7.187),.117,DARK,32,True)
            s.box((xx,y0+.233,4.619),(.301,.233,.418),'C68041',4)
        s.box((x,y0,7.331),(5.384,.515,.42),BLACK,6)
    # Hanger over the river cantilevers back to the first upright pair.
    s.box((772.5,-177.35,8.746),(.681,.77,3.139),IRON,32)
    for dx in (-.13,.13):
        for y in (-168.39,-187.44):s.line((772.5+dx,-177.35,10.28),(772.5+dx,y,7.303),.042,BLACK,6)
    for u in (43.747,51.879,60.327):
        r=rail(u);a=angle(u)
        ux=zrot(a)[:,0]
        side=-1. if u<48 else 1.
        v=r+side*2.279*ux;z=r[2]+.611
        s.box((v[0],v[1],.5*z),(.301,.293,z),BLACK,6,zrot(a))
        s.line((v[0],v[1],z),r+.5*V([0.,0.,1.]),.157,DARK,6,True)
        s.line((v[0],v[1],z-1.31),r+.481*V([0.,0.,1.])+.36*side*ux,.103,IRON,6,True)
    # Steel strips continue up the public dock ramp and across the threshold.
    for k in (-1.,1.):
        for a,b in [(-.207,.0),(.0,4.111),(4.111,6.161),(6.161,11.92)]:
            u=BRANCH.p(.571*k,TOE-a,shoe(L+a)-.021);v=BRANCH.p(.571*k,TOE-b,shoe(L+b)-.021)
            s.line(u,v,.039,'846B4C',32,True)
        s.box(BRANCH.p(.81*k,TOE-.103,.164),(.302,.333,.281),BLACK,6,BRANCH.R)
    for y in (8.233,5.201,1.486):
        p=BRANCH.p(.0,y,4.017);q=BRANCH.p(.0,y,5.734)
        if y<6.:s.line(p,q,.072,IRON,6,True)
    # Barrel hitch, scales, slate catchment below the rear wall.
    floor=Bay(s,m,791.,49.05)
    for i in range(6):
        for side in (-1.,1.):floor.block(side*1.17,-4.883+i*.571,.882,.413,.492,.109,'61452F',34)
    floor.block(.0,-3.329,1.314,3.062,.91,.18,'7B5431',34)
    for dx in (-1.273,1.273):floor.block(dx,-3.331,1.076,.253,.882,.591,DARK)
    for i in range(9):
        floor.block(.929,-3.212,1.411+.011*i,.426,.331,.014,'BAAB8B',36,zrot(.04*cos(i)))
    floor.rod(-.81,-3.32,1.746,.164,.581,'79623D',39)
    floor.rod(-.81,-3.32,2.154,.11,.342,'FCBD57',5)
    floor.rod(-.81,-3.32,2.341,.235,.122,IRON,32)
def hook(s,m,t):
    u,r,a,R,h=pose(t)
    rack=Bay(s,m,.0,.0)
    rack.origin=V([r[0],r[1],h]);rack.R=R
    b=rack.block;l=rack.line
    b(0.,0.,.394,1.316,1.225,.134,DARK)
    for sign in (-1.,1.):
        b(.571*sign,0.,.284,.092,1.317,.135,BLACK,6)
        for end in (-1.,1.):
            rack.rod(.571*sign,.423*end,.168,.166,.092,IRON,32,yrot(.5*pi))
            rack.rod(.633*sign,.423*end,.168,.081,.041,BRASS,39,yrot(.5*pi))
            for theta in (.0,1.571):
                w=.119*cos(theta+(u-beam()[0][-1])/.166);z=.119*sin(theta+(u-beam()[0][-1])/.166)
                l((.658*sign,.423*end-w,.168-z),(.658*sign,.423*end+w,.168+z),.016,BRASS,39)
    b(0.,0.,.941,1.186,1.038,.957,'865B36')
    for i in range(7):
        b((i-3)*.169,.0,1.439,.164,1.065,.043,'9B7348' if i%2 else '885F3C')
        for sign in (-1.,1.):b((i-3)*.169,.522*sign,.955,.162,.036,.927,('986640','7F5435','926342')[i%3])
    # Recognition: a dark repaired diagonal plank, red double selvedge and a real knotted rope.
    for sign in (-1.,1.):
        x=.604*sign
        for z in (.521,1.361):b(x,.0,z,.071,1.096,.081,DARK)
        l((x,-.502,.563),(x,.502,1.334),.061,'563827',34)
        for xx in (-.435,.435):
            b(xx,.0,1.481,.099,1.157,.047,IRON,32)
            b(xx,.552*sign,.971,.098,.057,1.01,IRON,32)
            for z in (.576,1.351):s.sphere(rack.p(xx,.588*sign,z),.032,BRASS,39,low=True)
            s.line(V([r[0],r[1],r[2]-.309]),rack.p(xx,.557*sign,1.435),.019,'73583B',34)
        for z in (.912,.965):
            b(x,.0,z,.085,1.111,.038,'913D2D',31)
            b(.0,.588*sign,z,1.231,.017,.036,'A63C2B',31)
    for i in range(5):
        q=i*2.*pi/5
        s.sphere(rack.p(.652,.0+.048*sin(q),.93+.068*cos(q)),(.061,.063,.052),'A88852',34,low=True)
    s.box(r-V([.0,.0,.142]),(.45,.563,.28),BLACK,32,zrot(a))
    for v in (-1.,1.):
        s.cyl(r+R[:,0]*.227*v,.158,.077,BRASS,39,zrot(a)@yrot(.5*pi))

