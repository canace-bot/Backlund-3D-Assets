"""Independent framing-only study; never import the live context or create OpenGL."""
from pathlib import Path
import numpy as np,sys,json,hashlib
F=Path(__file__).resolve().parent;R=F.parent/'review';A=R/'cut'/'axis01';BASE=F.parents[1]
sys.path.insert(0,str(BASE/'edit'))
from camera import Cam,river,norm
from copy import copy
FR=24; FF=np.arange(4392,4656);yy=float(river(-245.))
def base(frame):return Cam(113.+(frame-4392)/264*7.)
def retime(c,k,zend=84.,fend=.956):
    b=copy(c)
    u=k/264.
    b.eye=c.eye.copy()
    b.eye[2]=56.+(c.eye[2]-56.)*((zend-56.)/52.)
    b.fl=1.294+(fend-1.294)*(.24*u+.76*(3.-2.*u)*u*u)
    east=norm(np.cross([0.,0.,1.],c.z))
    rh=np.dot(c.r,east);rv=np.dot(c.r,np.cross(c.z,east))
    b.z=norm(b.eye-b.focus)
    east=norm(np.cross([0.,0.,1.],b.z));up=np.cross(b.z,east)
    b.r=rh*east+rv*up;b.u=rh*up-rv*east
    return b
DECK=np.array([[x,yy+q,4.1] for x in (-251.95,-245.,-238.05) for q in np.linspace(-56,56,113)])
RAMPS=np.array([[x,yy+s*(56+q*27),4.1*(1.-q)] for x in (-251.95,-245.,-238.05) for s in [-1.,1.] for q in np.linspace(0,1,28)])
landmarks=np.array([[-245.,yy-56.,4.1],[-245.,yy+56.,4.1],[-245.,yy-83.,.42],[-245.,yy+83.,.42],[-619.,354.,34.],[-380.,430.,83.],[-232.,316.,78.]])
names=['south','north','ramp_s','ramp_n','church','clock','palace','moon']
def frame(c):
    p=c.project(np.vstack([landmarks,c.eye+np.array([-.483,.871,.113])*931.]))
    deck=c.project(DECK);ramp=c.project(RAMPS)
    visible=lambda q:np.mean(np.all((q>0)&(q<1),axis=1))
    return dict(zip(names,p))|dict(f=c.fl,z=c.eye[2],deck=visible(deck),ramps=visible(ramp),margin=deck[:,1].min(),moonD=.112*c.fl*342)
if __name__=='__main__':
    for j,(z,f) in enumerate([(108.,1.488),(98.,.918),(85.,.961),(81.,1.001),(78.,1.055),(92.,.912),(108.,.791)]):
        shots=[frame(base(k) if j==0 else retime(base(k),k-4392,z,f)) for k in FF]
        print('params',z,f,'whole-deck full/264',sum(d['deck']==1. for d in shots),'bothramps',sum(d['ramps']==1. for d in shots),
             'min margin',round(min(d['margin'] for d in shots),3))
        for n in (0,66,132,198,263):
            d=shots[n]
            print(n,'deck',round(d['deck'],2),'ramp',round(d['ramps'],2),'margin',round(d['margin'],3),'moon',round(d['moonD'],1),'southern ramp',d['ramp_s'].round(3))
