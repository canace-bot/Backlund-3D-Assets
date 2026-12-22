from baseline import *
from bk_quaylife import site, R, BASE
import sys
def eye(x,y,a,b,k=1.4,fl=.848):
    return walk(*site(x,y,0),site(a,b,k),t=78.35,fl=fl)
def sky(x,y,z,a,b,k,fl=.90):
    return Visit(site(x,y,z),site(a,b,k),t=78.35,fl=fl)
VIEWS=[
    ('Entry via trolley',eye(-22.9,.134,-6.5,.42,2.056)),
    ('Ledger counter',eye(-9.116,.321,-6.11,-2.71,1.76,.84)),
    ('Weighhouse',eye(3.04,.335,7.39,-3.6,1.43,.855)),
    ('Linen handoff',eye(3.899,.20,8.067,2.584,1.321,.841)),
    ('Tea window',eye(20.552,-.22,24.936,-4.884,1.464,.85)),
    ('Meal economy',eye(17.75,-1.84,21.31,-4.49,1.31,.782)),
    ('Freight spur',eye(37.323,-.297,26.,2.,1.51,.888)),
    ('Turning from the clock',eye(-15.74,.377,-6.603,-3.083,2.61,.871)),
    ('Life from river',sky(14,47,25,5,-2,1,.802)),
    ('South quay plan',sky(8,18,42,8,-2,0,.843))]
VIEWS += [
    ('Counter front | receipts',eye(-5.69,-.351,-6.70,-3.39,1.418,.882)),
    ('Shift bell | ledger',eye(-4.20,.85,-6.2,-3.22,1.99,.856)),
    ('Nine ounces',eye(9.91,-1.12,7.06,-3.73,1.353,.85)),
    ('Iron wheels | fresh linen',eye(5.383,.111,7.59,2.414,1.148,.851)),
    ('Meal token | copper urn',eye(27.991,-1.669,24.621,-4.91,1.558,.937)),
    ('Cups and conversation',eye(21.45,-.962,19.554,-4.211,1.198,.88)),
    ('Chimneys beyond the track',eye(42.665,-.461,27.33,.333,1.972,.754)),
    ('Working day | quay',sky(-11.4,16.602,16.93,6.031,-4.41,1.23,.78))]
VIEWS += [
    ('Shift bell | hands to ledger',eye(-3.974,.999,-6.78,-3.36,2.548,.755)),
    ('Cupper | tray and kettle',eye(28.694,-.14,24.494,-4.42,1.459,.909)),
    ('Working waterline',sky(30.63,36.79,15.84,7.043,-3.36,1.519,.759)),
    ('Along the line',eye(32.09,.391,8.381,.788,1.646,.932))]
if __name__=='__main__':
    name='shift_'+(sys.argv[1] if len(sys.argv)>1 else 'a')
    vv=VIEWS if not sys.argv[2:] else [VIEWS[int(i)] for i in sys.argv[2:]]
    survey_proof(name,vv,n=int(os.getenv('DW_SIZE',960)),cols=2,modules=['bk_arch','bk_transit','bk_fx','bk_quaylife'])

