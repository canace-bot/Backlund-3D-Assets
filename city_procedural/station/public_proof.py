from bk_station import *
from visits import walk,survey_proof
def see(label,p,q,fl=.901,t=9.19):
    return (label,walk(*site(*p),site(*q),t=t,fl=fl,id=3))
VIEWS=[
    see('A  Arrival from the port street',(186,44.117,.14),(188,19.5,5.016),.877),
    see('B  Public clock & entry',(184.339,35.4,.14),(186,22.76,4.885),.829),
    see('C  Booking window',(185.992,20.92,.14),(186.024,16.11,1.942),.843),
    see('D  Steps to the platform',(188.631,19.55,.14),(199.415,19.55,5.936),.819),
    see('E  Open ticket channel',(220.03,20.74,Z),(219.913,6.55,13.04),.824),
    see('F  Lamps, luggage and coach',(222.741,10.591,Z),(207.16,6.614,13.374),.847),
    see('G  Steam at the head',(382.111,6.614,Z),(375.514,2.561,12.746),.852,8.988),
    see('H  Tail lantern',(89.997,12.656,Z),(95.258,3.326,12.475),.923),
    see('I  Long canopy',(318.221,6.061,Z),(335.54,7.876,12.98),.816),
    see('J  Forecourt economy',(218.29,33.46,0),(203.85,15.821,5.719),.819),
    see('K  Purchase at the wicket',(185.817,18.852,.14),(184.35,16.09,1.792),1.216),
    see('L  Beside a carriage',(220.02,6.867,Z),(214.389,3.92,13.087),.867),
    see('M  Base of the clock',(186,24.473,.14),(186.317,16.128,2.994),.91),
    see('N  Approaching the engine',(382.256,7.441,Z),(373.611,2.7,12.62),.863)]
if __name__=='__main__':
    title='station'+sys.argv[1];ids=[int(i) for i in sys.argv[2:]]
    survey_proof(title,[VIEWS[i] for i in ids] if ids else VIEWS,n=896,cols=2)

