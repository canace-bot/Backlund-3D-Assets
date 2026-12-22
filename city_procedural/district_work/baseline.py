import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'edit'))
from visits import *
t=78.35
def w(x,d,a,b,h=1.55,fl=.86):return walk(x,float(quay(x))-d,0,(a,float(quay(a))-b,h),t=t,fl=fl)
def air(x,d,h,a,b,k=0,fl=.82):return Visit((x,float(quay(x))-d,h),(a,float(quay(a))-b,k),t=t,fl=fl)
if __name__=='__main__':
    cameras=[('Top plan',air(815,19,57,815,10,0,.91)),('Look along quay',w(778,12,808,12,3)),('Yard',w(805,22,835,24,3)),('Back',w(854,14,806,16,4)),('South bank',w(830,9,831,30,4)),('Gate approach',air(820,-25,24,838,28,3))]
    survey_proof("shift_base",cameras,n=768,cols=2,modules=['bk_arch','bk_transit','bk_fx'])
