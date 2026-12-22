"""Articulated corvids for the river and the belfry, in metres."""
from stage import *

black=plain('Iridescent black','191b21',.387,.063)
graphite=plain('Rook primaries','22252c',.541,.148)
def build_rook(number,size):
    bird=obj('Rook %02d'%number)
    bird.scale=(size,)*3
    profile=[(0,-.212),(.032,-.132),(.064,-.018),(.061,.043),(.043,.099),(.039,.122),(.042,.147),(.036,.171),(.019,.183),(0,.193)]
    body=revolve('Body',ZERO,profile,black,bird,12,(0,pi/2,0))
    for v in body.data.vertices:
        v.co.x-=.033*exp(-((v.co.z-.141)/.083)**2)
    revolve('Bill',(.167,0,.033),[(.016,0),(.016,.03),(.001,.08)],graphite,bird,8,(0,pi/2+.072,0))
    for k in range(-3,4):
        a=.112*k
        tail=mesh('Rectrix',[(0,-.014,0),(0,.014,0),(-.189,.02,.008),(-.209,0,.007),(-.189,-.02,.008)],[(0,1,2,3,4)],black,bird,p=(-.113,0,-.007))
        tail.rotation_euler=(0,-.094+.014*abs(k),a)
    arms=[]
    for side in (-1,1):
        v=[];f=[]
        for i,(y,leading,width,z) in enumerate([(0,.071,.154,0),(.074,.067,.212,.026),(.163,.096,.236,.038),(.238,.121,.217,.021),(.283,.119,.203,0)]):
            v.extend([(leading,y*side,z),(leading-.057,y*side,z+.015),(leading-width,y*side,z-.019)])
            if i:
                j=(i-1)*3
                f+=[(j,j+3,j+4,j+1),(j+1,j+4,j+5,j+2)]
        upper=mesh('Coverts',v,f,graphite,bird,p=(0,.026*side,.005),smooth=True)
        hand=mesh('Carpal joint',[(x,y*side,z) for x,y,z in [(.119,-.01,0),(.115,.074,.012),(.08,.15,.007),(-.08,.155,-.005),(-.118,.075,-.006),(-.112,-.02,-.017)]],[(0,1,2,3,4,5)],black,upper,(0,.279*side,0))
        for j,l in enumerate((.219,.264,.292,.301,.279,.255,.223,.186,.144)):
            u=j/8
            x=.104-.194*u
            end=x-.052-.039*u
            v=[(x-.034,-.006,-.007),(x+.021,.019,0),(x+.016,.44*l,.009),(end+.012,l-.031,.021),(end,l,.018),(end-.016,l-.036,.009),(x-.061,.49*l,.001)]
            mesh('Primary',[(x,y*side,z-.013*u) for x,y,z in v],[(0,1,2,6),(6,2,3,4,5)],graphite,hand)
        arms.append((upper,hand,side))
    return bird,arms

def beat(arms,f,phase,flap):
    for arm,hand,side in arms:
        a=.137+flap*.831*sin(phase)
        b=-.127+flap*(.466*sin(phase-1.367)-.37*max(0,cos(phase)))
        key(arm,'rotation_euler',(a*side,0,.059*side*flap),f)
        key(hand,'rotation_euler',(b*side,flap*.231*cos(phase),(.024+.37*max(0,cos(phase))*flap)*side),f)

