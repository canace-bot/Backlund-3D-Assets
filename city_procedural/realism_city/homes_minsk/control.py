"""Controlled comparison: retain exactly the A/B parcel district for C using process-local geometry.
No edits outside this folder. Material shaders still come from the lead's active branch.
"""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import cinema
def supply_previous():
    base=cinema.base
    if not hasattr(base,'raw'):
        a,b=cinema.Shapes(),cinema.Shapes();base.build(a,b)
        base.core=a.freeze();base.detail=b.freeze();base.raw=base.city_mesh()
cinema.supply=supply_previous
import survey
