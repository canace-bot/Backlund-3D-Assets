"""Linked household goods study, not narrative footage."""
from visits import *
import bk_eastyard as e
from bk_quaylife import site
def samples():
    return [('01 | rinsing under lean-to',e.steps()[4][1]),('02 | creasing and packing',e.steps()[5][1]),('03 | quay trolley and tally',walk(*site(5.383,.111,0),site(7.59,2.414,1.148),t=78.35,fl=.851)),('04 | tradesmen at side gate',walk(-362.01,336.68,.098,(-361.81,340.31,1.39))),('05 | the glazed salon',walk(-412.78,339.946,1.445,(-413.66,346.2,2.89))),('06 | the selvedge under the teapot',walk(-412.9,344.54,1.445,(-413.62,345.7,2.5)))]
if __name__=='__main__':
    st=survey_proof('yard4', e.steps(), n=752)
    survey_proof('thread',samples(),n=752,st=st)

