import os
"""Branch-local city assembly, with preserved hero modules. No writes to old scene."""
from anatomy import *
from ground import pave,ports
import bk_city as base
import importlib.util
def mount():
    if getattr(base,'draft',False):return
    begin=time.time()
    core,detail=Shapes(),Shapes();raw=Skin()
    stock=plan(importlib.util.find_spec('bk_shared_r') is not None or os.getenv('BK_SHARED_PREVIEW')=='1')
    base.HEARTH.clear();base.SHELL.clear()
    base.CITY_LIGHTS=pave(core,detail,raw);ports(core,detail,base.HEARTH)
    from service import service,channels
    print("Back courts",service(core,detail,raw,stock),channels(core,detail,raw),"mains",flush=True)
    for lot in stock:
        Factory(core,detail,raw,lot,base.HEARTH).build()
    base.core=core.freeze();base.detail=detail.freeze()
    base.raw=np.concatenate([base.city_mesh(),raw.packed()])
    base.SHELL.append('independent inherited stage')
    base.draft=True
    print('New city',len(stock),'lots',sum(map(len,base.core)),sum(map(len,base.detail)),'triangles',len(base.raw)//3,'assembly',round(time.time()-begin,2),'s',flush=True)

