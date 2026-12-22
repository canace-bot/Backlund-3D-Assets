"""Joinery by tenancy type. The street wall at intermediate range is structural, not a flat lit decal."""
from anatomy import *
def facade(a):
    w,z,d,g,step,r=a.w,a.z,a.d,a.g,a.floor,a.r
    coal=a.coal;rich=a.rich;rent=a.rent;first=a.first
    pc=a.part;b=a.block;line=a.rod
    # Partition into real masonry piers, sill panels and lintels; glass lies behind the exterior plane.
    def wall(x,u0,u1,z0,z1):
        b(x,.123,.5*(z0+z1),u1-u0,.288,z1-z0,a.leaf,a.mat)
    def sash(x,m,h,hh,i,j):
        room=(i+a.k%2)//2
        trace=random.Random((a.k+119)*71+room*181+223*j)
        pane=trace.choice(('675337','996341','845935','C79559','856546')) if trace.random()<( .473 if rich else .306) else None
        paint=a.paint if not rich else a.tint
        awning=first and j==0 and (i+a.k)%3==0
        # Deep timber box behind the reveal. In the near tier, two individually raised sash frames.
        b(x,.199,h,m+.112,.112,hh+.16,paint,34)
        b(x,.136,h,m-.136,.018,hh-.124,pane or '263137',4 if pane else 38)
        b(x,.087,h,.051,.063,hh,paint,34)
        b(x,.089,h+.06,m,.081,.071,paint,34)
        if a.sooty or rich:
            b(x,-.092,h+hh*.5+.126,m+.494,.209,.19,a.tint,37)
        b(x,-.071,h-hh*.5-.083,m+.38,.406,.143,a.tint,37)
        pc(x,-.12,h-hh*.5-.191,m+.268,.286,.061,'473D36',35.1)
        for v in (-1,1):
            pc(x+m*.467*v,.091,h,.082,.068,hh+.06,paint,34)
            pc(x,.099,h+hh*.477*v,m,.071,.073,paint,34)
            if first or rich:
                pc(x,.074,h+hh*.233*v,m-.068,.038,.034,paint,34)
                pc(x+m*.211*v,.087,h,.025,.035,hh-.065,paint,34)
            if rich and (i+a.k)%3==0:
                pc(x+.5*v*(m+.214),-.091,h,.184,.174,hh+.142,a.tint,37)
                pc(x+.5*v*(m+.215),-.108,h+hh*.5,.287,.251,.172,a.tint,37)
        if pane and (a.k*3+i+j)%3:
            if a.first:
                # Imperfect curtains leave a slit of light; half open shutters mask adjoining flats differently.
                for side in (-1,1):
                    ww=m*r.uniform(.111,.293)
                    pc(x+side*(m*.427-ww*.5),.099,h,ww,.031,hh-.148,r.choice(('644D37','563830','8B7459')),31)
                    for q in range(3):pc(x+side*(m*.427-ww*(q+.5)/3),.078,h,.029,.021,hh-.192,'493630',31)
            length=r.uniform(.173,.716)*hh
            pc(x,.117,h+hh*.5-length*.5,m-.077,.009,length,r.choice(('655444','7D674E','594234')),31)
            pc(x,.109,h+hh*.5-length,m-.089,.019,.026,BRONZE,39)
        if first and j==0 and rent:
            # Split stained shutters, filled by louvres rather than paint marks.
            if i%2==0 and m<.60*a.bay:
                for q in (-1.,1.):
                    sx=x+q*(m*.5+.237);sxw=min(.408,a.bay*.5-m*.5-.084)
                    if sxw>.194:
                        pc(sx,-.085,h,sxw,.086,hh,paint,34)
                        for v in range(11):pc(sx,-.139,h+hh*((.5+v)/11-.5),sxw-.066,.057,.067,paint,34,xrot(-.37))
        if first and a.sooty and (j*31+i*7+a.k)%8==1:
            # Unmatching repairs, driven by the age of the individual opening.
            pc(x,-.059,h-.117,m+.17,.085,.167,'77543B',34,yrot(.075))
            pc(x,-.073,h+.179,m+.09,.084,.098,'685B47',34,yrot(-.184))
        if j>0 and not a.industrial and not a.sooty and (i+j+a.k)%6==1:
            pc(x,-.216,h-hh*.5-.054,m+.676,.712,.145,a.tint,37)
            pc(x,-.507,h-hh*.5+.65,m+.561,.046,.052,IRON,6)
            for u in np.arange(x-m*.5-.17,x+m*.5+.24,.171):pc(u,-.506,h-hh*.5+.302,.027,.032,.677,IRON,6)
    def entry(x,ww,hh):
        door=r.choice(PAINT)
        top=hh+g;b(x,.077,g+hh*.5,ww+.065,.108,hh,door,34)
        for j in (-1,1):
            b(x+j*(ww*.5+.106),-.082,g+hh*.5,.191,.257,hh+.103,a.tint,37)
            pc(x+j*.233*ww,.016,g+.74*hh,.392*ww,.039,.314*hh,SHADOW,34)
            pc(x+j*.233*ww,.007,g+.269*hh,.392*ww,.044,.369*hh,'4C392A',34)
            if first:
                for zb in (.264,.677):
                    pc(x+j*.233*ww,-.021,g+zb*hh,.324*ww,.036,.264*hh,door,34)
        b(x,-.073,top+.112,ww+.689,.418,.264,a.tint,37)
        pc(x,-.044,g+hh*.52,.429,.058,.104,BRONZE,39)
        pc(x,-.078,g+hh*.525,.334,.023,.036,SHADOW,6)
        a.n.sphere(a.p(x+ww*.352,-.108,g+1.176),.056,BRONZE,39,low=True)
        pc(x,-.125,g+.049,ww+.35,.39,.098,'8F8170',37)
        if not coal:
            count=max(1,int(math.ceil(max(.01,g-.15)/.175)))
            for k in range(count):
                hi=lerp(.134,g,(k+1)/count)
                pc(x,-.237-(count-k-.5)*.304,hi*.5,ww+.536,.321,hi,'827768',37)
            if count>=3:
                for v in (-1,1):
                    xx=x+v*(ww*.5+.197);v1=-.193-count*.304
                    line((xx,-.193,g+.894),(xx,v1,1.101),.024)
                    for u in (0.,.5,1.):
                        yy=lerp(v1,-.193,u);hi=lerp(1.101,g+.894,u)
                        line((xx,yy,hi),(xx,yy,hi-.936),.024)
        if first and not coal:
            l1=g+1.936
            pc(x-ww*.5-.119,-.298,l1,.118,.271,.37,IRON,6)
            a.tube(x-ww*.5-.119,-.4,l1,.096,.294,'D9A756' if a.k%2 else '86572A',4,near=True)
            for sign in (-1,1):a.tube(x-ww*.5-.119,-.4,l1+.156*sign,.132,.047,BRONZE,39,near=True)
    if a.dense:
        for j in range(a.f):
            zz=g+j*step
            e=zz+step
            if coal and j==0:
                b(.0,.133,zz+step*.5,w,.294,step,a.leaf,35);continue
            m=a.bay*(.515 if a.stone else .428)
            m=clamp(m,.914,1.971)
            for i in range(a.nc):
                x=a.bay*(i+.5)-w*.5
                door=j==0 and i==a.front
                ww=clamp(m*.886,1.13,1.784) if door else m
                hh=min(step-.38,2.739 if a.rich else 2.482) if door else min(step*.58,2.678)
                center=zz+hh*.5 if door else zz+.54*step
                leg=.5*(a.bay-ww)
                for v in (-1.,1.):wall(x+v*(ww+leg)*.5,-leg*.5,leg*.5,zz,e)
                if not door:wall(x,-ww*.5,ww*.5,zz,center-hh*.5)
                wall(x,-ww*.5,ww*.5,center+hh*.5,e)
                if door:entry(x,ww,hh)
                else:sash(x,ww,center,hh,i,j)
            if j>0 and (rich or j==1):
                b(0.,-.092,zz+.041,w+.111,.256,.119,a.tint,37)
        if a.q.family=='sharing' and not coal and a.d>5.:
            for j in range(1,min(a.f,3)):
                top=g+j*step
                b(.0,-.55,top,w*.712,1.017,.166,'4E4033',33)
                b(.0,-1.013,top+.946,w*.717,.064,.073,IRON,6)
                b(.0,-1.013,top+.377,w*.717,.051,.037,IRON,6)
                for x in np.arange(-w*.351,w*.356,.321):pc(x,-1.013,top+.536,.029,.028,.893,IRON,6)
                for x in np.arange(-w*.346,w*.356,2.28):line((x,-.04,top-.92),(x,-.921,top-.117),.045,IRON,6)
        if first and a.q.family in ('sharing','workshop','loft'):
            # Honeycomb braces under the iron drains, localized replacement lintels.
            for u in np.arange(-w*.453,w*.481,.596):
                pc(u,-.109,z-.383,.183,.376,.349,'685249',35.1)
            for v in (-1.,1.):
                for k in range(5):
                    pc(v*(w*.499-.145),-.037,.312+k*.313,.352,.14,.226,SOOT,35.1)
    else:
        entryx=(a.front+.5)*a.bay-w*.5
        wdoor=min(3.64 if a.industrial else 1.845,a.bay*.859)
        hdoor=min(step*.808,3.646 if a.industrial else 2.817)
        b(entryx,-.079,g+hdoor*.5,wdoor,.226,hdoor,a.paint,34)
        pc(entryx,-.181,g+hdoor+.085,wdoor+.52,.358,.215,a.tint,37)
        if a.medium:
            for sg in (-1,1):pc(entryx+sg*(wdoor*.5+.08),-.081,g+hdoor*.5,.147,.362,hdoor+.082,a.tint,37)
            if r.random()<.532:
                b(.093,-.477,g+hdoor+.46,w*.452,1.296,.154,a.paint,31,xrot(.18))
            pc(entryx,-.204,g+hdoor*.773,wdoor*.711,.071,hdoor*.212,'84663A' if a.k%3 else SHADOW,4 if a.k%3 else 12)
        if a.industrial:
            for x in np.arange(-w*.499,w*.51,clamp(w*.25,3.627,9.86)):
                b(x,-.058,z*.494,.334,.492,z*.994,'4F3830',35)
            if a.k%2:
                b(.0,-.683,g+step-.181,w*.833,1.776,.163,IRON,6,xrot(.141))
        if a.rich:
            b(.0,-.129,g+step,w+.091,.414,.195,a.tint,37)
            b(w*.318,-.116,z*.513,.379,.451,z*.937,a.tint,37)
    # Gutters follow a shallow fall toward ONE rainhead, with staggered iron clamps.
    if a.medium:
        x=.45*w if a.k%2 else -.45*w
        line((x,-.226,z-.199),(x,-.322,1.071),.079,ZINC,32)
        line((x,-.322,1.071),(x,-.516,.877),.079,ZINC,32)
        line((x,-.516,.877),(x,-.522,.333),.079,ZINC,32)
        line((x,-.522,.333),(x,-.709,.235),.083,ZINC,32)
        line((-w*.498,-.237,z-.177),(w*.499,-.237,z-.22),.107,ZINC,32)
        for h in np.arange(1.24,z-.42,2.154):a.tube(x,-.303+.079*h/z,h,.118,.079,'635341',32,near=True)
        pc(x,-.244,z-.251,.334,.344,.233,IRON,6)
        if a.industrial and a.q.family!='tide':
            pc(.0,-.204,1.75,w*.652,.117,.089,IRON,6)
    if a.q.front_gap>1.4:
        left=a.q.front_gap
        width=a.bay*(1. if rich else .58)
        entry=(a.front+.5)*a.bay-w*.5
        green=a.rich or a.rent
        b(.0,-left*.5,.068,w-.155,left,.136,'484D39' if green else '575046',10 if green else 19)
        if green:
            b(entry,-left*.5,.079,width,left,.161,'796C5E',24)
            fence=a.rich or a.rent
            if fence:
                for a1,b1 in [(-w*.494,entry-width*.59),(entry+width*.59,w*.494)]:
                    if b1-a1<.312:continue
                    b(.5*(a1+b1),-left+.205,.242,b1-a1,.235,.484,'695449',35)
                    pc(.5*(a1+b1),-left+.205,.518,b1-a1+.078,.317,.1,a.tint,37)
                    pc(.5*(a1+b1),-left+.205,1.092,b1-a1,.041,.048,IRON,6)
                    for x in np.arange(a1,b1,.214 if first else .49):pc(x,-left+.205,.822,.027,.027,.607,IRON,6)
                    if first and b1-a1>1.7:
                        for k in np.arange(a1+.51,b1-.32,.653):
                            a.n.sphere(a.p(k,-left+1.044,.509),(.53,.54,.36+r.random()*.4),r.choice(('354132','48513B','414732')),10,low=True)

