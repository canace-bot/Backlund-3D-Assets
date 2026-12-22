"""Decode both camera variants. Retain original, show frame-indexed downsamples only."""
from PIL import Image,ImageDraw
import numpy as np,hashlib,json,subprocess
from pathlib import Path
P=Path(__file__).resolve().parent/'review'/'bend'
names=['base','run2'];audit={};idx=[0,16,35,52,71]
W=624;H=W*9//16
B=Image.new('RGB',(2*W,len(idx)*(H+19)),'#171A1D');d=ImageDraw.Draw(B)
curve=None
for j,tag in enumerate(names):
    motion=(P/(tag+'-curve.json')).read_bytes()
    if curve is not None:assert motion==curve
    curve=motion
    p=P/(tag+'.mp4')
    cmd=['ffmpeg','-v','error','-xerror','-i',str(p),'-an','-vf',f'scale={W}:{H}:flags=lanczos','-pix_fmt','rgb24','-f','rawvideo','pipe:1']
    result=subprocess.run(cmd,stdout=subprocess.PIPE,check=True)
    a=np.frombuffer(result.stdout,np.uint8).reshape(72,H,W,3)
    av=a[:,::2,::2,:].astype(np.float32).mean(axis=-1)
    means=av.mean(axis=(1,2));dd=np.abs(np.diff(av,axis=0)).mean(axis=(1,2))
    assert not np.any(dd<.02)
    audit[tag]=dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),identical_curve_sha=hashlib.sha256(motion).hexdigest(),decoded_frames=len(a),mean_levels=means.round(2).tolist(),mean_absolute_deltas=dd.round(2).tolist(),max_delta_at=int(dd.argmax())+1,worst_mean_jump=round(float(np.abs(np.diff(means)).max()),4))
    print(tag,len(a),'frames, max/min delta',dd.max(),dd.min(),'mean exposure step',audit[tag]['worst_mean_jump'])
    for i,k in enumerate(idx):
        x=j*W;y=i*(H+19)
        B.paste(Image.fromarray(a[k]),(x,y))
        d.text((x+7,y+H+2),f'{tag} / 4K source / frame {k:02d} / {k/24:.3f}',fill='#F6D8B1')
B.save(P/'pair.jpg',quality=94,subsampling=0)
(P/'movement.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
