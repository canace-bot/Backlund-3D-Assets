"""Builders' finish: balusters, rainwork, casements, sunshades and gas plant."""
from city import *
def frontages(near):
    for x,y,w,h,z,sg,f,t,seed,d in H:
        front=y-.5*h*sg
        west=d=='west'
        east=d=='east'
        if not ((west and -930<x<-300 and abs(front-247)<13) or (east and ((55<x<315 and abs(front-264)<10) or (270<x<580 and abs(front-330)<11)))):continue
        count=max(2,int(w/(3.28 if west else 2.67)+.5));dx=w/count
        levels=z/f
        c1='B19E89' if west else '625049'
        wood='4B3930';dark='282B2C';mid='544E49'
        rand=random.Random(seed)
        def center(xx,yy,zz):return (xx,front-yy*sg,zz)
        def box(xx,yy,zz,X,Y,Z,c,mat=0):
            near.box(center(xx,yy,zz),(X,Y,Z),c,mat)
        # Iron rainwater drainage, pilasters, basement screens.
        xx=x-w*.5+.38
        near.cyl(center(xx,.36,z*.51),.107,z,dark,6)
        for level in range(f):
            near.cyl(center(xx,.36,level*levels+.91),.136,.143,mid,6)
        for i in range(count):
            wx=x-w*.5+(i+.5)*dx
            if i!=int(count*.5):
                # Fire blackened ground floor shutters and timber stalls.
                if east and rand.random()<.36:
                    for q in range(7):box(wx,.091,.34+q*.22,dx*.52,.15,.21,'393430',1)
                box(wx,.196,.5,dx*.67,.24,.17,c1,0)
            if west:
                # Quoins and arches give a strongly raked transverse shadow.
                for j in range(1,min(4,f)):
                    head=(j+.837)*levels
                    box(wx,.134,head,dx*.57,.29,.18,c1,3)
                    box(wx,.173,head+.1,dx*.71,.36,.095,c1,3)
                    for k in (-1,1):box(wx+k*dx*.25,.097,head-.313*levels,.089,.161,.591*levels,c1,3)
            else:
                if i%3==0:
                    for k in [-1,1]:box(wx+k*.659,.124,.5*levels,.205,.244,.689*levels,dark,1)
                if (seed+i)%4==0:
                    box(wx,.193,2.72,dx*.79,.375,.24,wood,1)
        if west:
            # First-storey balconies with wrought iron handrail and stone consoles.
            balz=levels+.234
            x0=x-w*.5+.72
            box(x,.45,balz,w-1.33,1.28,.238,c1,3)
            for dz in (.22,.95):box(x,1.,balz+dz,w-1.4,.073,.078,dark,6)
            for j in np.arange(.0,w-1.32,.266):
                box(x0+j,1.,balz+.584,.037,.041,.78,dark,6)
            for i in range(count):
                wx=x-w*.5+(i+.5)*dx;box(wx,.359,balz-.35,.32,.82,.47,c1,3)
            if seed%3:
                for q in (-1,1):
                    xx=x+q*w*.37
                    near.cyl(center(xx,.41,2.95),.086,.29,'9F7E52',2)
                    near.box(center(xx,.42,3.24),(.276,.243,.389),'D0A164',4)
                    near.box(center(xx,.42,3.46),(.412,.339,.128),dark,6)
            # Finial bars on limestone lips, both ends of each house.
            for q in [-1,1]:
                span=w*.21;xx=x+q*(w*.5-span*.5-.25)
                box(xx,.97,.314,span,.34,.302,mid,0)
                box(xx,.98,1.261,span,.081,.062,dark,6)
                for xx0 in np.arange(xx-span*.5,xx+span*.5,.17):
                    box(xx0,.981,.952,.041,.041,1.101,dark,6)
                    near.sphere(center(xx0,.981,1.515),(.042,.042,.093),'86755A',2,low=True)
        else:
            # Ad hoc service stairs, wall vents and suspended merchant boards.
            if seed%3!=0:
                wx=x+min(.21*w,3.3);j=1+(seed%2)
                box(wx,.512,levels*j,w*.42,1.18,.16,dark,6)
                box(wx,1.09,levels*j+.91,w*.42,.073,.069,mid,6)
                for b in np.arange(wx-w*.209,wx+w*.211,.34):box(b,1.098,levels*j+.45,.039,.056,.9,dark,6)
                l=wx+w*.17
                for k in [-1,1]:box(l+k*.281,1.15,levels*j*.5+.8,.063,.089,j*levels-.61,dark,6)
                for b in np.arange(1.46,levels*j+.24,.275):box(l,1.15,b,.594,.059,.057,mid,6)
            x2=x+min(w*.3,5.);z0=rand.uniform(3.8,5.6)
            box(x2,.836,z0,.103,1.825,.126,dark,6)
            for k in (1.52,.42):box(x2,k,z0-.225,.046,.039,.4,dark,6)
            box(x2,.98,z0-.713,.129,1.37,.873,'483932',1)
            for zz in [z0-.285,z0-1.13]:box(x2,.98,zz,.158,1.43,.056,'9C7650',2)
            if seed%3==1:
                for q in [-1,1]:
                    near.loop(center(x2+q*.073,.98,z0-.712),.252,.027,'A28A61',2,R=yrot(pi*.5),n=13)
def works(s,hearth):
    # Southern hydraulic power house: dark near gas holder shell and soaring brick exhausts.
    rr=random.Random(75105)
    # Surveyed lots on the skyline become large chimneyed power halls, not additional parcels.
    for x,y,w,h,z,sg,f,t,seed,d in H:
        if d!='port' or not -745<y<-471 or not 118<x<856:continue
        if 260<x<365 and -680<y<-580 or 625<x<810 and -625<y<-490:
            zz=z+rr.uniform(72.,151.)
            rad=min(w,h)*.132
            if zz>118:
                hearth.append((x,y,zz,1.9))
            for j in range(6):
                lo=z+(zz-z)*j/6;hi=z+(zz-z)*(j+1)/6;r=rad*(1.-j*.076)
                s.cyl((x,y,(lo+hi)*.5),r,hi-lo,'352B2A',8)
                s.cyl((x,y,hi-.33),r*1.055,.91,'383334',6)
            s.cyl((x,y,zz+.4),rad*.81,2.24,'3D302C',8)
            for j in [-1,1]:
                s.line((x+rad*j*.6,y+rad*.6,zz),(x+rad*j,y+rad,z),.17,'29282A',6,cheap=True)
            s.cyl((x,y,zz+1.7),rad*.8,.26,'242122',0)
        elif ((seed%5==0) and (x<340 or x>630)):
            rad=min(w,h)*.44;top=z+rr.uniform(20,37)
            s.cyl((x,y,(z+top)*.5),rad*.89,top-z,'333739',6)
            s.sphere((x,y,top),(rad*.91,rad*.91,rad*.23),'323536',6,low=True)
            for i in range(13):
                a,b=tau*i/13,tau*(i+1)/13
                u,v=x+rad*cos(a),y+rad*sin(a)
                ox,oy=x+rad*cos(b),y+rad*sin(b)
                s.line((u,v,z),(u,v,top+6.6),.24,'2B2A28',0,cheap=True)
                for up in [-1,0,1]:s.line((u,v,top+up*5.),(ox,oy,top+up*5.),.22,'2D2E30',0,cheap=True)
                s.line((u,v,top-5.),(ox,oy,top+5.),.117,'2B2B2C',0,cheap=True)
def gashouse(s,hearth):
    # The final camera clears this iron-hooped shaft, revealing the abbey across the water.
    x,y=-183.1,-143.3
    for i in range(9):
        z=23.+i*7.;rad=4.08-.192*i
        s.cyl((x,y,z),rad,7.03,'3B302D',8)
        s.cyl((x,y,z+3.37),rad+.095,.31,'2B2826',6)
    s.cyl((x,y,82.9),2.93,1.07,'48352F',8)
    s.cyl((x,y,83.44),2.58,.09,'171616',15)
    for z,rad in [(46.,3.49),(71.65,2.94)]:
        for i in range(20):
            a,b=tau*i/20,tau*(i+1)/20
            c=V([x+(rad+.73)*cos(a),y+(rad+.73)*sin(a),z]);d=V([x+(rad+.73)*cos(b),y+(rad+.73)*sin(b),z])
            s.box(c,(1.72,1.25,.16),'343331',6,zrot(a))
            s.line(c,d,.095,'262728',6)
            s.line(c,c+V([0.,0.,1.23]),.046,'332E2C',6)
            for dz in [.59,1.23]:
                s.line(c+V([0.,0.,dz]),d+V([0.,0.,dz]),.044,'302F2D',6)
            s.line(c,V([x+rad*cos(a),y+rad*sin(a),z-1.51]),.055,'332E2C',6)
    for dx in [-.38,.38]:
        s.line((x+4.48,y+dx,22),(x+3.26,y+dx,84),.071,'302F2D',6)
    for i in range(124):
        u=x+4.48-i*.00986
        s.line((u,y-.38,22+i*.5),(u,y+.38,22+i*.5),.042,'49352E',6)
    hearth.append((x,y,83.5,1.96))
def facade(s,near,hearth):
    gashouse(s,hearth)
    frontages(near);works(s,hearth)
