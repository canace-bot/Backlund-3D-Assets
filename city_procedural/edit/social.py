"""One eye level, one lens and one physical coordinate system for three ways of living."""
from visits import *
import bk_cherwood as h
import bk_eastyard as e
def matched():
    return [
    ('01  QUEEN  |  invitation gate',walk(-408.6,309.5,.0,(-401.61,319.5,3.21))),
    ('02  MINSK  |  rented terrace',walk(-201.6,397.11,.0,(-194.61,407.11,3.21))),
    ('03  EAST  |  shared passage',e.steps()[0][1]),
    ('private drawing room  /  raised terrace',walk(-412.78,339.946,1.445,(-413.66,346.2,2.89))),
    ('bay window  /  street to desk',h.path15()[3][1]),
    ('one room  /  stove and pallet',e.steps()[6][1]),
    ('service door  /  tradesmen only',walk(-362.01,336.68,.098,(-361.51,340.31,1.83))),
    ('ledger  /  view to street',h.path15()[4][1]),
    ('steam and linen  /  shared yard',e.steps()[4][1])]
if __name__=='__main__':
    stage=survey_proof('households',matched(),n=1120,cols=3)
    # Camera pole check, matched normalized front projection and one continuous city.
    print('Eye heights',[(round(x.eye[2],3),x.fl) for _,x in matched()])
    survey_proof('roofline',[
        ('Western quarter  |  terraced palace and service court',Visit((-394,147,141),(-324,351,39),27.38,1.0)),
        ('Minsk  |  garden, cinder lane, shared chimney stacks',Visit((-167,382,65),(-194,437,3.5),27.38,1.0)),
        ('East  |  front market to rear yard',Visit((120,246,49),(151,294,7),49.35,1.0)),
        ('two banks  |  continuous world',Visit((89,-259,301),(-175,335,0),116.,1.01))],n=1024,cols=2,st=stage)

