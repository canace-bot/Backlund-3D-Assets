"""Backlund: shared Victorian city geometry ABI, z-up, metres."""
import json,os,sys,subprocess,math,time,random,struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
from math import sin,cos,pi,exp,sqrt,atan2,tau
HERE=Path(__file__).resolve().parent; PROJ=HERE.parents[1]; TEAM=HERE.parent
for folder in (HERE/'pkg',TEAM/'architecture',TEAM/'layout',TEAM/'transport',TEAM/'district_work',TEAM/'station',TEAM/'district_bridge',TEAM/'station_link',TEAM/'architecture_transition',TEAM/'fx',TEAM/'sound',PROJ/'BeiyuanCourt_20261213'/'edit'/'pkg'):
    sys.path.insert(0,str(folder))
import moderngl as gl
V=np.array; FPS=24; DURATION=120
Q0=str(HERE/'test')+os.sep

def clamp(x,a=0.,b=1.):return max(a,min(b,x))
def smooth(x):
    x=clamp(x);return x*x*(3.-2*x)
def lerp(a,b,u):return (1-u)*a+u*b
def norm(x):return x/max(np.linalg.norm(x),1e-8)
def rgb(c):return tuple(i/255. for i in bytes.fromhex(c)) if isinstance(c,str) else c
def zrot(a):return V([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1.]])
def yrot(a):return V([[cos(a),0,sin(a)],[0,1.,0],[-sin(a),0,cos(a)]])
def xrot(a):return V([[1.,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def basis(v):
    z=norm(v);x=norm(np.cross([0,0,1] if abs(z[2])<.85 else [0,1,0],z));y=np.cross(z,x)
    return np.array([x,y,z]).T
class Shapes:
    def __init__(self):
        self.parts=[[],[],[],[],[]]
    def put(self,i,p,s,c,m=0,rot=None):
        x,y,z=s
        if rot is not None:
            a,b,d=rot.T;axes=(*list(a*x),*list(b*y),*list(d*z))
        else:axes=(x,0,0,0,y,0,0,0,z)
        self.parts[i].append((*p,*axes,*rgb(c),m))
    def box(self,p,size,c,m=0,R=None):self.put(0,p,size,c,m,R)
    def sphere(self,p,r,c,m=0,R=None,low=False):self.put(4 if low else 1,p,(r,r,r) if np.isscalar(r) else r,c,m,R)
    def cyl(self,p,r,h,c,m=0,R=None):self.put(2,p,(r,r,h),c,m,R)
    def line(self,p,q,r,c,m=0,cheap=False):
        a,b=V(p,dtype=float),V(q,dtype=float);v=b-a
        if np.dot(v,v)<1e-10:return
        self.put(0 if cheap else 3,(a+b)*.5,(2*r,2*r,np.linalg.norm(v)) if cheap else (r,r,np.linalg.norm(v)),c,m,basis(v))
    def loop(self,p,r,e,c,m=0,R=None,n=48,a0=0,a1=tau):
        xy=np.linspace(a0,a1,n+1);coords=np.stack([np.cos(xy)*r,np.sin(xy)*r,np.zeros_like(xy)],axis=-1)
        if R is not None:coords=coords@R.T
        coords+=p
        for a,b in zip(coords,coords[1:]):self.line(a,b,e,c,m)
    @lru_cache(4)
    def freeze(self):
        return [np.asarray(x,dtype='f4').reshape(-1,16) for x in self.parts]
def primitives():
    def cube():
        vs=[]
        for k in range(3):
            for sg in (-1,1):
                n=np.eye(3)[k]*sg;u,v=np.eye(3)[(k+1)%3],np.eye(3)[(k+2)%3]
                for x,y in [(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)]:vs.append([*((n+u*x+v*y)*.5),*n])
        return vs
    def sphere(h,w):
        vs=[]
        def pt(i,j):
            a=i*pi/h;b=j*tau/w;return (sin(a)*cos(b),sin(a)*sin(b),cos(a))
        for i in range(h):
            for j in range(w):
                a=pt(i,j);b=pt(i+1,j);c=pt(i+1,j+1);d=pt(i,j+1)
                for q in (a,b,c,a,c,d):vs.append([*q,*q])
        return vs
    def tube(n):
        vs=[]
        for i in range(n):
            a=tau*i/n;b=tau*(i+1)/n
            for phi,z in [(a,-.5),(b,-.5),(b,.5),(a,-.5),(b,.5),(a,.5)]:
                vs.append([cos(phi),sin(phi),z,cos(phi),sin(phi),0])
            for z in (-.5,.5):
                for x,y in [(0,0),(cos(a),sin(a)),(cos(b),sin(b))]:vs.append([x,y,z,0,0,z*2])
        return vs
    return [np.array(x,dtype='f4') for x in (cube(),sphere(12,22),tube(16),tube(6),sphere(5,8))]
def montage(name,items,cols=3,w=480):
    h=w*9//16;canvas=Image.new('RGB',(w*cols,(h+23)*math.ceil(len(items)/cols)),(14,17,22));d=ImageDraw.Draw(canvas)
    for i,(t,im) in enumerate(items):
        x=i%cols*w;y=i//cols*(h+23)
        canvas.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y));d.text((x+5,y+h+3),f'{t:.2f}s',fill='white')
    canvas.save(Q0+name+'.jpg',quality=94)




EMPTY=np.empty((0,10),'f4')
def river(x):
    return -.18*x+52*np.sin(np.asarray(x)/270)
BRIDGES=(-972,-565,-245,110,507,939)
def quay(x,side=-1):
    return river(x)+52*side
def rail(x):
    return -.18*x-230.
def track(t):
    return 515.+21.*(t-16.)
def ship(t):
    x=-406.+9.*(t-8.)
    return V([x,river(x)-9.,-4.6])
def chase(t):
    return V([-510.+11.75*(t-82),244.3,0.])
def shot_id(t):
    return min(16,int(1+np.searchsorted([8,16,24,32,40,46,54,62,68,75,82,90,98,106,113],t,side='right')))




