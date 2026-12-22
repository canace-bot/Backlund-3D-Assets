"""Sound edit. Use distinct channels for production sound, spot effects, footsteps and the clock."""
from acoustics import *
from approved import approved
from timeline import start,frames
import json,math
from collections import defaultdict
tracks={k:blank() for k in ('Original','Air','Machines','Steps','Bell','Rooms')}
cues=[]
sends=defaultdict(list)
rng=np.random.default_rng(128)
def sound(track,at,name,y,gain,pan=0,fade=(.03,.06),band=(34,0),space=None,wet=-12,peak=False):
    y=eq(y,*band)
    y=balance(y,pan)
    if gain is not None:
        y=at_level(y,gain,peak)
        if not peak and np.max(abs(y))>db(gain+17):
            y=tame(y,5.43)
    n=len(y)/rate
    y=edge(y,min(fade[0],n*.48),min(fade[1],n*.48))
    place(tracks[track],at,y)
    if space:sends[space].append((at,y*db(wet)))
    cues.append((round(at*rate),len(y),track,name,round(float(np.abs(y).max()),5),space or ''))
def spot(at,name,y,pk,**kw):
    sound('Machines',at,name,y,pk,peak=True,**kw)
def bed(at,name,src,offset,sec,gain,**kw):
    y=field(src,offset,sec) if isinstance(src,int) else stem(src,offset,sec)
    sound('Air',at,name,y,gain,**kw)

def inherited():
    for shot,dbx in zip('ABCDE',[-2.11,-1.23,1.3,-2.48,.23]):
        x=approved(shot)
        sound('Original',start[shot],shot,x*db(dbx),None,fade=(.004,.006),band=(0,0))

def morning():
    bed(0,'Roof wind','13a-roof-air',161.2,7.73,-35.7,fade=(1.05,.96))
    bed(.04,'Early rain','01a-rain-above-the-city',1.39,6.88,-39.8,fade=(1.96,1.32))
    bed(1.04,'From the water',561815,102.33,6.21,-41.7,pan=-.24,fade=(.81,1.11),band=(190,2720))
    y=field(832099,124,7.36)
    t=length(y)
    # Two four-bladed screws and unequal mechanical harmonics, heard through a quarter mile of air.
    phase=4*24*1.386*(1.0392*t-.00063*t*t)
    noise=eq(y,34,372)
    noise=at_level(noise,-8)
    mod=(.64+.188*np.sin(phase)+.196*np.cos(phase*.9974))[:,None]
    blades=.122*np.sin(phase*3)+.082*np.sin(phase*4.003)+.16*np.sin(2*phase+.42)
    hum=(noise*mod+blades[:,None])
    sound('Machines',0,'Royal mail',hum,-34.7,np.linspace(-.381,-.14,len(y)),(.914,1.412),(32,340),'roof',-10)
    flock=stem('09c-wing-flock',116.341,3.34)
    sound('Machines',2.477,'Rooks',flock,-38.1,np.linspace(-.637,.621,len(flock)),(.64,.63),(261,4040))
    whistle=speed(stem('03a-rail-pressure',25.473,1.896),.978)
    sound('Air',5.988,'At the crossing',whistle,-35.6,.128,(.526,.774),(213,2445),'roof',-7.82)
    bed(5.791,'Far rail','03b-platform-and-bogies',20.32,2.298,-34.2,fade=(1.049,.864),band=(31,1370))
    bed(6.115,'Valve behind the mist',574786,13.5,2.32,-39.2,fade=(1.062,.56),band=(262,4218))

def press():
    # Sheet edge passes the nip every 432 mm. The clutch and the paper share G.py's easing.
    t=np.arange(round(rate*5.72))/rate-.377
    def feed(t):
        h=np.clip((t-1.731)/2.52,0,1)
        return .499*t-.478*(2.52*(h**3-h**4/2)+np.maximum(t-4.251,0))
    travel=feed(t)
    phase=(travel-feed(119/24)+.147+.424)/.432
    velocity=np.maximum(0,np.gradient(travel)*rate/.499)
    material=field(490547,8,14.8)
    head=13.004+1.797*phase-8
    # Band-limit before variable-speed resampling. Use the advancing teeth to carry the slow-down.
    raw=eq(material,60,9200,4)
    p=np.arange(len(raw))/rate
    run=np.stack([np.interp(head,p,ch) for ch in raw.T],axis=1)
    run=run*(.011+.989*velocity**1.653)[:,None]
    sound('Machines',10.623,'Letterpress',tame(run,6.6),-32.16,-.22,(.39,.56),(77,6820),'room',-10)
    spot(14.197,'Clutch disengages',speed(field(490547,41.628,1.59),.855),-22.8,pan=-.08,band=(85,5503),space='room')
    clacks=field(832100,87,14)
    flap=stem('06d-cast-iron-and-paper',75.759,.459)
    for j,n in enumerate(range(math.ceil(phase[0]),math.floor(phase[-1])+1)):
        i=np.searchsorted(phase,n)
        a=11+t[i]
        clip=round(([89.76,93.724,97.468,98.404,100.34][j]-87-.049)*rate)
        y=speed(clacks[clip:clip+14800],.646+.33*velocity[i])
        spot(a-.048,'Gripper',y,-15.42+11*np.log10(velocity[i]),pan=.134,space='room',wet=-9.33)
        sound('Machines',a+.062,'Fly sheet',speed(flap,.948-.134*j),-39-j*.54,.29,(.071,.134),(234,9865))
    y=field(480042,26.77,5.58)
    sound('Machines',10.804,'Drive belt',y*np.interp(length(y),t+.196,.19+.81*velocity)[:,None],-32.7,.14,(.34,.608),(50,427),'room',-13)
    bed(10.57,'Print room','04a-gate-and-fire',38.99,5.93,-40,fade=(.46,.55),band=(67,1884))
    bed(15.28,'Approach to Minsk',398626,31.2,2.33,-34.4,fade=(.782,.84),band=(145,7071))
    bed(15.921,'Doorstep',398626,196.168,4.308,-34.2,fade=(.181,.515),band=(86,6824))
    # Green front door swings from frame 46. Brass ring follows.
    y=field(376461,17.709,.645)
    spot(17.829-.297/.878,'Minsk bolt',speed(y,.878),-16.8,pan=.151,space='lane',band=(46,7213))
    spot(17.889,'Door stile',speed(field(376461,23.901,1.079),.565),-24.4,pan=.235,space='room',band=(41,2956))
    spot(18.8,'Knocker',field(376461,22.482,.412),-26.2,pan=.14,space='lane',band=(357,7103))

def house():
    bed(20.03,'Behind the sash',428605,24.4,4.619,-40.1,fade=(.372,.83),band=(235,1462))
    bed(22.491,'Rain moves outside',398626,44.673,2.92,-40.1,fade=(1.431,.686),band=(104,1143))
    bed(23.427,'Visitors in the long room',872737,26.25,4.51,-43.7,pan=-.395,fade=(.672,2.692),band=(134,1090))
    bed(23.718,'Porcelain','04d-one-table',48.419,2.361,-40.6,fade=(.515,.342),band=(612,7243))
    bed(23.754,'Rain in the beds',398626,69.4,7.031,-36.3,fade=(.382,.612),band=(87,6125))
    # Water falls into the basin beyond the right-hand gate. Follow the focus change.
    spray=field(236980,16.142,7.22)
    sound('Air',23.743,'Fountain',envelope(spray,[0,1.394,2.612,5.688,7.21],[.061,.218,.738,1.,1.127]),-33.1,
           np.linspace(.637,.453,len(spray)),(.451,.634),(143,5748),'lane',-10.7)
    bed(25.114,'Basin drops',181890,60.88,5.644,-44.6,pan=.479,fade=(1.41,.548),band=(411,3170))
    bell=stem('04c-trades-and-stairs',45.68,1.333)
    spot(27.869,'Servants bell',bell,-35.1,pan=-.37,band=(321,2612),space='lane',wet=-6)
    bed(29.62,'Leading drops',428605,59,3.74,-37,pan=.284,fade=(1.247,1.631),band=(203,4700))

def east():
    bed(30.121,'Coal rain','07a-brick-and-water',84.86,7.897,-36.1,fade=(.532,.478))
    sound('Air',30.408,'In the tub',field(181890,15.31,2.603),-33.7,pan=.583,fade=(.218,1.672),band=(327,9911))
    drops=field(807590,0,6)
    for j,a in enumerate([.028,.432,.617,1.09,1.411]):
        k=round(([1.03,1.68,3.88,2.77,5.01][j]-.026)*rate)
        x=speed(drops[k:k+12720],.837+.197*rng.random())
        spot(30.5+a-.03,'Rain in a bucket',x,-22.6-2.21*j,pan=.553+.096*j,fade=(.007,.122),space='lane',wet=-14.6)
    y=field(480020,.57,7.344)
    rough=envelope(y,[0,2.2,6.8,7.36],[1.,1.073,.73,.54])
    sound('Machines',30.398,'Iron tyres',rough,-34.93,-.055,(.294,.531),(69,2860),'lane',-8.9)
    bed(30.607,'Wheel hubs',480042,25.618,7.364,-35.8,pan=-.056,fade=(.406,.76),band=(111,1450))
    bed(31.48,'Wet road',398626,51.12,6.422,-34.5,fade=(.918,.794),band=(205,7157))
    bed(31.819,'Workshop voices',872737,45.72,5.353,-43.2,pan=.508,fade=(1.282,2.22),band=(160,1527))
    bed(34.62,'Behind brick','08a-intermittent-foundry',102.053,4.48,-32.3,pan=.241,fade=(1.93,1.3),band=(46,427))

def works():
    bed(37.084,'Inside St George',832099,57.992,6.888,-30.7,fade=(.573,.681),band=(71,3430))
    crank=field(832099,44,31.7)
    valve=field(832100,87,17)
    # Quartering on a pair of double-acting cylinders. Map each dead centre in the two cranks.
    t=np.arange(0,6.3,1/rate)
    a=.294+3.473*t+.044*np.sin(6.946*t)
    for i in range(1,14):
        when=t[np.searchsorted(a,i*np.pi/2)]
        k=round(([45.284,49.404,53.52,57.74,61.856,66.012,70.088,74.272][i%8]-44-.083)*rate)
        y=crank[k:k+24500]
        speed_ratio=.779+.146*(i%2)+.126*rng.random()
        x=speed(y,speed_ratio)
        pan=np.interp(when,[0,4,6],[-.302,.214,.373])+.053*(-1)**i
        spot(37.5+when-.083/speed_ratio+.017,'Cylinder',x,-12.59-3.7*(i%2)-1.482*(i%4==0),pan=pan,band=(28,891),space='works',wet=-10.9)
        k=round(([89.76,92.652,93.724,95.156,97.468,98.404,100.34,102.616][i%8]-87-.068)*rate)
        spot(37.5+when-.124,'Valve spindle',speed(valve[k:k+14600],.819+.228*rng.random()),-19.2-2.3*(i%2),pan=pan,space='works',wet=-8.5)
    y=field(574786,3.14,6.37)
    t=length(y)-.08
    air=.156+.839*np.exp(-((t-3.143)/.339)**2)+1.46*np.exp(-((t-4.671)/.566)**2)
    sound('Machines',37.42,'Cylinder exhaust',tame(y,5)*air[:,None],-28.3,.437,(.478,.533),(239,6819),'works',-10)
    glow=stem('06d-cast-iron-and-paper',72.382,2.43)
    sound('Machines',40.988,'Hot metal',glow,-32.8,.69,(.983,.683),(78,6240),'works',-11)
    spark=field(428605,54.6,2.44)
    sound('Machines',41.137,'Scale',spark,-39.4,.722,(.861,.919),(2067,9774),'works',-14)

def hillston():
    bed(43.06,'Wet afternoon',398626,166.42,7.71,-36.2,fade=(.875,.383),band=(100,6810))
    bed(43.41,'Exchange',872737,81.14,7.37,-37.5,pan=.166,fade=(.444,.558),band=(160,2500))
    bed(43.896,'Through the carriage glass','12a-under-hire',150.887,1.857,-39.1,pan=-.459,band=(380,3550))
    cart=field(480020,.266,7.55)
    t=length(cart)-.306
    travel=np.tanh((t-4.227)*.402)
    sound('Machines',43.194,'The brougham',cart*(1-.611*travel**2)[:,None],-31.8,travel*.61,(.426,.401),(43,1610),'lane',-11.2)
    audio=field(437103,19,15.82).mean(axis=1)
    splash=field(843134,33,9).mean(axis=1)
    taps=[19.3,19.616,19.924,20.228,20.5,20.856,21.164,21.756,22.064,22.368,23.604,23.928,24.552,25.2,25.532,25.816,
          26.124,26.444,26.748,27.376,27.688,28.284,28.592,28.892,29.828,30.136,30.456,31.076,31.732,32.064,32.352,32.66]
    hits=json.loads((base/'checks/K_hooves.json').read_text())
    for i,(t0,leg,x,y) in enumerate(hits):
        u=t0*24/167
        m=u*u*(3-2*u)
        dx=x+2.828-5.876*(.51*u+.49*m)
        dy=y+.298-.803*m
        dis=math.hypot(dx,dy)
        angle=(dx/dy+.0343-.0691*m)
        at=43.5+t0+dis/343
        pan=np.clip(angle*1.29,-.821,.821)
        pk=-15.6-14*abs(angle)**1.8-.884*(leg%2)-5*max(0,t0-6.4)
        # Each foot is separate. The diagonal pair reaches the street about 5 ms apart.
        centre=taps[(i*7+leg)%len(taps)]
        s=round((centre-.044-19)*rate)
        k=.91+rng.random()*.108-.068*leg
        snd=speed(audio[s:s+11902],k)
        sound('Steps',at-.044/k,'Trot '+str(leg),snd,pk,pan,(.015,.075),(64,5795),'lane',-9.74,True)
        si=round(((i*5%17)*.48+.366)*rate)
        sound('Steps',at-.023,'Cobble splash',splash[si:si+7864],pk-13.7,pan,(.018,.039),(875,7911),'lane',-14,True)

def chancel():
    bed(50.273,'Outside the porch',398626,228.44,8.12,-42.9,pan=-.24,fade=(.55,.57),band=(84,930))
    bed(50.383,'Saint Samuel','05b-flying-buttress',52.788,8.115,-39.7,fade=(.5,.846),band=(34,2694))
    y=stem('05a-nave',55.967,1.89)
    spot(54.239,'A clasp',y,-32.2,pan=.244,band=(235,4188),space='nave',wet=-3.8)
    y=stem('04d-one-table',48.919,.593)
    spot(52.114,'Coat on oak',speed(y,.742),-34,pan=-.491,band=(87,2930),space='nave',wet=-4.41)

def river():
    bed(57.39,'Water under the wharf',561815,30.97,10.482,-32.7,pan=.22,fade=(.709,2.611))
    bed(57.72,'Porters','11a-dock-air',133.77,8.829,-33.9,fade=(.612,.72))
    bed(59.6,'On the other shore',561815,104.04,8.644,-40.8,pan=-.232,fade=(1.127,1.649),band=(335,3601))
    bed(63.282,'Mooring chain','10b-ferry-ring',125.42,1.586,-36.64,pan=.433,fade=(.268,.32))
    data=np.array(json.loads((base/'checks/M_hoist.json').read_text()))
    timeline=(data[:,0]-1)/24
    y=stem('11b-rope-and-winch',127.789,5.191)
    # Read the actual hoist displacement. The pawl ratchets stop as the crane starts to swing.
    t=np.arange(round(7.5*rate))/rate
    s=np.interp(t,timeline,data[:,2])
    times=(s-s[0])/(s[-1]-s[0])*4.654+.22
    src=np.arange(len(y))/rate
    loop=np.stack([np.interp(times,src,ch) for ch in eq(y,106,4406).T],axis=1).astype('f')
    rise=np.clip(np.gradient(s)*rate,0,1.14)
    sound('Machines',58,'Winch pawl',loop*(.167+.83*rise)[:,None],-32.26,-.287,(.322,.422),(102,3646),'port',-9.21)
    y=field(832100,86.11,7.5)
    sound('Machines',58,'Iron gear',y*(.178+rise)[:,None],-32.78,-.263,(.203,.599),(60,2462),'port',-11)
    y=field(574786,33.681,4.693)
    sound('Machines',59.198,'Hoist steam',envelope(y,[0,1.14,1.64,2.714,3.12,4.691],[0,.21,1,.79,.27,0]),-33.43,-.43,(.46,.561),(340,7939),'port',-10.74)
    y=field(480042,24.731,3.853)
    sound('Machines',61.903,'Turntable',envelope(y,[0,1.07,1.78,2.7,3.85],[.08,.46,1,.574,0]),-33.9,-.271,(.51,.547),(54,1282),'port',-10.09)
    bed(64.868,'Ferry passing',481793,28.278,6.153,-35.9,fade=(.586,.873),band=(121,3616))

def tavern():
    bed(69.984,'The last shower',398626,311.068,8.096,-34.3,fade=(.694,.788),band=(83,9673))
    bed(70.17,'Gas bracket','09b-gas-mantle',112.792,2.814,-40.63,pan=-.422,fade=(.25,1.074))
    bed(70.28,'Eaves',428605,37.74,7.466,-37.4,pan=.344,fade=(.454,.679))
    people=field(872737,65.104,8.612)
    behind=eq(people,151,646,3)
    open_door=eq(people,124,6361)
    t=length(people)-.773
    q=np.clip((t-4.755)/1.346,0,1)
    angle=1.556*(1-q*q*(2.71-1.71*q))
    door=(np.maximum(0,np.sin(angle))**.736)*np.interp(t,[-.77,0,2.81,5.44,6.53],[.02,.179,.912,1.045,.1])
    mix=behind*.323+open_door*door[:,None]
    sound('Air',69.727,'Bravehearts',mix,-29.42,.132,(.889,.937),(70,11040),'room',-9.82)
    # The leaf seats at 6.101 s, then the brass latch comes home on the rebound.
    latch=70.5+6.101+12.74/343
    spot(latch-.918/.673,'Spring hinge',speed(field(216879,0,1.22),.673),-19.71,pan=.166,space='lane',wet=-9.25)
    spot(latch-.102/.892,'Oak closes',speed(field(376461,14.02,.705),.892),-12.2,pan=.154,band=(40,4545),space='lane',wet=-10.68)
    spot(latch+.034,'Latch',field(376461,15.635,.435),-23.8,pan=.16,space='lane',wet=-11.7)
    bed(76.89,'Above the roof','13a-roof-air',169.24,4.818,-37.81,fade=(.88,1.7))

def timepiece():
    for i,t in enumerate((77.604,78.104,78.549)):
        y=speed(field(832100,[93.669,97.408,100.277][i],.439),[.714,.649,.518][i])
        spot(t-.08,'Striking train',y,-21+i*1.76,pan=.383-i*.126,space='works',wet=-9.16)
    spot(78.963,'Hammer',speed(field(832099,45.262,.723),.74),-14.34,pan=.184,space='roof',wet=-13)
    x=stem('14b-tower-bell',171.6,11.65)
    sound('Bell',78.35,'Strike at 79',x*db(2.84),None,fade=(.044,1.217),band=(25,0))
    bed(81.748,'Inside after dark','15a-shadow-air',177.263,8.23,-42,fade=(1.338,1.838),band=(38,1676))
    # Alternate tick and tock from a real 5 Hz movement. Mirror the small pre-click after the hesitation.
    y=field(847217,11.1,4.711).mean(axis=1)
    strikes=[11.292,11.49,11.692,11.89,12.092,12.29,12.49,12.686,12.89,13.086,13.288,13.488,13.688,
             13.889,14.088,14.286,14.488,14.684,14.888,15.084,15.286,15.484]
    for shot,when in [('C',[.2*j for j in range(20)]),('O',[(j-.23)/5 for j in range(10)]+[2.289+(j-.21)/5 for j in range(1,24)])]:
        for i,t in enumerate(when):
            reverse=shot=='O' and i>=10
            p=strikes[i%len(strikes)]
            j=round((p-11.1-.037)*rate)
            tick=y[j:j+7656]
            ratio=.892 if shot=='C' else .784 if reverse else .981
            if reverse:tick=tick[::-1]
            bias=(.1225 if reverse else .037)/ratio
            g=-21.2-t*1.947 if shot=='C' else -18.4-1.199*t
            if t>6.1:g-=23*(t-6.1)
            pan=-.171 if shot=='C' else -.581*min(1,t/4)
            sound('Steps',start[shot]+t-bias,'Antique clock',speed(tick,ratio),g-3*(i%2),pan,(.014,.02),(171,14766),'room',-14.5,True)

def walkers():
    stone=field(521590,0,3.49).mean(axis=1)
    coat=field(816018,0,4.48).mean(axis=1)
    slime=field(843134,33,8.372).mean(axis=1)
    echo=field(616615,3.211,21.051).mean(axis=1)
    for code in 'HIJKLMN':
        rows=json.loads((base/f'checks/{code}_steps.json').read_text())['events']
        room={'H':'lane','I':'lane','J':'works','K':'lane','L':'nave','M':'port','N':'lane'}[code]
        nearest={'H':25,'I':12,'J':11,'K':25,'L':14,'M':17,'N':6}[code]
        level_at_nearest={'H':-29.1,'I':-21.94,'J':-31,'K':-35,'L':-21.13,'M':-28,'N':-19.97}[code]
        for j,(actor,foot,f,x,d,position) in enumerate(rows):
            if x<-.29 or x>1.29 or actor=='Barman':continue
            t=(f-1)/24
            pan=np.clip((x-.5)*1.377,-.813,.813)
            pk=level_at_nearest+20*np.log10(nearest/d)+rng.uniform(-1.77,.62)
            if actor=='Iron Gate customer':pk+=2.6-7*max(0,t-3.84)
            if actor=='In the nave':pk-=1.24
            if actor=='Coal porter':pk+=1.49
            if not 0<x<1:pk-=3.86
            delay=d/343
            at=start[code]+t+delay
            if code=='L':
                loc=[4.88,6.788,8.876,7.828,5.752,10.976,9.904,4.008,20.924,21.96,22.944,16.612][j]
                snd=echo[round((loc-3.326)*rate):round((loc-2.516)*rate)]
                offset=.115
            else:
                i=round(([.104,.712,1.272,1.844,2.404,3.048][(j+int(f/7))%6]-.073)*rate)
                snd=stone[i:i+14800]
                offset=.073
            k=rng.uniform(.856,1.097)
            if actor in ('Visitor','Ladies maid','On her way home','At the end of her shift'):k+=.136
            if actor=='Coal porter':k-=.127
            sound('Steps',at-offset/k,actor+' '+foot,speed(snd,k),pk,pan,(.018,.083),
                  (54,max(2206,8662-186*d)),room,-4.9 if code=='L' else -11.08,True)
            if code in 'IN' and not (actor=='Iron Gate customer' and t>3.69):
                hit=[33.428,33.92,34.38,34.868,35.348,35.812,36.264,36.744,37.232,37.724,38.204,38.684][(j*5)%12]
                pos=round((hit-33.081)*rate)
                sound('Steps',at-.078,'Wet sole',slime[pos:pos+13104],pk-5.41,pan,(.023,.081),(252,7618),peak=True)
            if actor in ['Iron Gate customer','In the nave','Coal porter','On her way home']:
                k=round(([.4,.724,1.04,1.372,1.692,2.028,2.372,2.688,3.028,3.356,3.708,4.016][j%12]-.12)*rate)
                sound('Steps',at-.238,'Cloth',coat[k:k+12650],pk-10.41,pan,(.055,.063),(377,4301),peak=True)

def print_mix():
    for space,items in sends.items():
        a=min(t for t,y in items)
        b=max(t+len(y)/rate for t,y in items)
        bus=blank(b-a)
        for t,y in items:place(bus,t-a,y)
        place(tracks['Rooms'],a,reflect(bus,space))
    import csv
    with (base/'edit/sound.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(['开始采样','采样数','分轨','声源','峰值','空间'])
        out.writerows(sorted(cues))
    for name,y in tracks.items():
        edge(y,.033,.687)
        save(name,y)
    s=sum(tracks.values())
    save('production',s)
    for code,at in start.items():
        n=round(at*rate)
        print(code,level(s[n:n+frames[code]*2000]),flush=True)

if __name__=='__main__':
    for section in [inherited,morning,press,house,east,works,hillston,chancel,river,tavern,timepiece,walkers]:
        section()
        print(section.__name__,len(cues),flush=True)
    print_mix()
