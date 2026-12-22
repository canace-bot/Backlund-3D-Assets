"""All-frame decode review of the assembled timed proxy or 4K delivery."""
from workprint import *
from PIL import Image,ImageDraw,ImageFont
def ffdec(src,w,h):
    args=['ffmpeg','-v','error','-xerror','-threads','4','-i',str(src),'-an','-vf',f'scale={w}:{h}:flags=bilinear,format=rgb24','-f','rawvideo','pipe:1']
    f=subprocess.Popen(args,stdout=subprocess.PIPE)
    try:
        buf=w*h*3
        while True:
            a=f.stdout.read(buf)
            if not a:break
            assert len(a)==buf
            yield np.frombuffer(a,'u1').reshape(h,w,3)
    finally:f.stdout.close();ret=f.wait()
    assert not ret
def sheet(images,name,w,n,labels=None):
    h=w*9//16
    sheet=Image.new('RGB',(w*n,(h+18)*math.ceil(len(images)/n)),(18,19,23))
    d=ImageDraw.Draw(sheet)
    for j,(t,p) in enumerate(images):
        i,k=j%n,j//n
        x=i*w;y=k*(h+18)
        im=Image.fromarray(p)
        if im.width!=w:im=im.resize((w,h),Image.Resampling.LANCZOS)
        sheet.paste(im,(x,y));d.text((x+5,y+h+2),f'{t:06.2f}s' if labels is None else labels[j],fill=(221,211,192))
    sheet.save(TEST/(name+'.jpg'),quality=93)
def measured(src,prefix,first=0):
    info=stats(src)
    width=int(info['streams'][0]['width'])
    W=384;H=216
    dyn=[];y=[];roi=[];curr=None;hits=[];bound=[];selected={};sample=[];views=[]
    spots=[0.7,5.38,7.7,9.66,11.77,14.32,17.24,19.58,22.45,24.4,27.8,29.375,32.36,35.52,39.1,42.6,45.93,46.25,48.2,50.48,52.1,53.54,56.3,58.55,61.63,63.35,64.45,64.75,65.5,65.9,66.15,66.75,67.63,70.24,71.6,72.2,73.7,76.1,79.4,81.7,82.8,84.78,86.2,87.45,89.45,90.2,93.3,97.47,98.75,101.2,104.0,106.47,108.43,109.44,110.42,112.43,113.3,116.52,119.93]
    spots={round(z*24) for z in spots}
    bset={k['firstFrame'] for k in SHOTS}
    for j,p in enumerate(ffdec(src,W,H)):
        f=j+first;t=f/24.;v=p.astype('f4')
        if curr is not None:
            delta=float(np.mean(np.abs(v-curr)))
            dyn.append((f,round(delta,3)))
            if f in bset:bound.append((f,round(delta,3)))
            if delta<.05 or delta>28 and f not in bset:hits.append((f,round(delta,4)))
        curr=v
        y.append(float(np.mean(v)))
        if f%24==12:sample.append((t,p))
        if f in spots:views.append((t,p))
        if f in bset or f+1 in bset or f==2879:roi.append((t,p))
        for k,a,b in [('fog',.5,5.2),('steam',10.7,13.),('wheels',16.2,19.05),('fly',64.,67.8),('wet',84.5,87.55),('eave',46.9,49.6),('seal',108.,111.)]:
            if a<=t<b and f%6==0:selected.setdefault(k,[]).append((t,p))
    n=j+1;print('DECODE',n,round(min(y),2),round(max(y),2),'adjacent',round(min(q[1] for q in dyn),3),'noncuts top changes',sorted([q for q in dyn if q[0] not in bset],key=lambda z:z[1],reverse=True)[:9],'alerts',hits[:20],flush=True)
    shots=[]
    for s in SHOTS:
        measure=[q[1] for q in dyn if s['firstFrame']<q[0]<s['endFrameExclusive']]
        if not measure:continue
        shots.append([s['id'],len(measure),round(min(measure),3),round(float(np.median(measure)),3),round(max(measure),3)])
    D={'n':n,'luma_proxy_range':[min(y),max(y)],'boundaries':bound,'noncut_outliers':hits,'shot_metrics':shots,'adjacent_motion_mad':dyn}
    (TEST/(prefix+'-decode.json')).write_text(json.dumps(D,indent=1),encoding='utf-8')
    if len(sample)>=16:sheet(sample,prefix+'-contact',192,10)
    if len(roi)>=2:sheet(roi,prefix+'-cuts',308,4)
    for k,q in selected.items():
        sheet(q,prefix+'-'+k,320,4)
    for i in range(0,len(views),16):sheet(views[i:i+16],prefix+'-focus'+str(i//16),384,4)
    return D
if __name__=='__main__':
    for arg in sys.argv[1:]:
        if arg.isnumeric():
            i=int(arg);measured(LENS_DIR/f'rush{i:02d}.mp4',f'rush{i:02d}',SHOTS[i-1]['firstFrame'])
        else:
            a={'wp':FILE,'master':META,'proxy':PREVIEW}
            dat=measured(a[arg],arg)
            assert dat['n']==2880 and len(dat['boundaries'])==15
            assert min(q[1] for q in dat['adjacent_motion_mad'])>.005
