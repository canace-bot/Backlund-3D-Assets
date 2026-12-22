"""Extract the original, metre-scale pieces without calling the old OpenGL renderer."""
from pathlib import Path
import sys
import numpy as np
here = Path(__file__).resolve().parents[1]
root = here.parent / "Backlund_20261213"
sys.path[:0] = [str(root/"transport"), str(root/"realism_city"/"homes_minsk"),
                str(here.parent/"astra随意展示建模视频"/"temp"/"pkg")]
import bk_transit as tr
import bk_minsk_r as street

def save(name, shapes, raw):
    data = {str(i): group for i, group in enumerate(shapes) if len(group)}
    print(name, [len(x) for x in shapes], len(raw)//3)
    np.savez_compressed(here/"assets"/(name+".npz"), **data, raw=raw)

for name, part in (("packet",tr.packet(1)), ("funnel",tr.funnel(1)),
        ("paddle",tr.paddle(1)), ("mast",tr.mast(1)), ("loco",tr.locomotive(0,2)),
        ("tender",tr.stock(0,1,True)), ("coach",tr.stock(0,1,False)),
        ("driver",tr.railwheel(.841,2,True)), ("idler",tr.railwheel(.50,2)),
        ("carwheel",tr.railwheel(.456,2)), ("coupling",tr.rod(3.6,.118,tr.STEEL)),
        ("piston",tr.rod(2.41,.114,'a29d92')), ("cross",tr.rod(1.275,.08,'aca48d'))):
    save(name, part.freeze(), part.bake()[1])

for name, build in (("minsk",street.mainhouse), ("balustrade",street.front),
                    ("room",street.study), ("hall",street.stairtrim)):
    s,m=street.Shapes(),street.Mesh()
    build(s,m)
    save(name,s.freeze(),m.pack())


sys.path[:0]=[str(root/'architecture'),str(root/'station')]
import bk_sodela as high
import bk_station as station
for name,build in [('belfry',high.bell_tower),('chancellery',high.chancellery)]:
    s,m=high.Shapes(),high.Mesh()
    build(s,m)
    save(name,s.freeze(),m.pack())
hood=station.Works()
hood.canopy()
save('canopy',hood.freeze(),hood.bake()[1])

