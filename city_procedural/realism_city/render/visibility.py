"""Static shelter field from oriented architecture. Four footprint lengths in real metres.
Independent of lens, previous frames or cloud texture. No texture imports and no on-disk cache.
"""
import time
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
W,H=4096,3072
def sky(ctx,scene):
    started=time.time()
    tile=Image.new('L',(W,H),0);d=ImageDraw.Draw(tile)
    origin=[];axis=[];top=[]
    for parts,_,_ in scene:
        for it in (0,2):
            a=parts[it]
            if len(a)==0:continue
            low=np.floor(a[:,15]);p=a[:,:3]
            g=a[:,3:12].reshape(-1,3,3)
            # Only well-supported volumes: eaves, room walls, bright chimneys. Not wire, glass or cars.
            x,y,z=g[:,0,:],g[:,1,:],g[:,2,:]
            width=np.linalg.norm(x[:,:2],axis=1)*(1 if it==0 else 2)
            depth=np.linalg.norm(y[:,:2],axis=1)*(1 if it==0 else 2)
            high=p[:,2]+(np.abs(x[:,2])+np.abs(y[:,2])+np.abs(z[:,2]))*.5
            keep=(width*depth>1.2)&(width>.121)&(depth>.107)&(high>1.)&(abs(z[:,2])>.13)&(abs(p[:,0])<1584.)&(abs(p[:,1])<1143.)
            keep&=~np.isin(low,[4,5,7,16,19,20,24,30,31,36,38,41,42,43,44,45,46])
            if not np.any(keep):continue
            origin.append(p[keep,:2]);axis.append(g[keep,:2,:2]*(.5 if it==0 else .92));top.append(high[keep])
    a=np.concatenate(axis);p=np.concatenate(origin)
    key=np.minimum(255.,np.concatenate(top)*3.624)
    plan=p[:,None,:]+np.array([[-1,-1],[1,-1],[1,1],[-1,1]],np.float32)@a
    polygons=np.round(plan*1.28+[W*.5,H*.5]).astype('int32')
    for j in np.argsort(key):d.polygon([tuple(t) for t in polygons[j].tolist()],fill=int(key[j]))
    elev=np.array(tile)
    def view(h,r):
        scale=1.28*r;small=1 if r<2. else 4 if r<9 else 8
        gain=np.arange(256)/3.624
        tau=np.round((1.-np.exp(-gain/h))*255.).astype(np.uint8)
        t=tile.point(tau.tolist())
        if small>1:t=t.resize((W//small,H//small),Image.Resampling.BOX)
        t=t.filter(ImageFilter.GaussianBlur(scale/small))
        if small>1:t=t.resize((W,H),Image.Resampling.BILINEAR)
        return t
    img=Image.merge('RGBA',(tile,view(1.46,.838),view(5.2,5.77),view(17.1,20.638)))
    tex=ctx.texture((W,H),4,img.tobytes(),dtype='f1')
    tex.repeat_x=tex.repeat_y=False
    tex.build_mipmaps()
    print('Sky visibility',len(key),'masses',round(time.time()-started,3),'s',flush=True)
    return tex
