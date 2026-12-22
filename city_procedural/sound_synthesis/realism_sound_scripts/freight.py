from residences import *
def project():
    state=P/'motion.json'
    if not state.exists():
        state.write_bytes((P/'../review/cargoC.json').read_bytes())
    d=json.loads(state.read_text(encoding='utf-8-sig'))
    key=lambda name:np.array([u[name] for u in d])
    t=key('t');s=key('s');yaw=key('yaw')
    eye=key('eye');target=key('target');carrier=key('carrier')
    assert len(d)>=825 and np.all(np.diff(s)>=-.001)
    forward=target-eye
    forward/=np.linalg.norm(forward,axis=1)[:,None]
    right=np.column_stack([forward[:,1],-forward[:,0],np.zeros(len(forward))])
    right/=np.linalg.norm(right,axis=1)[:,None]
    positions={}
    for edge in [-1,0,1]:
        arm=np.column_stack([np.cos(yaw),np.sin(yaw),np.zeros(len(yaw))])
        source=(carrier+arm*edge*1.121)-eye;source[:,2]+=.42
        positions[edge]=np.clip((source*right).sum(1)/np.maximum((source*forward).sum(1),.5)*1.34,-.82,.82)
    return t,s,carrier[:,2],yaw,positions
def knot(b,a,g,p,label=None):
    # The same loosely wedged plank and retaining hoop sound together every time
    b.hit(a,94,g,p,.118,'wood',label)
    b.hit(a+.016,177,.65*g,p,.127,'wood')
    b.hit(a+.063,577,.308*g,p,.142,'thin')
    b.hit(a+.091,328,.23*g,p,.086,'steel')
    b.rub(a+.009,.119,.164*g,p,395,2376,117,.006)
def freight():
    time,s,z,yaw,pans=project();start=128.;back=A['return'];into=A['shed']
    qmap=lambda a:np.where(a<134.5,50.75+(a-start),73.25+(a-back))
    pos=lambda a,edge=0:np.interp(qmap(np.asarray(a)),time,pans[edge])
    b=Clip('11a-dock-air',0,127.41,151.37,tail=2.46)
    for a,d,p,g in [(127.97,1.03,.51,.039),(128.75,.81,-.55,.036),(129.17,1.51,.49,.031),(130.41,2.09,-.26,.024),(132.27,1.56,-.62,.018),(133.45,1.09,-.52,.012),(136.72,1.59,-.49,.008)]:
        ripple(b,a,d,g,p,p*.11)
    b.cloud(127.52,12.13,91,342,.016,-.56,-.49,.54,1.04,[0,.45,.31,.78,.58,1,.59,.51,.92,.31],.2,.61)
    b.cloud(133.31,14.51,159,611,.009,.17,-.48,.62,.94,[0,.83,.33,.31,.56,.74,.91,.57],.23,.61)
    b.cloud(146.8,4.72,47,143,.014,.06,.35,.76,.91,grain=.09,spread=.49)
    for j in range(29):
        a=b.u(135.13,147.31);p=b.u(-.81,.76);g=b.u(.009,.034)
        if a>141:g*=.49
        drop(b,a,p,g,b.u(421,2065))
    b.save([('quay',[128.,.79,134.4,.97,134.69,.45,138.34,.43,138.61,1,146.83,.74,147.59,0]),
            ('shed',[into-1.21,0,into-.09,.59,into+.48,.97])])
    b=Clip('11b-rope-and-winch',1,128.,139.56,'quay')
    a=A['strain']
    knot(b,a,.125,pos(a,-1),'strain')
    creak(b,a+.031,.84,pos(a,-1),pos(a,1),143,.115)
    b.rub(a,.92,.027,pos(a,-1),208,1290,115,.011,pos(a,1),'tension travels')
    # Every 29.6 cm of rise a pocket on the sheave engages. The lift eases at both ends.
    atime=ts(5.64)+start;high=np.interp(qmap(atime),time,z);v=np.interp(qmap(atime),time,np.gradient(z,time))
    power=np.clip(v/1.77,.0,1.05)
    tt=atime-start
    ph=phase(38+power*32)
    z1=np.sin(ph)+.58*np.sin(2.27*ph)+.41*noise(b.r,tt,78,252)+.22*noise(b.r,tt,233,890)
    b.add(start,z1*power*taper(tt,.33,.41),.038,pos(atime,-1),'hoist body from displacement')
    for j,h in enumerate(np.arange(high[0]+.138,high.max()-.016,.296)):
        a=float(np.interp(h,high,atime));p=pos(a,-1 if j%2 else 1)
        b.hit(a,204,.057,p,.084,'steel')
        b.hit(a+.023,b.u(677,703),.027,p,.118,'steel')
        b.rub(a+.015,.086,.012,p,521,3110,142,.009)
        if j in [6,13,17]:creak(b,a,.391,p,pos(a,0),143,.051)
    for j in range(37):
        a=b.r.triangular(128.28,129.91,133.94)
        drop(b,a,b.u(-.54,.48),b.u(.007,.036),b.u(590,1820))
    a=A['traverse'];knot(b,a,.121,pos(a,1),'traverse begins')
    b.hit(a+.105,268,.082,pos(a,-1),.194,'steel')
    creak(b,a+.096,.69,-.21,.13,155,.087)
    # Carry through the reverse angle as short off-axis chain rather than silence.
    for j in range(22):
        a=133.56+.241*j+b.u(-.012,.013)
        gain=np.interp(a,[133.57,134.42,134.57,136.95,138.43,138.67],[1,.97,.46,.42,.51,.83])
        pan=np.interp(a,[133.62,134.53,137.6,138.53],[.21,-.58,-.74,-.29])
        b.hit(a,112,gain*.087,pan,.082)
        b.hit(a+.026,287,gain*.053,pan,.116,'steel')
        if j%3==1:b.hit(a+.11,577,.021*gain,pan,.108,'thin')
    b.cloud(134.18,4.64,69,240,.013,-.39,-.64,.32,.61)
    b.save()
    b=Clip('11c-clerk-and-handcart',1,134.49,138.69,'yard')
    for i in range(8):
        a=134.61+i*.468+b.u(-.012,.012);p=-.32+.086*i
        sole(b,a,p,.072*(1-abs(i-4)*.117),'stone','clerk crossing' if not i else None)
        b.rub(a-.053,.233,.007,p,258,1772,192,.012)
    paper(b,135.86,.39,.021,-.06,.15,'register')
    paper(b,136.62,.21,.013,.11,.23)
    b.cloud(134.51,3.98,122,606,.014,.31,.17,.33,.42,[0,.19,.46,.55,.94,1.36],.29,.18)
    for j in range(13):
        a=134.63+j*.31;g=.021+.032*j/13.;p=.31-j*.014
        b.hit(a,182,g,p,.061,'wood')
        b.hit(a+.084,424,g*.71,p,.104,'steel')
    b.save()
    b=Clip('11d-brake-wheels-and-shed',1,back,151.13,tail=2.61)
    atime=back+np.arange(round((151.-back)*S),dtype='d')/S
    model=qmap(atime);tt=atime-back;v=np.maximum(0,np.interp(model,time,np.gradient(s,time)))
    rot=np.interp(model,time,np.abs(np.gradient(yaw,time)));dist=np.interp(model,time,s)
    p=pos(atime,1)
    z1=.77*noise(b.r,tt,61,311)+.33*noise(b.r,tt,341,1450)+.11*noise(b.r,tt,1750,4890)
    tr=.043*np.minimum(1.,v/1.9)**.74
    rolling=np.where(atime<A['contact'],.48,1.)*(.82+.16*np.cos(dist*tau/1.44)+.112*drift(b.r,tt,31))
    b.add(back,z1*rolling*tr*taper(tt,.088,.211),1.,p,'wheel velocity')
    body=osc(tt,69+8*v)+.43*osc(tt,146+10*v)
    b.add(back,body*tr*taper(tt,.18,.32)*.71,1.,pos(atime,0))
    mix=np.maximum(rot/.52,.0)*taper(tt,.43,.59)
    rise=np.clip(.092+.891*mix,.09,1.0)
    fr=349+156*rise+9*drift(b.r,tt,7)+89*v/2
    brake=phase(fr)
    sound=(.39*np.sin(brake)+.13*np.sin(2.09*brake)+.19*np.sin(2.53*brake)+.97*noise(b.r,tt,270,1890))
    b.add(back,sound*mix*(.69+.144*drift(b.r,tt,13)),.027,pos(atime,-1),'brake from measured yaw')
    a=A['turn'];knot(b,a,.085,pos(a,-1),'slow turn')
    b.rub(a,.34,.027,pos(a,-1),450,2820,132,.011,pos(a,1))
    creak(b,a+.31,.811,pos(a,-1),pos(a+.81,1),147,.071)
    for a,g,label in [(A['contact'],.127,'wheel contact'),(A['crest'],.118,'crest'),(into,.113,'shed lip'),(A['stop'],.109,'rests')]:
        p=pos(a,1);knot(b,a,g,p,label)
        b.hit(a+.031,68,g*.89,p,.163,'wood')
        b.hit(a+.112,213,.51*g,pos(a,-1),.059,'steel')
        if a==into:b.hit(a+.341,94,.078,pos(a,-1),.096,'wood')
    creak(b,142.67,.619,-.17,.11,119,.101)
    creak(b,144.52,.852,.17,-.31,141,.085)
    creak(b,148.83,.776,-.14,-.27,123,.053)
    # A cam on the axle and three deck pitches; map distance back to exposure time.
    k=(time>=73.25)&(time<=85.75)
    convert=lambda x:float(back+np.interp(x,s[k],time[k])-73.25)
    dp=lambda at:float(np.interp(qmap(np.array(at)),time,s))
    for a0,a1,step in [(back,A['contact'],.624),(A['contact'],A['crest'],.293),(A['crest'],151.,.476)]:
        for j,x in enumerate(np.arange(dp(a0)+step*.67,dp(a1)-.043,step)):
            a=convert(x);edge=(-1 if j%2 else 1);p=pos(a,edge)
            g=b.u(.054,.086)*(.7 if a0==back else 1)
            b.hit(a,131+b.u(-14,8),g,p,.072,'steel' if a0==back else 'wood')
            b.hit(a+.034,b.u(203,263),g*.56,pos(a,-edge),.051,'wood')
            b.rub(a-.009,.078,g*.124,p,462,2270,91,.004)
    for x in np.arange(dp(A['contact'])+.49,dp(151.),1.443):
        a=convert(x);b.hit(a,577,.029,pos(a,-1),.143,'thin','hoop rattle')
    b.save([('quay',[back,1.,145.,.82,into-.25,.53,into+.2,0]),('shed',[145.82,0,into-.34,.38,into+.18,1.26,150.8,1.07])])
    (P/'freight-review.json').write_text(json.dumps([dict(action=k,at=A[k],frame=round(A[k]*F),model=round(float(qmap(np.array(A[k]))),4),s=round(dp(A[k]),4),pan_l=round(pos(A[k],-1),4),pan_r=round(pos(A[k],1),4)) for k in ['strain','traverse','return','turn','contact','crest','shed','stop']],indent=2))
if __name__=='__main__':freight()
