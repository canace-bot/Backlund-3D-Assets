"""Fixed-pose three-branch material control. Compare consecutive static terrain samples by reverse projection.
The comparison excludes people, carriage wheels and other moving assets by requiring light-transport geometry on z=0 ground.
"""
from turn import *
def grab(s,i,m):
    c=take(i)
    s.wetTest=m
    for p in (s.geom,s.raw):studio.uniform(p,wetTest=m)
    a=np.asarray(s.view(c))[Y0:Y0+RH,X0:X0+RW].copy()
    z=np.frombuffer(s.images[0][3].read(),np.float32).reshape(H,W)[::-1][Y0:Y0+RH,X0:X0+RW]
    z=c.near*c.far/(c.far-(c.far-c.near)*z.astype(float))
    uu,vv=np.meshgrid((np.arange(X0,X0+RW)+.5-W*.5)/(H*c.fl),(H*.5-np.arange(Y0,Y0+RH)-.5)/(H*c.fl))
    p=c.eye+(uu[:,:,None]*c.r+vv[:,:,None]*c.u-c.z)*z[:,:,None]
    return c,a,p,z
def compare(prev,now):
    c,b,P,Z=prev
    cur,a,p,z=now
    keep=(np.abs(p[:,:,2])<.0085)&(z<42.)&(p[:,:,0]>106)&(p[:,:,0]<165)&(p[:,:,1]>384.)&(p[:,:,1]<404.)
    src=p[keep];px=a[keep]
    off=src-c.eye;d=-off@c.z;x=(off@c.r)*c.fl*H/d+W*.5-.5-X0;y=H*.5-.5-(off@c.u)*c.fl*H/d-Y0
    mask=(x>1)&(y>1)&(x<RW-2)&(y<RH-2)
    x=x[mask];y=y[mask];d=d[mask];px=px[mask].astype(float)
    ix=x.astype(int);iy=y.astype(int)
    wt1=x-ix;wt2=y-iy
    ok=np.ones(len(d),bool);res=np.zeros(px.shape)
    for dx,wx in ((0,1.-wt1),(1,wt1)):
        for dy,wy in ((0,1.-wt2),(1,wt2)):
            row=iy+dy;col=ix+dx
            ok&=(np.abs(P[row,col,2])<.0085)
            res+=b[row,col]*(wx*wy)[:,None]
    luma=np.array([.2126,.7152,.0722])
    old=res[ok]@luma;new=px[ok]@luma
    return np.c_[np.abs(new-old),new,old]
W=3840;H=2160
X0=1370;Y0=1620;RW=1100;RH=540
if __name__=='__main__':
    stage=World(W,H,quality=1)
    out={}
    a,b=3,3
    contact=Image.new('RGB',(3*358,3*174),'#152429')
    for m,label in enumerate(('run2','control-no-wet-lobe','footprint-filter')):
        frames=[];prev=None
        for k,i in enumerate(range(58,66)):
            obj=grab(stage,i,m)
            if k in (0,4,7):
                contact.paste(Image.fromarray(obj[1][319:493,726:1084]),((0,4,7).index(k)*358,m*174))
            if prev is not None:frames.append(compare(prev,obj))
            prev=obj
        x=np.vstack(frames);delta=x[:,0]
        hi=delta[(x[:,1]>132)|(x[:,2]>132)]
        values=dict(width=W,height=H,ROI=[X0,Y0,RW,RH],frames='58..65 inclusive',samples=len(x),p95=np.percentile(delta,95),rms=np.sqrt(np.mean(delta**2)),p99=np.percentile(delta,99),spikes_per_thousand=np.mean(delta>12)*1000,bright_samples=len(hi),p95_bright=np.percentile(hi,95) if len(hi) else None,mean_luminance=x[:,1].mean())
        out[label]=values;print(label,values,flush=True)
    contact.save(OUT/'wet4k.jpg',quality=97,subsampling=0)
    (OUT/'wet4k.json').write_text(json.dumps(out,indent=2),encoding='utf8')
