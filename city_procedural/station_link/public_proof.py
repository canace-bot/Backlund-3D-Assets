"""Still-only inspector; all eyes at standing height over the current surface."""
from bk_station_link import *
from visits import walk,survey_proof
def angle(label,p,aim,f):
    return (label,walk(*p,aim,t=9.19,fl=f,id=3))
VIEWS=[
 angle('From the south road',(208.319,-204.332,0),(206.905,-217.472,2.517),.899),
 angle('Hired wheels',(207.685,-217.966,GRADE),(202.468,-215.644,1.556),.866),
 angle('The porter and the clerk',(198.16,-217.816,GRADE),(204.689,-219.648,1.605),.809),
 angle('Head of the rank',(207.829,-212.318,0),(202.846,-215.683,1.648),.843),
 angle('Changing a fare',(204.748,-217.087,GRADE),(205.536,-220.955,1.724),.946),
 angle('Back toward the hall',(200.734,-217.819,GRADE),(187.855,-236.579,4.516),.762)]
if __name__=='__main__':
    import studio
    stg=studio.Stage(656,369)
    assert any(m.__name__=='bk_station_link' for m in stg.modules)
    survey_proof('stationLink'+sys.argv[1],[VIEWS[int(i)] for i in sys.argv[2:]],n=656,cols=2,st=stg)

