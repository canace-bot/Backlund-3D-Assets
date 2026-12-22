from pathlib import Path
import sys
F=Path(__file__).resolve().parent;sys.path.insert(0,str(F.parent))
from cinema import *
import bk_hall_r as m
family=m.walks()['family-dining'];staff=m.walks()['staff-dining']
steps=[]
for kind,route,stops in [
 ('Family',family,[(0,(0.,.376,7.818)),(7,(0.,.176,5.121)),(12,(0.,1.67,3.952)),(19,(0.,1.91,3.629)),
                 (21,(.04,5.14,3.61)),(23,(7.571,4.597,3.41)),(24,(8.34,4.78,2.718)),(-1,(8.849,5.126,2.427))]),
 ('Trades',staff,[(0,(41.02,-1.617,3.256)),(8,(41.02,-1.417,2.877)),(12,(41.01,4.29,2.231)),(14,(40.18,6.517,1.989)),
               (15,(32.843,6.52,2.085)),(17,(25.781,6.57,2.991)),(22,(18.803,6.476,2.946)),(26,(18.656,12.731,3.881)),
               (27,(12.39,11.669,3.296)),(28,(12.811,6.218,3.226)),(29,(10.963,5.771,3.156)),(-1,(8.849,5.126,2.427))])]:
    for k,p in stops:
        steps.append((f'{kind} {k if k>=0 else len(route)+k}',walk(*route[k],V(p)+m.WORLD,fl=.886)))
proof('arrival',steps,n=704,cols=4,folder=F,modules=['bk_hall_r','bk_minsk_r','bk_arch','bk_sodela','bk_parishes'])
