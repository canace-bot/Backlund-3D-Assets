"""Two actual crossings. Walk phases parameterized by distance, not the destination frame number."""
from coal import *
import bk_fx as craft
import bk_wharf_r as loading
import bk_quaylife as quaylife
import math
# start, end, local feet origin, direction, length, garment, accessory, head tone, cloth
crossings=[
    (42.651,54.448,V((112.306,385.391,.0)),.5*pi,13.621,'porter','sack','906E56','695139'),
    (68.946,74.511,V(loading.station(-4.821,-3.078,.026)),.5*pi+loading.pitch(814.),5.843,'clerk','satchel','AE7957','385353'),
    (62.441,104.161,V(quaylife.site(-19.1,-.384,.0)),quaylife.AZ,43.15,'porter','sack','AE7962','5B3D33')]
def center(t,j):
    start,end,o,a,d,*_=crossings[j]
    ease=.59;dur=end-start
    v=d/(dur-ease)
    q=max(.0,min(dur,t-start))
    if q<ease:walk=.5*v*q*q/ease
    elif q>dur-ease:walk=d-.5*v*(dur-q)**2/ease
    else:walk=v*(q-.5*ease)
    y=o+V((walk*cos(a),walk*sin(a),.0))
    if j==1:
        # Three little lifts over both guide rails and their wooden ties.
        def cover(x,r):return max(.0,min(1.,.5+(.5/r)*x))
        for k in (-.659,.659):y[2]+=.084*cover(.139-abs(walk-3.078-k),.127)
        y[2]+=.042*cover(.921-abs(walk-3.078),.135)
    return y,walk/v,v
def unit(t,j):
    start,end,o,a,d,kind,prop,skin,cloth=crossings[j]
    p,u,v=center(t,j);seed=2.58591*j
    # Model axes at boot origin. The planted shoe is stationary at constant pace.
    R=zrot(a)
    s=Shapes();m=craft.Mesh()
    craft.performer(s,m,u,[.0,.0,.0,v,.978,kind,cloth,'2E2B29',skin,'6C5240',prop,seed,5,False],u)
    shift=p-V((0.,0.,.137))
    groups=s.freeze()
    for A in groups:
        if len(A):
            A[:,:12]=(A[:,:12].reshape(-1,3)@R.T).reshape(-1,12)
            A[:,:3]+=shift
    B=m.packed()
    if len(B):
        B[:,:6]=(B[:,:6].reshape(-1,3)@R.T).reshape(-1,6)
        B[:,:3]+=shift
    return groups,B
@lru_cache(1)
def actors(t):return [unit(t,j) for j in range(len(crossings))]
def moving(s,t):
    for g,_ in actors(t):
        for a,b in zip(s.parts,g):a.extend(b)
def move_mesh(t):return np.concatenate([raw for g,raw in actors(t)])

