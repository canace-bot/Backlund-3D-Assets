"""Cast wheel centres, flanges and journal caps on the original rail vehicle."""
from stage import *
from minsk import metal
oxblood=metal('Cast iron · oxblood','74291b',.367,.44)
fire=plain('Dust in grease','1a1815',.58,.34)
machined=plain('Cut steel','aeaba2',.209,.927)
lining=metal('Hand-lined red','b85432',.327,.46)

def driver_casting(parent,side,m,steel,brass,iron):
    yaw=(pi/2*side,0,0)
    def rim(profile,mat):
        return revolve('Tyre',(0,0,0),[(r,-z) for r,z in profile],mat,parent,112,yaw)
    rim([(.719,-.067),(.792,-.067),(.797,.058),(.781,.076),(.734,.076),(.708,.052),(.71,-.053),(.719,-.067)],oxblood)
    rim([(.775,.049),(.775,.072),(.786,.075),(.833,.075),(.841,.067),(.841,-.044),(.861,-.058),(.868,-.064),(.868,-.079),(.852,-.087),(.785,-.08),(.781,.037)],m[22])
    rim([(.842,-.034),(.842,.061),(.841,.073),(.828,.0765)],machined)
    rim([(.762,.074),(.762,.078),(.755,.078),(.754,.074)],lining)
    rim([(.148,-.077),(.174,-.062),(.188,.065),(.169,.092),(.119,.101),(.107,.109),(.072,.109)],oxblood)
    rim([(.089,.111),(.041,.111),(.036,.129),(.012,.129),(.0,.12)],steel)
    rim([(.044,.128),(.041,.136),(.031,.136),(.029,.127)],brass)
    for i in range(16):
        a=i*pi/8
        v=[]
        for h,w,d in [(.108,.079,.078),(.201,.046,.069),(.272,.041,.064),(.611,.029,.049),(.678,.036,.049),(.743,.073,.052)]:
            v.extend([(x*cos(a)+h*sin(a),y*side,h*cos(a)-x*sin(a)) for x,y in [(-w,-d),(w,-d),(w,d),(-w,d)]])
        f=[(k+q,k+(q+1)%4,k+(q+1)%4+4,k+q+4) for k in range(0,20,4) for q in range(4)]
        spoke=mesh('Spoke',v,f,oxblood,parent)
        bevel(spoke,.012,3)
        cylinder('Nut',(.151*sin(a),side*.094,.151*cos(a)),.012,.014,iron,parent,6,yaw)
    v=[]
    for a in np.linspace(pi-.903,pi+.903,34):
        r=.748-.27*(1-((a-pi)/.903)**2)
        for rr,y in [(r,-.076),(r,.076),(.763,.076),(.763,-.076)]:
            v.append((rr*sin(a),y,rr*cos(a)))
    f=[(k+q,k+(q+1)%4,k+(q+1)%4+4,k+q+4) for k in range(0,len(v)-4,4) for q in range(4)]
    bevel(mesh('Counterweight',v,f,oxblood,parent),.006)
    for a in np.linspace(pi-.702,pi+.702,7):
        cylinder('Stud',(.641*sin(a),side*.077,.641*cos(a)),.019,.019,iron,parent,8,yaw)
    for r,z,h,mat in [(.125,.087,.075,oxblood),(.112,.132,.039,fire),(.101,.16,.061,steel)]:
        cylinder('Crank',(.0,side*z,.305),r,h,mat,parent,32,yaw)

def rods(units,s,m,steel,brass,iron):
    for j,(o,length) in enumerate(zip(units,[3.6,2.41,1.275])):
        r=(.118,.114,.08)[j]
        ends=[-.5*length,.5*length]
        if j==0:ends.insert(1,0)
        for a,b in zip(ends,ends[1:]):
            d=b-a
            x=(a+b)*.5
            box('Oil channel',(x,s*r*.505,0),(d-.31,.004,r*.68),fire,.0018,o)
            box('Forging',(x,s*r*.537,0),(d-.365,.012,r*.518),m[22],.0045,o)
            for z in [-.537,.537]:
                box('Edge',(x,s*r*.497,z*r),(d-.227,.022,.019),machined,.005,o)
        rot=(s*pi/2,0,0)
        for i,x in enumerate(ends):
            if j==0 and i==1:
                cylinder('Centre',(x,.0,0),.119,.151,iron,o,48,rot)
                cylinder('Pin',(x,s*.079,0),.076,.151,steel,o,48,rot)
                continue
            for rad,off,h,mat,n in [(1.03,.581,.115,steel,56),(.851,.653,.07,fire,48),(.74,.702,.094,brass,44),(.693,.776,.088,m[22],52),(.479,.89,.237,steel,6),(.273,1.01,.068,fire,20),(.19,1.056,.115,brass,20)]:
                cylinder('Journal',(x,s*r*off,0),rad*r,h*r,mat,o,n,rot)
            cylinder('Grease cup',(x,0,r*1.27),r*.254,r*.359,brass,o,8)
            cylinder('Cap',(x,0,r*1.47),r*.296,r*.087,steel,o,24)

