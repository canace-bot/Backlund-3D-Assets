"""Private silent editing reels; all time labels are external inspection aids, never burned in."""
from pathlib import Path
import subprocess as sp,hashlib,json,sys
from PIL import Image
out=Path(__file__).resolve().parent/'review/cut'/sys.argv[1]
sheet=json.loads((out/'sheet.json').read_text())['pieces']
batches=[(0,5),(5,13),(13,20),(20,27),(27,33),(33,39)]
for index,(a,b) in enumerate(batches):
    name=f'R{index+1}_{int(sheet[a]["first"]//24):03d}-{int(sheet[b-1]["last"]//24):03d}'
    sources=[out/f'p{k:02d}.mp4' for k in range(a,b)]
    movie=out/(name+'.mp4')
    if movie.with_suffix('.json').exists() or not all(s.with_suffix('.json').is_file() for s in sources):continue
    paths=[json.loads(s.with_suffix('.json').read_text()) for s in sources]
    m=out/(name+'.txt');m.write_text(''.join("file '"+q.name+"'\n" for q in sources))
    sp.run(['ffmpeg','-y','-v','error','-f','concat','-i',str(m),'-an','-c:v','copy','-movflags','+faststart',str(movie)],check=True)
    data=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-threads','2','-show_entries','stream=nb_read_frames,width,height,r_frame_rate,duration','-of','json',str(movie)]))['streams'][0]
    nf=sheet[b-1]['last']-sheet[a]['first']
    assert int(data['nb_read_frames'])==nf and abs(float(data['duration'])-nf/24.)<.0002
    data.update(dict(reel=name,sha256=hashlib.sha256(movie.read_bytes()).hexdigest(),source=paths))
    summary=Image.new('RGB',(1216,183*len(sources)))
    for j,s in enumerate(sources):
        with Image.open(s.with_suffix('.jpg')) as im:
            for col,t in enumerate([0,3,5,7]):
                x=t%4*376;y=t//4*229
                summary.paste(im.crop((x,y,x+376,y+229)).resize((304,183),Image.Resampling.LANCZOS),(304*col,j*183))
    summary.save(movie.with_suffix('.jpg'),quality=93)
    movie.with_suffix('.json').write_text(json.dumps(data,indent=2))
    print(movie.name,nf)
