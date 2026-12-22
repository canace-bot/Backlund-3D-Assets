"""Projection of physical masks, without textures/lighting. Geometry diagnostic only."""
from verify import *
from PIL import Image,ImageDraw,ImageFont
W,H=608,342
FONT=ImageFont.load_default(size=14)
SMALL=ImageFont.load_default(size=12)
BIG=ImageFont.load_default(size=18)
def hull(p):
    pts=sorted(set(map(tuple,p)))
    def chain(pts):
        out=[]
        for x,y in pts:
            while len(out)>=2:
                a,b=out[-2];cx,cy=out[-1]
                if (cx-a)*(y-b)-(cy-b)*(x-a)>0:break
                out.pop()
            out.append((x,y))
        return out
    return chain(pts)[:-1]+chain(pts[::-1])[:-1]
def corners(p):return p[:,:3,None].transpose((0,2,1))+np.array(list(product([-1.,1.],repeat=3)))@p[:,3:12].reshape(-1,3,3)
masks=np.load(F/'distant.npz')
layers=[('town',corners(D['shell']))]
for k in ['clockhouse','cathedral','palace']:
    layers.append((k,corners(masks[k])))
    P=masks[k+'surf'];hi=P.max(axis=1);low=P.min(axis=1)
    layers.append((k,P[(hi[:,2]>48.)&(np.linalg.norm(hi-low,axis=1)>.85)]))
def bank(side):
    x=np.linspace(-1330.,740.,277)
    return np.c_[x,river(x)+52.*side,np.full_like(x,-4.6)]
L=bank(1.);R1=bank(-1.)
layers.append(('river',np.stack([L[:-1],R1[:-1],R1[1:],L[1:]],axis=1)))
x=-245.
Y=np.linspace(-56.,56.,29)
Y=np.r_[np.linspace(-83.,-56.,7,endpoint=False),Y,np.linspace(56.,83.,8)[1:]]
z=4.1*np.clip((83.-abs(Y))/27.,0.,1.)
L=np.c_[np.full_like(Y,x-7),yy+Y,z];R1=L+[14.,0.,0.]
layers.append(('bridge',np.stack([L[:-1],R1[:-1],R1[1:],L[1:]],axis=1)))
green='#62f8c7';red='#fb735d';blue='#7698b9';ink='#0d1621';text='#e5e9ec'
def shade(key,depth):
    if key=='town':
        d=min(depth/980,1.)
        return tuple(int(a+d*b) for a,b in [(40,59),(47,63),(63,65)])
    return {'river':'#255d79','cathedral':'#829cae','palace':'#9d8978','clockhouse':'#ecbf68','bridge':'#4b9d92'}[key]
def draw(cam):
    img=Image.new('RGB',(W,H),'#1d293a');d=ImageDraw.Draw(img)
    def xy(p):return np.array(p)*[W,-H]+[0,H]
    d.polygon(list(map(tuple,xy(lunar(cam)))),fill='#bf564a')
    queue=[]
    for key,group in layers:
        u=xy(cam.project(group))
        dist=(cam.eye-group)@cam.z
        mask=(dist.min(axis=1)>2)&np.all(u.max(axis=1)>0,axis=1)&np.all(u.min(axis=1)<[W,H],axis=1)
        shape=u[mask].round().astype(int).tolist()
        queue.extend(zip(dist[mask].mean(axis=1),[key]*len(shape),shape))
    for depth,key,shape in sorted(queue,key=lambda x:-x[0]):
        h=hull(shape) if len(shape)>4 else list(map(tuple,shape))
        if len(h)>=3:d.polygon(h,fill=shade(key,depth))
    proj=xy(cam.project(endXYZ));sight=clear(cam.eye)
    for (a,b),good in zip(proj,sight):
        if 0<=a<W and 0<=b<H:d.ellipse((a-1.5,b-1.5,a+1.5,b+1.5),fill=green if good else red)
    d.rectangle((0,0,W-1,H-1),outline='#3a5063')
    return img
if __name__=='__main__':
    data=[json.loads((F/(k+'-data.json')).read_text())['frames'] for k in ('axis01','return')]
    im=Image.new('RGB',(1268,1374),ink);p=ImageDraw.Draw(im)
    p.text((18,12),'BACKLUND  /  CUT 16     /     CPU PROJECTION STUDY     /     NOT RENDERED FOOTAGE',font=BIG,fill=text)
    p.text((18,42),'Deck rays: green = clears sampled structures; coral = blocked.  Blue: river and cathedral.  Ochre: clock.  Tan: royal.  No fog, lighting, traffic or bridge hardware.',fill='#a5bdcf',font=FONT)
    for j,title in enumerate(['A   /   R6 camera','B   /   Isolated return curve']):
        p.text((18+624*j,76),title,font=BIG,fill=blue if j==0 else green)
    for i,f in enumerate([4414,4524,4655]):
        orig=base(f)
        for j,cam in enumerate([orig,compose(orig,f)]):
            r=data[j][f-4392];x=18+624*j;y=105+i*380
            p.text((x,y),f"F{f}   {f/24:06.2f}s     z {cam.eye[2]:05.1f}m     fl {cam.fl:.3f}     deck {round(r['deck51_expected']*51)}/51     bottom {r['span_base_px']:+.1f}px     moon {r['moon_radius_diameter_px']:.1f}px",font=FONT,fill=text)
            im.paste(draw(cam),(x,y+22))
    for j,key,name,maxi in [(0,'deck51_expected','Deck samples inside and clear of structures / 51',1.),(1,'clock_min_sampled_px','Moon rim to clock silhouette samples / px at 608 x 342',48.)]:
        x=18+624*j;y=1272;w=607;h=72
        p.text((x,1248),name,font=FONT,fill=text)
        for v in (0,.5,1):p.line((x,y+v*h,x+w,y+v*h),fill='#344459')
        for rows,color in zip(data,[blue,green]):
            p.line([(x+i*(w/263),y+h*(1-r[key]/maxi)) for i,r in enumerate(rows)],fill=color,width=2)
        for t in (183,188.5,193.958):
            u=x+(t-183)*24*w/263
            p.text((u,y+h+3),f'{t:.2f}s',fill='#9fb6c5',font=SMALL,anchor='lt' if t==183 else 'mt' if t==188.5 else 'rt')
    im.save(F/'projection.png')
