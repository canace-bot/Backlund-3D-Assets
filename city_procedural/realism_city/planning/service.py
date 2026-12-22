"""Back lanes and yard ownership, measured against both street fronts.
False-front vacant lots stay vacant. The mews remain open end-to-end, parcels connect by gates.
"""
from anatomy import *
ROWS={'west':old.WEST_Y,'port':old.SOUTH_Y,'east':old.EAST_Y}
EXTRA=[(138.,-83.,177.,-43.),(193.,-228.,227.,-204.),(-302.,375.,-255.,389.),(-120.,397.,-84.,440.),(759.,-238.,859.,-177.)]
UP=V([0.,0.,1.])
def strip(skin,C,c,m,h):
    A=[V((p[0],p[1],h)) for p in C]
    skin.face(A,c,m,UP)
def service(s,n,skin,stock):
    lines=[];keys=[];out=Counter()
    for p in stock:
        x,y,w,h,z,sg,f,kind,k,band=p.source
        L=ROWS[band]
        i=min(range(len(L)),key=lambda i:abs(L[i]-y+sg*h*.5+sg*old.hw(band,L[i])))
        if not 0<=i+sg<len(L):continue
        r0=L[i];r1=L[i+sg]
        back=y+sg*h*.5;front=y-sg*h*.5
        end=.5*(r0+r1+sg*(old.hw(band,r0)-old.hw(band,r1)))
        free=(end-back)*sg
        if free<1.07 or free>.47*abs(r1-r0):continue
        # A narrow open mews turns into a loading lane at the foundries.
        P=band=='port';W=band=='west';E=not (P or W)
        reserve=min(3.55 if P else 1.96,.48*free)
        high=end-sg*reserve
        a,b=x-.5*w,x+.5*w
        box=(a,min(back,high),b,max(back,high))
        if not old.valid(box,band) or any(old.intersects(box,g) for g in EXTRA):continue
        # Move the area as a continuous footprint on the same street warp; separate yard walls, no rails across alleys.
        lines.append(((a,front),(b,front),(b,back),(a,back),(a,high),(b,high),(a,end),(b,end)))
        keys.append(p)
    for p,B in zip(keys,remap(lines)):
        r=random.Random(p.seed+6197);W=p.kind=='west';P=p.kind=='port';rich=p.family in ('garden','villa')
        sg=p.face
        c='4B4938' if rich else '53483D' if W else '47423F' if P else '594940'
        mat=43 if rich else 44 if P else 42
        C,D,F,E,A,G,H,K=B
        strip(skin,[C,D,F,E],c,mat,.0075)
        strip(skin,[E,F,G,A],c,mat,.0075)
        strip(skin,[A,G,K,H],'594F45' if not P else '483F37',41,.005)
        ext=G-A;length=np.linalg.norm(ext)
        X=ext/max(length,.01)
        Y=sg*V((-X[1],X[0]))
        depth=min(np.dot(Y,A-E),np.dot(Y,G-F))-.36
        def xyz(v,z):return (v[0],v[1],z)
        def wall(v,u,h,c,w=.235,panel=35,sill=True):
            t=.5*(v+u);dx,dy=u-v;ll=math.hypot(dx,dy)
            if ll<.34:return
            R=zrot(atan2(dy,dx))
            s.box(xyz(t,h*.5),(ll,w,h),c,panel,R)
            if sill:n.box(xyz(t,h+.036),(ll+.061,w+.075,.11),'736251',37,R)
        if depth<.91 or length<3.41:continue
        out['courts']+=1;piers=r.choice(('6B4D3F','674439','534339','65463A'))
        head=r.uniform(1.27,1.91) if not P else r.uniform(1.491,2.372)
        # Stretch the modest screen wall up the party boundary; do not enclose both ends.
        A=A-.201*Y+.21*X;G=G-.201*Y-.21*X;ll=length-.42
        if ll<2.5:continue
        gap=min(ll*.42,4.84 if P else 2.65 if rich else r.uniform(.92,1.39))
        side=r.random()<.5;gate=r.uniform(.159,.264) if side else r.uniform(.736,.849)
        d0=max(.22,min(ll-gap-.22,ll*gate-gap*.5))
        u=A+d0*X;v=u+gap*X
        if not P or ll>10.:
            wall(A,u,head,piers);wall(v,G,head,piers)
            if depth>2.2:wall(A,.147*A+.853*(E+.19*X),head*.912,piers)
            R=zrot(atan2(X[1],X[0]))
            for b in (u,v):s.box(xyz(b,.5*head+.077),(.391,.386,head+.164),piers,35,R)
            if r.random()<.726 and not P:
                wall(u+.153*X,v-.156*X,head*.916,r.choice(PAINT),.083,34,False)
                for z in (.212,head*.801):n.box(xyz((u+v)*.5+.067*Y,z),(gap-.26,.089,.096),IRON,6,R)
        # Rear wash-house, cold frame or unloading pentice. Fit within transformed quadrilateral.
        offset=G-1.016*X if side else A+1.016*X
        dmax=min(depth-.75,5.5 if rich else 4.39 if not P else 8.76)
        along=(ll-gap-d0 if side else d0)-1.66
        width=min(along,11.46 if P else 4.353 if not rich else 6.86)
        if dmax<2.24 or width<2.21 or r.random()>(.612 if not P else .875):continue
        dd=dmax*r.uniform(.706,.951)
        cen=offset+X*((-1. if side else 1.)*width*.5)-Y*(.426+.5*dd)
        test=(E-A)@X,(F-G)@X
        if (cen-A)@X-.5*width<max(.1,test[0]*(dd+.5)/depth) or (G-cen)@X-.5*width<max(.1,-test[1]*(dd+.5)/depth):continue
        hh=r.uniform(2.019,2.552) if not P else r.uniform(3.013,4.163)
        def place(x,y,z,w,d,h,c,m=35,rot=None,local=False):
            ctr=xyz(cen+x*X+y*Y,z)
            (n if local else s).box(ctr,(w,d,h),c,m,R if rot is None else R@rot)
        R=zrot(atan2(X[1],X[0]))
        if P:
            out['work_sheds']+=1
            for x in np.linspace(-width*.477,width*.477,max(2,int(width/2.6))):
                for y in (-.454,.454):place(x,y*dd,hh*.5,.235,.235,hh+.16,IRON,6)
            for j in range(3):
                ln=width*r.uniform(.224,.377)
                place(width*(j-1)*.28,r.uniform(-.19,.19)*dd,.65,ln,dd*.442,1.31,r.choice(('654B36','544038','48392F')),34)
        else:
            out['outbuildings']+=1
            place(0,0,hh*.5,width,dd,hh,piers,35)
            place(.21*width,dd*.5,1.006,.915,.103,2.018,r.choice(PAINT),34,local=True)
            place(-.22*width,dd*.5,1.44,.743,.17,.77,'252929' if r.random()<.87 else '77512E',38,local=True)
            if not rich and r.random()<.48:place(-.357*width,-dd*.24,hh-.39,.375,.465,2.863,'644232',35)
        place(.0,0.,hh+.157,width+.477,dd+.354,.211,r.choice(SLATES),9,xrot(sg*.067))
    return out
def channels(s,n,skin):
    # Loose curb brick and run-off channels, with iron traps at intervals.
    lines=[];gs=[]
    for x,y,X,Y,band in old.W:
        ys=ROWS[band];mid=.5*(y+Y);street=min(ys,key=lambda q:abs(q-mid))
        sign=1 if mid>street else -1
        road=y if sign>0 else Y
        left=x+sign*.0;right=X
        a=np.linspace(left,right,max(2,round((right-left)/6.1)+1))
        front=road-sign*.483
        lines.extend([((a[i],road),(a[i+1],road),(a[i+1],front),(a[i],front)) for i in range(len(a)-1)])
        for j in range(len(a)-1):
            if (j+int(left))%4==2:gs.append(len(lines)-len(a)+1+j)
    Q=remap(lines)
    for row in Q:strip(skin,row,'45403A',46,.008)
    for j in gs:
        A,B,C,D=Q[j];x,y=.25*(A+B+C+D);q=zrot(atan2(*(B-A)[::-1]))
        if not (-806<x<913 and -323<y<562):continue
        n.box((x,y,.012),(.714,.359,.019),'302C27',6,q)
        for k in range(8):n.box(V((x,y,.025))+q[:,0]*(k-3.5)*.075,(.05,.319,.023),IRON,32,q)
    return len(gs)
