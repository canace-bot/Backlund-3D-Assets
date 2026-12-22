from cinema import *
import bk_wharf_r as q
from bk_quaylife import site
from doppel import cameras
def notes():
    t=78.418
    x,v=q.deck(t);p=q.station(x,.0,1.306)
    slope=q.Bay(None,None,791.,48.)
    return [('river context',cameras()[7][1]), ('a little higher',Visit((712.,-104.,49.),(800.,-203.,9.),77.31,.93)),
       ('pier',Cam(78.21)),('lifting',Cam(80.47)),
       ('behind the clock',Visit(q.station(x+5.286,3.958,1.685),p,t,.814)),('rails',Visit(q.station(x-5.972,-2.953,1.677),p,t,.846)),
       ('to the ramp',Visit(slope.p(-.461,16.29,1.691),slope.p(1.951,6.41,2.511),t,.85)),
       ('from the landing',Visit(slope.p(2.656,7.61,2.438),q.station(1.,2.,1.46),t,.81)),
       ('under the clerestory',Visit((720.,-115.,31.12),(705.,-190.,4.08),t,.87)),
       ('off the lighter',Visit((842.,-152.,3.64),(805.,-193.,1.86),t,.808))]
if __name__=='__main__':
    proof(sys.argv[1],notes(),int(sys.argv[2]) if len(sys.argv)>2 else 928)
