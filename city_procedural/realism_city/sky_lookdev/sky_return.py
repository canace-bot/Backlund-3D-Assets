"""Standalone framing candidate, no application on import and no file I/O.
For review only: c = compose(cut.camera_at(f), f). Same timeline and model clocks.
"""
import numpy as np
from copy import copy
def _unit(v):
    return v/max(1.e-12,np.linalg.norm(v))
def compose(c,frame):
    if not (4392<=frame<4656 and c.id==16):return c
    u=(frame-4392)/264.
    b=copy(c)
    # Preserve initial shot-match, world target, yaw path and roll angle.
    # The end value is the cut boundary; final sampled frame is 4655.
    b.eye=c.eye.copy()
    b.eye[2]=56.+(c.eye[2]-56.)*(46./52.)
    b.fl=1.294-.404*(.24*u+.76*(3.-2.*u)*u*u)
    up=np.array([0.,0.,1.])
    r=_unit(np.cross(up,c.z))
    cr=np.dot(c.r,r);sr=np.dot(c.r,np.cross(c.z,r))
    b.z=_unit(b.eye-b.focus)
    r=_unit(np.cross(up,b.z));v=np.cross(b.z,r)
    b.r=cr*r+sr*v;b.u=cr*v-sr*r
    return b
