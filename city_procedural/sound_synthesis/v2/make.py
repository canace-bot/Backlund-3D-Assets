"""Print separate local inserts and their geographic cue sheet. Not a film timeline."""
from district import *
from dataclasses import asdict
from scipy.io import wavfile
import argparse,csv
ROOT=Path(__file__).resolve().parent
def produce(picks,out):
    if not out.isidentifier() or out in ('.','..'):raise ValueError('Choose a simple new folder name')
    root=ROOT/out
    root.mkdir(exist_ok=True)
    for sub in ['direct','return','spot']:(root/sub).mkdir(exist_ok=True)
    for j,s in enumerate(slips):
        if picks and s.name[:2] not in picks:continue
        a,b=render(j)
        for sub,z in [('direct',a),('return',b),('spot',a+b)]:wav(root/sub/(s.name+'.wav'),z)
        print(s.name,s.seconds,flush=True)
    with (root/'geographic-cues.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(('插片文件名','区域','世界X','世界Y','世界Z','片内时长(秒)','主标记(片内帧,24fps)','主标记(本片内秒)','主标记(采样,48k)','动因或听点','反射场','预听真峰值(dBTP)','用法/限制'))
        for s in slips:
            w.writerow((s.name+'.wav',s.zone,*s.position,s.seconds,s.frame,s.frame/24,s.frame*2000,s.hit,s.space,s.peak,s.note))
    data=[]
    for s in slips:
        info=asdict(s)
        info['local_sample']=s.frame*2000
        info['file']=s.name+'.wav'
        info['position_role']='listening_point' if s.name[:2] in ('B1','C1','C4','D1','D2','E1','E2','F2','F3') else 'prop_approx'
        data.append(info)
    (root/'geographic-cues.json').write_text(json.dumps({'clock':'Local offsets only. No master timecode.','fps':24,'sample_rate':FS,'units':'metres; Z is ground or prop height, not camera eye','cues':data},ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',default='replay')
    p.add_argument('subset',nargs='*',help='optional cue IDs like C3 D1')
    a=p.parse_args()
    produce(set(a.subset),a.folder)
