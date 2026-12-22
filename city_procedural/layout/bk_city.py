"""Houses, road network, tide masonry and regiments of lamps."""
from city import *
HEARTH=[]
CITY_LIGHTS=np.asarray([p[:3] for p in L],dtype='f4')
SHELL=[]
def localPalette(d,r):
    choice={
        'west':('B09C88','99867A','A5937B','C3AE95','9E9489','867C74','998B79','8B7366'),
        'east':('67555A','76574A','4D4341','605A55','65433B','7A6454','78655D','6D604F'),
        'port':('6A5147','705546','826758','666562','765953','80624B','5A504A')}
    return np.array(rgb(r.choice(choice[d])))*r.uniform(.917,1.074)
def roof(s,x,y,w,h,z,t,d,r,col):
    c=r.choice(('384049','393D44','484747','504D4D','3C4040','403738'))
    peak=min(h*.5*r.uniform(.44,.79),6.6)
    # Machicolated cornice followed by a gabled slate or a flat parapet roof.
    s.box((x,y,z-.04),(w+.43,h+.43,.48),col*.85,3 if d=='west' else 0)
    if t==0:
        s.box((x,y,z+.33),(w+.13,h+.13,.37),c,9)
        if d!='port':s.box((x,y,z+.72),(w*.96,h*.67,.75),c,9)
        return
    inset=.28*min(w,h) if t==2 and d=='west' else 0.
    n=2 if t==3 else 1
    for i in range(n):
        cy=y-h*.5+h/n*(i+.5);dep=h/n*.5+.22;p=peak/(n**.71)
        a=atan2(p,dep)
        for j in [-1,1]:
            s.box((x,cy+j*(dep*.5),z+p*.5+.115),(w+.45,sqrt(p*p+dep*dep)+.21,.25),c,9,xrot(-j*a))
        for j in [-1,1]:
            edge=x+j*w*.5
            SHELL.append(np.array([[edge,cy-dep+.19,z],[edge,cy+dep-.19,z],[edge,cy,z+p]],'f4'))
            SHELL.append(np.array([[j,0,0,*col*.82,8]]*3,'f4'))
def build(s,near):
    rng=random.Random(1862); U=rng.uniform
    hero,detail=s,near
    for n,(x,y,w,h,z,sg,f,t,seed,d) in enumerate(H0):
        discard=palace_lot(x,y,w,h) or tissue(H0[n])!="unaltered"
        if discard:
            s,near=Shapes(),Shapes()
            hc,sc=len(HEARTH),len(SHELL)
        west=d=='west';port=d=='port';east=d=='east';face=y-sg*.5*h
        col=localPalette(d,rng)
        mat=21 if west else 22 if east else 23
        s.box((x,y,z*.5),(w,h,z),col,mat+.01*f)
        roof(s,x,y,w,h,z,t,d,rng,col)
        # Different clusters, materials and roof silhouettes; every surveyed lot is built.
        if port and rng.random()<.43:
            rad=U(1.06,2.48);cz=z+U(12,47);cx=x+w*U(-.29,.29);cy=y+h*U(-.28,.28)
            s.cyl((cx,cy,(z+cz)*.5),rad,cz-z,'583E36',8)
            s.cyl((cx,cy,cz-.6),rad*1.17,.85,'5C4D45',0)
            s.cyl((cx,cy,cz*.77+z*.23),rad*1.05,.43,'3F4040',6)
            if rng.random()<.54:HEARTH.append((cx,cy,cz,U(.85,1.65)))
        else:
            cx=x+(1 if rng.random()>.5 else -1)*w*.351
            cz=z+U(3.45,7.8)
            s.box((cx,y,(z+cz)*.5),(1.48,.98,cz-z),col*.71,8)
            near.box((cx,y,cz),(1.68,1.26,.37),col*.82,3)
            for dx in [-.4,.4]:near.cyl((cx+dx,y,cz+.54),.215,.96,'4C403D',8)
            if rng.random()<.16:HEARTH.append((cx,y,cz+1,U(.22,.54)))
        # Ground plinth, string courses and front cornices.
        near.box((x,face, .42),(w+.2,.38,.85),col*.69,0)
        cours=z/f
        for iz in ([1,f-1] if west else [1]):
            near.box((x,face,cours*iz),(w+.27,.4,.205),col*1.075,3 if west else 8)
        # Warm timber vestibules aligned to wall opening.
        if not port:
            count=max(2,int(w/(3.28 if west else 2.67)+.5))
            dx=w/count
            entry=x+(int(count*.5)+.5)*dx-w*.5
            yh=face-sg*.25
            dh=3.04 if west else 2.58
            near.box((entry,yh,dh*.5),(1.79,.33,dh),'41322C' if west else '302E2B',1)
            near.box((entry,yh-.185*sg,dh*.81),(1.33,.071,.36),'9C7750',4 if seed%3 else 12)
            near.box((entry,yh,dh+.21),(2.46,.97,.28),col*.95,3 if west else 0)
            near.box((entry,yh-.28*sg,.224),(2.3,.93,.22),col*.81,0)
            if west:
                for j in (-1,1):
                    near.cyl((entry+j*.99,yh-.14*sg,dh*.49),.18,dh,col,3)
                    near.box((x+j*(w*.5-.325),face,z*.49),(.55,.49,z*.98),col*1.085,3)
                for v in range(count):
                    nx=x-w*.5+(v+.5)*dx
                    for zz in (cours*1.18,cours*2.18):
                        near.box((nx,face-.18*sg,zz),(dx*.7,.57,.16),col,3)
            if seed%6==0 or (east and seed%3==0):
                j=1 if seed%2 else -1
                xx=x+j*w*.32
                near.box((xx,face-1.05*sg,3.18),(w*.29,2.14,.15),'705347' if seed%3 else '525C51',10,xrot(sg*.27))
                near.box((xx,face-2.1*sg,2.78),(w*.29,.1,.35),'433C39',10)
        if west and rng.random()<.15:
            # Hipped turrets, leaded cupolas and needle finials puncture the skyline.
            rad=min(w,h)*.168;cx=x-w*.223;cy=y-h*.21*sg;top=z+U(5,11)
            s.cyl((cx,cy,.5*(z+top)),rad,top-z,col,3)
            s.sphere((cx,cy,top),(rad*1.1,rad*1.1,rad*1.38),'365453',6,low=True)
            s.cyl((cx,cy,top+rad),.095,rad*3,'B79057',2)
        if discard:
            s,near=hero,detail
            del HEARTH[hc:]
            del SHELL[sc:]
    for a,b,c,d,district in W:
        s.box(((a+c)*.5,(b+d)*.5,.064),(c-a,d-b,.14),'8D8D89' if district=='west' else '737171',24)
    HEARTH.extend([(913,-453,50,1.45),(960,-455,62,1.65)])
    # Slim lamp ironwork and burners in physical positions; use proxy poles at distance.
    for i,(x,y,h,d) in enumerate(L):
        gas=30 if i==0 else 5
        s.box((x,y,h*.5),(.109,.109,h),'302F28',6)
        s.box((x,y,h),(.349,.339,.54),'FBD48C',gas)
        near.cyl((x,y,.5),.188,1,'26282A',6)
        near.cyl((x,y,1.04),.207,.126,'725F44',2)
        near.cyl((x,y,h-.37),.224,.212,'383630',6)
        near.cyl((x,y,h+.326),.304,.124,'4A3F32',6)
        near.cyl((x,y,h+.42),.152,.146,'534935',2)
        near.sphere((x,y,h+.518),.084,'9F7951',2,low=True)
        for j in [-1,1]:
            for k in [-1,1]:near.box((x+j*.182,y+k*.177,h),(.029,.033,.619),'473E30',6)
    # Quay walls and warehouses align to the Tussock rather than the cadastral grid.
    for x in np.arange(-1450,1451,12.):
        for sign in [-1,1]:
            y=river(x)+sign*52
            if min(abs(x-k) for k in BRIDGES)<14 or 140.<=x<=176.:continue
            angle=atan2(-.18+52/270*cos(x/270),1.)
            near.box((x,y,.177),(12.1/cos(angle),.72,.36),'89827A',0,zrot(angle))
            if x>600 and sign<0:
                s.cyl((x,y-.6,.44),.26,.87,'443F38',6)
                s.cyl((x,y-.6,.85),.39,.21,'443F38',6)
                for lot in range(rng.randint(1,4)):
                    dx=U(-4,4);k=U(-9,-3);z=U(1.3,2.62)
                    if any(abs(x+dx-Q)<6 for Q in (735,805,878)):continue
                    s.box((x+dx,river(x+dx)-52+k,z*.5),(U(1,3),2,z),'6F5140',1,zrot(angle+.3))
    from bk_parishes import transition
    transition(s,near,HEARTH)
    from fittings import facade
    facade(s,near,HEARTH)
    # Atmospheric perimeter; not included in the audited survey.
    for n in range(1600):
        x=U(-2850,2850);y=U(-1850,2120)
        if -1540<x<1540 and -1065<y<1005 or abs(y-river(x))<88:continue
        h=U(12.,42.)
        s.box((x,y,h*.5),(U(24,81),U(28,73),h),'474241',22.05)
def city_mesh():
    parts=[]
    if len(SHELL):parts.append(np.concatenate([np.concatenate(SHELL[::2]),np.concatenate(SHELL[1::2])],axis=1))
    X=np.arange(-5100,5101,12.)
    def strips(a,b,c,m,normal=(0.,0.,1.)):
        p=np.stack([a[:-1],a[1:],b[1:],b[1:],b[:-1],a[:-1]],axis=1).reshape(-1,3)
        parts.append(np.concatenate([p,np.tile([*normal,*rgb(c),m],(len(p),1))],axis=1))
    def g(y,z):return np.stack([X,y+X*0,z+X*0],axis=1)
    for sign in [-1,1]:
        y=river(X)+52*sign
        strips(g(y,0),g(y,-7.2),'5D5755',25,(0.,-sign,0.))
        strips(g(y,0),g(y+sign*3800,0),'464D55',19)
    strips(g(river(X)-52,-4.6),g(river(X)+52,-4.6),'263644',20)
    return np.ascontiguousarray(np.concatenate(parts),dtype='f4')
if __name__=='__main__':
    a=Shapes();b=Shapes();t=time.time();build(a,b)
    print('seconds',time.time()-t,'core',[len(p) for p in a.parts],'near',[len(p) for p in b.parts],'mesh',city_mesh().shape,'stacks',len(HEARTH))
