from engine import *
from PIL import Image,ImageDraw
from io import BytesIO
dest=P/'check-frames';dest.mkdir(exist_ok=True)
sheet=json.loads((P/'../review/cut/sheet.json').read_text())
groups={1:[14.875],2:[21],4:[25.6,27.63],7:[41.75,44.46],8:[45.9],9:[47.25],15:[68.1],16:[70.18,71.514],17:[73.1,75.9],18:[76.25],22:[92.7],24:[104.33],26:[111.29],27:[115.65,116.5,118.16],28:[122.2,122.82,123.25],29:[125.],30:[128.22,133.338],31:[134.5,136.17,138.46],32:[139.45,142.65,146.10,147.17,150.96],34:[152.0,156.],36:[172.25,177.4]}
tracks=[]
for shot,cues in groups.items():
    src=P/'../review/cut/axis01'/('p%02d.mp4'%shot)
    if not src.is_file():continue
    a=sheet['pieces'][shot]['start']
    for t in cues:
        idx=round((t-a)*F)
        frame=dest/f'p{shot:02d}_f{idx:03d}.jpg'
        if not frame.exists():
            s=subprocess.run(['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-ss',f'{idx/F:.08f}','-i',str(src),'-frames:v','1','-vf','scale=284:160','-q:v','3','-y',str(frame)])
            if s.returncode or not frame.exists():continue
        tracks.append((frame,t,idx,a,shot))
out=Image.new('RGB',(4*284,185*math.ceil(len(tracks)/4)),'#101219');draw=ImageDraw.Draw(out)
for j,(p,t,idx,a,k) in enumerate(tracks):
    x=j%4*284;y=j//4*185
    out.paste(Image.open(p),(x,y))
    draw.text((x+5,y+165),f'P{k:02d} / f{int(a*24)+idx:04d}   {a+idx/F:7.3f}s (cue {t:7.3f})',fill='#dbc9ae')
out.save(dest/'sync.jpg',quality=91)
print(len(tracks),len(groups),'cuts',flush=True)
