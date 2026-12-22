"""Engraved title over the closing pullback. All times below are 24p local to O."""
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.support'))
import cv2,numpy as np
cv2.setNumThreads(3)
W,H=1696,796
X,Y=1928,402

def ramp(v):
    v=np.clip(v,0,1)
    return v*v*(3-2*v)

@lru_cache(None)
def engraving():
    ss=3
    paper=Image.new('L',(W*ss,H*ss))
    ink=ImageDraw.Draw(paper)
    def line(words,font,size,weight,tracking,y):
        face=ImageFont.truetype(str(root/f'assets/fonts/{font}.ttf'),size*ss)
        face.set_variation_by_axes([weight])
        widths=[face.getlength(ch)/ss for ch in words]
        x=(W-sum(widths)-(len(words)-1)*tracking)*.5
        a,b=face.getbbox(words)[1::2]
        for ch,w in zip(words,widths):
            ink.text((round(x*ss),round(y*ss-(a+b)/2)),ch,font=face,fill=255)
            x+=w+tracking
    line('诡秘之主','NotoSerifSC',73,505,37,102)
    line('贝克兰德','NotoSerifSC',282,544,76,385)
    line('BACKLUND','Cinzel',102,460,65,661)
    # As in the watch, cut a fine bevel into the face. Fine rules die out at their tips.
    for s in [-1,1]:
        def stroke(path,tone):
            ink.polygon([((W/2+s*x)*ss,(102+y)*ss) for x,y in path],tone)
        stroke([(267,0),(326,-2.4),(624,0),(326,2.4)],225)
        stroke([(230,0),(243,-4),(249,-18),(255,-4),(268,0),(255,4),(249,18),(243,4)],245)
        stroke([(237,0),(249,-4),(261,0),(249,4)],0)
    mask=np.asarray(paper.resize((W,H),Image.Resampling.LANCZOS),dtype='f')/255
    bed=cv2.GaussianBlur(mask,(9,9),1.61)
    bevel=cv2.Sobel(bed,-1,0,1)*.127+cv2.Sobel(bed,-1,1,0)*.071
    y,x=np.ogrid[:H,:W]
    rng=np.random.default_rng(1874)
    finish=rng.standard_normal((H,W),dtype='f')*.028
    for scale,weight in [(5,.039),(18,.035),(49,.026)]:
        finish+=cv2.resize(rng.standard_normal((H//scale,W//scale),dtype='f'),(W,H),interpolation=cv2.INTER_CUBIC)*weight
    falloff=.12*np.cos(x*.0049+y*.0132)+.097*np.sin(y*.031-x*.0017)
    leaf=np.clip(.739+finish+falloff+bevel,.348,1.16).astype('f')
    return mask,leaf,(x+y*.516).astype('f'),cv2.GaussianBlur(mask,(0,0),6.9)

def letters(f):
    mask,leaf,q,halo=engraving()
    sweep=np.exp(-np.square((q-41*(f-72))/328))
    alpha=ramp((f-79)/21)*ramp((174-f)/24)
    spec=leaf+.123*sweep
    color=np.stack((.31+.742*spec,.123+.816*spec,.044+.696*spec),axis=-1)
    return np.clip(color,0,1),np.minimum(1,mask+halo*.051)*alpha

def finish(frame,f):
    if f>148:frame=(frame*ramp((174-f)/26)).astype('<u2')
    if 79<f<174:
        title,opacity=letters(f)
        dest=frame[Y:Y+H,X:X+W]
        dest[:]=dest.astype('f')*(1-opacity[:,:,None])+title*(65535*opacity[:,:,None])
    return frame

if __name__=='__main__':
    if sys.argv[1]=='export':
        folder=root/'edit/Type'
        folder.mkdir(exist_ok=True)
        for i in range(80,174):
            rgb,alpha=letters(i)
            rgba=np.dstack((rgb[:,:,::-1],alpha))
            rgba[alpha==0,:3]=0
            ok,raw=cv2.imencode('.png',np.rint(65535*rgba).astype('uint16'),[cv2.IMWRITE_PNG_COMPRESSION,4])
            assert ok
            (folder/f'T_{i:04}.png').write_bytes(raw)
        print('Title sequence',W,H,'frames 80–173, 16-bit RGBA')
        sys.exit()
    from develop import develop
    for i in map(int,sys.argv[2:]):
        bg=develop(root/'tests'/sys.argv[1]/f'O_{i:04d}.exr',False)
        pic=finish(cv2.resize(bg,(3840,1600),interpolation=cv2.INTER_LANCZOS4),i)
        img=cv2.resize(pic,(1680,700),interpolation=cv2.INTER_AREA)
        (root/'checks'/f'title_{i}.jpg').write_bytes(cv2.imencode('.jpg',(img[:,:,::-1]//257).astype('B'),[cv2.IMWRITE_JPEG_QUALITY,97])[1])
