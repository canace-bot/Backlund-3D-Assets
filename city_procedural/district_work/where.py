from baseline import *
import bk_city as C,bk_arch as A
def map_rows(core,info):
    print(info)
    for i,L in enumerate(core):
        if not len(L):continue
        for a in L:
            x,y,z=a[:3];d=quay(x)-y
            uv=a[3:12].reshape(3,3); w,v,h=np.abs(uv).sum(axis=0)
            if 775-w*.5<x<854+w*.5 and 8.1-v*.5<d<32+v*.5 and z-h*.5<2.1 and z+h*.5>.09 and w>.45 and i==0:
                print('%6.2f %5.2f %5.2f | %5.2f %5.2f %5.2f | %d'%(x,d,z,w,v,h,a[-1]))
if __name__=='__main__':
    S=Shapes();D=Shapes();C.build(S,D);map_rows(S.freeze(),'city');map_rows(D.freeze(),'detail')

