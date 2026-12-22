"""Repeated commercial object: a modest parcel of washed linen with two faded selvedge lines.
No text, seal, logo or duplicated pasted texture."""
from coal import *
def bale(s,base,size=1.,angle=.0):
    R=zrot(angle);o=np.asarray(base,float)
    def p(x,y,z):return o+R@V((x*size,y*size,z*size))
    def b(x,y,z,w,d,h,c,m=31):s.box(p(x,y,z),V((w,d,h))*size,c,m,R)
    def l(a,b,r=.004,c='70553B'):s.line(p(*a),p(*b),r*size,c,10)
    for j,c in enumerate(('9A907A','AD9F86','958C7C','B6A990','C0B29A')):
        z=.026+j*.051
        w=.70+.012*cos(j*1.22);d=.439+.013*sin(j*3.16+1.04)
        b(.0,.0,z,w,d,.051,c)
        for a in [-1,1]:
            s.cyl(p(0,a*d*.5,z),.026*size,w*size,c,31,R@yrot(pi*.5))
            s.cyl(p(a*w*.5,0.,z),.026*size,d*size,c,31,R@xrot(pi*.5))
    for x in (-.257,-.232):
        b(x,.0,.257,.009,.439,.003,'7D4135')
        for a in [-1,1]:
            b(x,a*.248,.129,.01,.003,.218,'7B4A3B')
    for a in [-1,1]:
        l((.0,.0,.268),(.0,a*.245,.263))
        l((.0,a*.245,.263),(.0,a*.249,.012))
        l((.0,.0,.268),(a*.379,.0,.263))
        l((a*.379,.0,.263),(a*.38,.0,.018))
        l((.0,.0,.269),(a*.055,a*.013,.282))
        l((a*.055,a*.013,.282),(a*.074,-a*.026,.267))
        l((a*.074,-a*.026,.267),(.0,.0,.269))
        l((.0,.0,.268),(-a*.079,a*.069,.266),.0036)
    s.sphere(p(.0,.0,.268),np.array([.018,.019,.011])*size,'715039',10,R,True)
