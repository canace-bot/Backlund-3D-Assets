"""Individual optical edits. Coordinates are relative to the 2.40:1 camera gate."""
from functools import lru_cache
from develop import cv2, np, diffusion, base, OpenEXR
from timeline import frames

def ease(t):
    u=np.clip(t,0,1) if isinstance(t,np.ndarray) else min(1,max(0,t))
    return u*u*(3-2*u)

def mix(a,b,u):
    if np.ndim(u)==2:u=u[:,:,None]
    return a+(b-a)*u

def rgb(*v):
    return np.array(v,'f')

def gray(a):
    return cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)

def soft(a,sigma):
    if sigma<.17:return a
    return diffusion(a,sigma*a.shape[1]/960)

def focus(a,radius):
    # Integrate nine-blade circles of confusion in light space, retaining hot practicals.
    r=radius*a.shape[1]/960
    if r<.4:return a
    w,h=a.shape[1],a.shape[0]
    scale=max(1,r/7)
    small=cv2.resize(a*a,(round(w/scale),round(h/scale)),interpolation=cv2.INTER_AREA)
    v=r/scale
    m=int(np.ceil(v))+1
    y,x=np.mgrid[-m:m+1,-m:m+1]
    q=np.pi/9
    edge=np.hypot(x,y*1.087)*np.cos(np.mod(np.arctan2(y*1.087,x)+q,2*q)-q)
    kernel=np.clip(v*np.cos(q)+.53-edge,0,1).astype('f')
    b=cv2.filter2D(small,-1,kernel/kernel.sum())
    if scale>1:b=cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC)
    return cv2.sqrt(np.maximum(b,0))

def crop(a,z,x,y):
    h,w=a.shape[:2]
    move=np.array([[z,0,x*(1-z)*w],[0,z,y*(1-z)*h]],'f')
    return cv2.warpAffine(a,move,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)

@lru_cache(3)
def turbulence(seed):
    rng=np.random.default_rng(seed)
    p=np.zeros((640,1280),'f')
    for n in [5,10,20,40,80,160]:
        p+=cv2.resize(rng.standard_normal((n,2*n),dtype='f'),(1280,640),interpolation=cv2.INTER_CUBIC)*(5/n)**.67
    return p

def steam(j,w,h):
    y,x=np.indices((240,576),dtype='f')
    x+=231+j*5.73
    y+=169+j*6.31
    def sample(seed,u,v):
        return cv2.remap(turbulence(seed),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    dx=sample(67,x*1.7-j*4,y*1.9)
    dy=sample(91,x*2.1,y*1.84-j*5)
    field=sample(73,x*1.79+17*dx,y*1.93+21*dy)
    return cv2.resize(np.tanh(.652*field+.27*dx),(w,h),interpolation=cv2.INTER_CUBIC)

def composite(pair,j,shot,foreground,w,h):
    x=(np.arange(w,dtype='f')[None,:]+.5)/w
    y=(np.arange(h,dtype='f')[:,None]+.5)/h
    if pair=='FD':
        # The first steam rises over the glazed station roof in the lower right.
        p=(j+.5)/17
        cloud=steam(j,w,h)
        edge=.521*(x-.5)+.346*(y-.5)+.103*cloud
        front=p+edge
        fog=ease((front+.48)*1.43)*ease((1.361-front)*1.72)
        whiteout=np.exp(-((front-.451)/.287)**2)
        veil=fog*(.252+.112*cloud+.067*(1-y)+.413*whiteout)
        crest=np.exp(-((front-.477)/.182)**2)*(1-ease((y-.277)/.458))
        veil+=(1-veil)*.947*crest
        tint=rgb(.344,.382,.441)+rgb(.151,.095,.065)*(1-x)[:,:,None]+.041*cloud[:,:,None]
        if j<0:c=shot('F')
        elif j>=17:c=shot('D')
        else:
            a,b=shot('F'),shot('D')
            lit=soft(ease((gray(b)-.43)*2.53),7)
            u=ease(.5+1.913*(p-.5+(edge+.092*lit)*4*p*(1-p)))
            c=mix(soft(a,6.17*p*p),soft(b,3.51*(1-p)**2),u)
        return mix(c,tint,veil*ease((j+10)/9)*ease((27-j)/10))

    if pair=='DG':
        # Match the rims as the train's bright connecting rod rises clear of the hub.
        p=ease((j+5.5)/5)
        if j<0:
            t=((j+10)/10)**2
            a=shot('D')
            n=1+int(17*t+4*t**.5)
            a=sum(crop(a,1+2.028*((j+10+.482*((i+.5)/n-.5))/10)**2,.424,.743) for i in range(n))/n
            a=soft(a,t*4.2)*(1-.23*ease((j+10)/7.2))
        if j>=-5:
            t=ease((10-j)/14)
            b=soft(crop(shot('G'),1+.062*t,.93,.015),t*t*1.83)
        if j<-5:return a
        if j>=0:return b
        dist=np.hypot((x-.486)*2.4,y-.373)
        rod=1-ease((y-.231)/.221)
        lead=.443*(.479-dist)+.346*rod*ease((j+4.12)/1.51)
        return mix(a,b,ease(.5+1.207*(p-.5+lead*4*p*(1-p))))

    if pair=='GB':
        # Keep the two 15s in register while the near rail gives way to the gatepost.
        r=np.hypot((x-.482)*2.4,y-.427)
        if j<11:
            s=ease((j+18)/25)
            a=crop(shot('G'),1+.204*s,.012,.316)
            shadow=ease((j+16)/23)*(.319+.17*ease(r/.83))
            a*=1-shadow[:,:,None]
            a=mix(a,soft(a,20*ease((j+6)/13)),1-ease((x-.219)/.179))
            a=soft(a,9.1*ease((j+.84)/8.45))
            if j<0:return a
        s=ease((25-j)/20)
        b=crop(shot('B'),1+.112*s,.983,.464)
        b=mix(b,soft(b,4.01*ease((9-j)/10)),ease((r-.052)/.159))*(1+.194*ease((19-j)/14))
        if j>=11:return b
        p=(j+.5)/11
        post=soft(ease((.227-gray(b))/.148),4.85)*(1-ease((x-.23)/.126))
        mask=.442*(x-.5)+.214*(.52-y)+.114*(.53-ease(r/.464))+.332*post
        return mix(a,b,ease(.5+1.19*(p-.5+mask*4*p*(1-p))))

    if pair=='BC':
        # Brass surround to enamel dial. A single pool of light crosses the door.
        if j<7:
            s=ease((j+21)/25)
            a=crop(shot('B'),1+.287*s,.417,.008)
            warm=soft(ease((gray(a)-.51)/.37),24)
            a+=warm[:,:,None]*rgb(.33,.208,.115)*s
            a=soft(a,4.46*ease((j+4)/12))*(1+.245*s)
            if j<0:return a
        s=ease((23-j)/21)
        b=crop(shot('C'),1+.267*s,.324,.995)
        b=soft(b,3.91*ease((10-j)/10))*(1-.376*ease((19-j)/17))
        if j>=7:return b
        p=(j+.5)/7
        dist=np.hypot((x-.318)*2.4,y-.471)
        return mix(a,b,ease(p+(.28-.51*ease(dist/.69))*4*p*(1-p)))

    if pair in ('KL','MA'):
        color,alpha=foreground(pair,j)
        if pair=='KL':
            back=shot('K' if j<0 else 'L')
            # The street falls into shadow under the umbrella. Hold some reflected
            # light on the coat as it crosses the lens, cooling it on the nave side.
            if j<0:back=back*(1-.193*ease((j+8)/5.5))
            q=ease((j+3.26)/5.63)
            bounce=mix(rgb(.215,.185,.162),rgb(.106,.133,.183),q)
            bounce=bounce*(1+.31*(.5-y)+.20*(.5-x)*(1-2*q))[:,:,None]
            color=mix(color,bounce,.755*ease((j+3.67)/1.84))
        elif j<0:back=shot('M')
        elif j>=13:back=shot('A')
        else:
            t=(j-6)/24
            centre=.5-1.834*t*(35.2/36)/(.94+.106*t)
            back=mix(shot('M'),shot('A'),ease((x-centre+.012)/.024))
        color+=.177*soft(back*(1-alpha),16)
        return cv2.sqrt(mix(back*back,color*color,alpha))
    if pair=='CH':
        # Lose the breakfast table in the tea steam, then find the lion on the gate.
        defocus=ease((j+21)/15)*ease((10-j)/15)
        haze=steam(j+4,w,h)
        cloud=np.exp(-((x-.37+.142*(y-.312))**2/.071+(y-.216)**2/.425))
        if j<0:
            t=ease((j+21)/18)
            a=focus(crop(shot('C'),1+.079*t,.026,.558),22.3*t*t)
            a*=1-.185*t
            if j<-15:c=a
        if j>=-15:
            b=focus(shot('H'),22.7*ease((6-j)/16)**2)
            if j>=0:c=b
            else:
                p=(j+15.5)/15
                u=ease(p+4*p*(1-p)*(.32*(.516-y)+.127*haze+.118*(x-.5)))
                c=mix(a,b,u)
        return mix(c,rgb(.52,.532,.554),defocus*cloud*(.185+.107*haze))

    if pair=='HI':
        # The fountain holds focus while the street changes. Its red matte isolates the jets.
        t=ease((j+16)/21)
        if j<7:
            z=1+.075*t
            a=crop(shot('H'),z,.735,.832)
            a=mix(a,a*rgb(.841,.938,1.071),t)
            pull=ease((j+15)/14)
            if pull>0:
                path=base/'renders/mattes'/f'H_{frames["H"]+j+1:04}.exr'
                matte=OpenEXR.File(str(path)).channels()['RGBA'].pixels[:,:,::3].astype('f')
                if matte.shape[1]!=w:matte=cv2.resize(matte,(w,h),interpolation=cv2.INTER_AREA)
                matte=crop(matte,z,.735,.832)
                water,cover=np.clip(matte,0,1).transpose(2,0,1)
                plate=np.dstack((a,np.ones_like(cover)))*np.sqrt(1-cover)[:,:,None]
                wide=focus(plate,26.2*pull*pull)
                bg=wide[:,:,:3]/np.maximum(.015,wide[:,:,3:])
                edge=np.clip(soft(cover,.53)*1.32,0,1)
                a=mix(bg,a,edge)
            if j<-7:return a
        q=ease((18-j)/23)
        b=crop(shot('I'),1+.091*q,.004,.038)
        b=mix(b,b*rgb(1.118,1.041,.983),q)
        if j>=7:return b
        p=(j+7.5)/14
        line=soft(water,.61)*np.exp(-((x-.778)/.057)**2)
        line*=1-ease((y-.603)/.126)*ease((p-.253)/.237)
        left=1-ease((x-.585)/.166)
        a=mix(focus(a,14.6*ease((p-.213)/.437)),a,line)
        b=mix(focus(b,13*ease((.721-p)/.44)),b,(1-left)*ease((p-.317)/.276))
        m=.167*(.47-y)+.314*(.462-x)+.169*(1-left)*ease((y-.631)/.149)
        m-=.067*line
        u=ease(.5+1.74*(p-.5+m*4*p*(1-p)))
        return mix(a,b,u)

    if pair=='IJ':
        # The pale strip of sky becomes the cool reflection at the top of the pressure glass.
        if j<7:
            a=shot('I')
            s=ease((j+13)/18)
            a=soft(a,5.13*s*s)*(1-.242*s)
            if j<-8:return a
        b=shot('J')
        if j>=7:return b
        p=(j+8.5)/15
        dx,dy=x-.57+.0021*j,y-.505-.0053*j
        radius=np.hypot(dx*2.4,dy)
        glass=1-ease((radius-.323)/.124)
        # A slight convex reflection draws the street inside the moving brass rim.
        curve=.167*ease((p-.131)/.504)*glass*(radius/.374)**2
        a=cv2.remap(a,(x+curve*dx)*w-.5,(y+curve*dy)*h-.5,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
        glare=np.exp(-((x-.557)**2/.014+(y-.218-.006*j)**2/.009))
        bezel=ease((radius-.337)/.073)*(1-ease((radius-.437)/.183))
        u=ease(p+4*p*(1-p)*(.351*ease((radius-.33)/.78)+.284*bezel-.202*glass-.11*glare))
        b=soft(b,6.24*(1-p)**2)
        c=mix(a,b,u)
        return c+glare[:,:,None]*rgb(.155,.168,.185)*(4*p*(1-p))**2

    if pair=='JK':
        # Hide the wheel and the horse on opposite sides of the same moving jet.
        p=(j+.5)/12
        light=np.exp(-((x-.792)**2/.147+(y-.413)**2/.563))
        cloud=steam(11+j,w,h)
        drift=1.082*(p-.51)+.662*(x-.51)+.092*(y-.47)+.087*cloud
        if j<0:c=shot('J')
        elif j>=12:c=shot('K')
        else:c=mix(shot('J'),shot('K'),ease(.5+3.05*drift))
        jet=np.exp(-(drift/.187)**2)
        vapor=rgb(.437,.415,.406)+light[:,:,None]*rgb(.272,.187,.111)+cloud[:,:,None]*.034
        c=mix(c,soft(c,19)*.53+vapor*.47,jet*.981)
        wave=ease((j+9)/15)*ease((21-j)/14)
        mist=wave*(.052+.227*light)*(.889+.172*cloud)
        glow=rgb(.727,.531,.416)+light[:,:,None]*rgb(.132,.208,.216)
        return mix(c,glow,mist)
    if pair=='LM':
        # Dusk enters through the high windows first, with the last footfall still in the nave.
        if j<-11:return shot('L')
        if j>=13:return shot('M')
        p=(j+11.5)/24
        a=shot('L')
        b=shot('M')
        sky=soft(ease((gray(b)-.336)*3.94),14)
        sun=np.exp(-((x-.813)**2/.144+(y-.247)**2/.233))
        lead=.497*(.455-y)+.219*(x-.576)+.132*(sky-.37)
        u=ease(.5+1.372*(p-.5+4*p*(1-p)*lead))
        a=soft(a,7.38*ease((p-.1)/.518))
        b=soft(b,12.63*ease((.769-p)/.426))
        c=mix(a,b,u)
        window=np.exp(-((x-.486-.38*ease((p-.273)/.473))**2/.029+(y-.246)**2/.037))
        gleam=window*ease((p-.095)/.26)*ease((.773-p)/.233)
        c=mix(c,rgb(.761,.461,.39),gleam*.416)
        return c+sun[:,:,None]*rgb(.103,.063,.046)*(4*p*(1-p))**2

    if pair=='AN':
        # Hold the steamer's cabin lights as out-of-focus gas lamps across the last shower.
        if j<0:
            p=ease((j+22)/17)
            a=shot('A')
            embers=ease((gray(a)-.46)*3.6)
            a=focus(a+rgb(.69,.412,.204)*embers[:,:,None]*p,22.8*p**2)
            if j<-17:return a
        if j>=0:return shot('N')
        b=shot('N')
        t=(j+17.5)/17
        flame=soft(ease((gray(b)-.486)*2.38),12)
        u=ease(t+(.236*(.57-y)+.109*(.53-x)+.427*flame)*4*t*(1-t))
        b=focus(b,15.74*ease((.814-t)/.68)**2)
        return mix(a,b,u)

    if pair=='NE':
        # Register the two brass inscriptions, then ease back in time for the hammer.
        p=(j+.5)/12
        b=shot('E')
        steps=1 if j<4 else 9
        b=sum(crop(b,1+.362*ease((24-j+.476*((i+.5)/steps-.5))/20),.012,.99) for i in range(steps))/steps
        if j>=12:return b
        a=crop(shot('N'),1+.033*ease(j/8),.943,.021)
        heading=soft(ease((gray(b)-.218)*3.61),9)
        brass=1-ease((y-.222-.044*np.sin(4.31*x))/.245)
        lead=.28*(brass-.41)+.162*(.56-x)+.149*heading
        u=ease(.5+(1+.465*brass)*(p-.5+4*p*(1-p)*lead))
        a=soft(a,9*ease((p-.063)/.574))
        b=soft(b,9.1*ease((.608-p)/.416))
        return mix(a,b,u)

    if pair=='EO':
        if j<-20:return shot('E')
        if j>=0:return shot('O')
        a=shot('E')
        b=shot('O')
        # Register the moon on the real moving watch crystal. Its position is measured
        # on the pre-roll, in 960 x 400 gate coordinates. The clock tower stays alive.
        track_x=[501.4,503.4,506.6,510.7,515.1,519.5,523.5,526.8,528.8,529.5,528.6,526,521.6,515.4,507.6,498.3,487.8,476.5,464.7,452.8]
        track_y=[182.4,187.2,190.7,193.2,195,196.2,196.6,196.4,195.4,193.6,191.2,188.1,184.6,180.8,177,173.4,170.3,167.8,166,164.6]
        mx,my=track_x[j+20]/960,track_y[j+20]/400
        p=(j+20.5)/20
        q=ease((j+20)/14)
        def register(f):
            ox=(683.37+.03091*(f+18.39)**2)/960
            oy=(56.61-.00657*(f+4.04)**2)/400
            u=ease((f+20)/14)
            # At full registration the 14.4 px lunar radius matches its 40.5 px reflection.
            z=1+1.814*u*u
            tx=float(np.interp(f+20,range(20),track_x))/960
            ty=float(np.interp(f+20,range(20),track_y))/400
            return z,(tx-ox)*u+ox*(1-z),(ty-oy)*u+oy*(1-z)
        zoom,dx,dy=register(j)
        # Integrate just the added camera travel over the open shutter.
        steps=1 if j==-20 else 21
        city=np.zeros_like(a)
        for n in range(steps):
            z,tx,ty=register(j+.466*((n+.5)/steps-.5))
            m=np.array([[z,0,w*tx],[0,z,h*ty]],'f')
            city+=cv2.warpAffine(a,m,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
        city/=steps
        d=np.hypot((x-.53)*2.4,y-.519)
        inside=np.minimum(np.minimum(x-dx,dx+zoom-x)*2.4,np.minimum(y-dy,dy+zoom-y))
        gate=1-ease((inside+.021)/.217)
        edge=ease((d-.287)/.659)
        rim=ease((p-.01)+4*p*(1-p)*(.691*edge-.318))
        u=1-(1-rim)*(1-gate*ease(p/.32))
        r=np.hypot((x-mx)*2.4,y-my)
        u*=1-(1-ease((r-.105)/.121))*(1-ease((p-.521)/.305))
        b=focus(b,13.2*ease((.786-p)/.526))
        city=soft(city,1.75*q)
        return mix(city,b,u)
    raise ValueError(pair)
