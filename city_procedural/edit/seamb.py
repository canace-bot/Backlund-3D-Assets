"""Contiguous lanes, upper and lower. Diagnostic stills only."""
from visits import *
from social import matched
from seam import choices
from bk_quaylife import site as q
import bk_station as st
import bk_transfer as f
def more():
    def ey(x,y,z,tx,ty,tz,t=49.2,fl=.886):return walk(x,y,z,(tx,ty,tz),t,fl)
    return [('01 / East road',ey(129.,391.51,0.,104.,395.6,3.16)),
            ('02 / East crossing',ey(119.6,391.5,0.,124.,398.41,1.74)),
            ('03 / Coal doorway',ey(115.72,393.15,0.,123.4,397.612,1.731)),
            ('04 / From terrace',ey(95.5,392.,0.,118.,396.51,2.594)),
            ('05 / Crossing',ey(114.2,391.,0.,106.12,397.44,4.074)),
            ('06 / From rooming houses',ey(125.7,391.912,0.,107.213,396.14,5.24)),
            ('07 / Steps and boat',ey(155.83,35.64,f.LOW,155.872,54.23,1.788,72.2,.859)),
            ('08 / River approach',Visit((176.21,22.98,7.99),(149.86,49.43,1.537),72.2,.813)),
            ('09 / Postal toll clock',ey(154.854,58.93,f.HIGH,147.056,65.257,2.166,72.2,.858)),
            ('10 / Quay',walk(*q(32.09,.391,0),q(8.381,.788,1.646),t=78.35,fl=.932)),
            ('11 / Station coach',walk(*st.site(222.741,10.591,st.Z),st.site(207.16,6.614,13.374),t=9.19,fl=.847,id=3)),
            ('12 / Street in use',ey(-192.68,441.63,.073,-207.746,435.474,3.511,27.38,.88))]
if __name__=='__main__':survey_proof('seamB',more(),n=640,cols=3)

