"""Uncut survey track in seconds, not the editorial shot list."""
from cinema import *
import ratchet as r
import bk_wharf_r as w
import json
def smooth(u):return r.smooth(u)
def foot(s):
    if s<0:return r.rail(0.)+V([0.,-s,0.])
    return r.rail(s)
def take(t):
    s,p,a,R,h=r.pose(t)
    # Hang back coming in from the lighter. A smooth sensor-height transition lands at the same rail in the receiving shed.
    begin=1.-smooth((t-50.9)/7.1)
    last=smooth((t-76.14)/9.11)
    lag=4.73+3.34*begin-1.75*last
    eye=foot(s-lag)
    az=r.angle(max(.0,s-lag))
    lean=.352+.604*sin(t*.188)+6.314*begin
    lean-=1.571*smooth((t-66.89)/1.911)*(1.-smooth((t-71.73)/2.29))
    eye=eye+V([cos(az)*lean,sin(az)*lean,0.])
    eye[2]=4.348-3.895*begin-1.616*smooth((t-66.64)/6.77)-.842*smooth((t-73.64)/4.71)+.726*last
    look=p.copy();look[2]=h+.946+.237*last
    look+=V((.0,.0,2.071))*begin
    return Visit(eye,look,t,.801+.111*last,11)
def survey():
    out=[]
    for i in range(849):
        t=50.75+i/24.;cam=take(t);s,p,a,R,h=r.pose(t)
        out.append(dict(t=round(t,7),s=round(s,5),eye=cam.eye.round(5).tolist(),target=cam.focus.round(5).tolist(),fl=round(cam.fl,6),carrier=[*p[:2].round(5),round(h,6)],yaw=round(a,7)))
    return out
if __name__=='__main__':
    out=survey()
    (PROJECT/'review'/(sys.argv[1]+'.json')).write_text(json.dumps(out,indent=1),encoding='utf8')
    keys=[50.75,53.75,56.55,59.52,62.56,65.24,67.93,69.24,70.71,72.23,73.5,74.62,75.4,77.168,78.39,79.9,81.64,83.34,84.65,86.04]
    proof(sys.argv[1],[(f'{t:.2f} / {r.path(t):.2f} m',take(t)) for t in keys],int(sys.argv[2]) if len(sys.argv)>2 else 720,cols=4)

