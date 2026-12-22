"""Matched-lens comparisons in separate processes. No old shots inserted."""
from cinema import *
import argparse
def cameras():
    return [
        ('merchant',walk(129.,391.51,0.,(104.,395.6,3.16),49.2,.886)),
        ('upper street',walk(115.72,393.15,0.,(123.4,397.612,1.731),49.2,.886)),
        ('clerk',walk(104.77,392.566,.0,(95.32,399.4,3.061),49.2,.956)),
        ('door',walk(116.843,391.266,.0,(124.91,384.23,3.712),49.2,.91)),
        ('eaves',Visit((101.32,391.21,14.38),(155.365,398.34,8.89),49.2,.986)),
        ('court',Visit((93.64,295.28,95.386),(123.433,422.,6.073),49.2,1.087)),
        ('water and haze',Visit((89.,-259.,301.),(-175.,335.,.0),116.,1.01)),
        ('industrial bank',Visit((773.,-503.,189.),(447.,-175.,6.),78.43,.938)),
        ('shore',Visit((534.,-116.,26.),(737.,-157.,11.),79.,.988)),
        ('sky',Cam(6.92/10*8)),
        ('roadlights',Cam(28.351)),
        ('street corner',walk(127.138,392.683,.0,(118.89,400.412,4.229),49.2,.861)),
        ('bridge axis',Visit((184.,-27.,37.),(24.,65.,13.),72.74,.94)),
        ('hinterland',Visit((278.,-711.,222.),(689.,-367.,23.),78.2,.985))]
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('label');p.add_argument('ids',nargs='+',type=int);p.add_argument('--w',type=int,default=896);p.add_argument('--old',action='store_true')
    a=p.parse_args()
    out=PROJECT/'review'/'proofs'
    if a.old:st=Stage(a.w,a.w*9//16,modules=SECTORS,quality=int(a.w>=2400))
    else:st=World(a.w,a.w*9//16,quality=int(a.w>=2400))
    cams=cameras()
    proof(a.label,[(str(i)+' '+cams[i][0],cams[i][1]) for i in a.ids],a.w,st=st,folder=out)
    print('saved',a.label,flush=True)

