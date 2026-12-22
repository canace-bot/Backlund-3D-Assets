"""Exhaustive decoded checks on all available timed takes; report only, no camera alteration."""
from rough import *
INSPECT=OUT/'inspection';INSPECT.mkdir(exist_ok=True)
def check(j):
    f=status(j);p=L[j];clip=stats(f)
    lo=p['first'];n=p['last']-lo
    assert int(clip['streams'][0]['nb_frames'])==n
    tW=304;tH=171
    data=subprocess.check_output(['ffmpeg','-v','error','-threads','2','-i',str(f),'-filter_threads','2','-vf',f'scale={tW}:{tH}:flags=bicubic','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    a=np.frombuffer(data,'u1').reshape(n,tH,tW,3)
    f0=np.array([.046,.204,.456,.694,.946])
    indices=np.round(f0*(n-1)).astype(int)
    cp=[]
    for i in indices:
        cp.append(((i+lo)/24,Image.fromarray(a[i])))
    y=np.mean(a[:,::2,::2],axis=3,dtype=np.float32)
    base=np.median(y,axis=(1,2));mean=y.mean(axis=(1,2))
    diff=np.mean(np.abs(np.diff(y,axis=0)),axis=(1,2))
    step=1+int(np.argmax(diff))
    colors=np.mean(a[:,::4,::4],axis=(0,1,2)).round(1)
    overall=np.quantile(y,[.02,.20,.50,.85,.98])
    diffs=lambda x:np.quantile(x,[.0,.5,1.]).round(3).tolist()
    record=dict(beat=p['beat'],shot=j+1,slug=p['name'],frames=n,hash=digest(f),decoded_delta=diffs(diff),per_frame_mean=diffs(mean),luma_percentiles=overall.round(1).tolist(),mean_rgb=colors.tolist(),largest_step_time=(step+lo)/24,flagged_step_times=[round((i+lo+1)/24,3) for i in np.where((diff>14.)&(diff>np.median(diff)*2.5))[0]],longest_still_frames=int(np.diff(np.r_[-1,np.where(diff>.23)[0],len(diff)]).max()))
    return record,cp
def sheet(m,panes):
    ww=304;hh=171;r=30;w=5*ww;h=(hh+r)*len(panes)
    a=Image.new('RGB',(w,h),'#111819');d=ImageDraw.Draw(a)
    for j,(idx,series) in enumerate(panes):
        y=(hh+r)*j
        d.text((7,y+7),f"{idx+1:02d}    /    {L[idx]['name']}",fill='#f3d19c')
        for x,(time,im) in enumerate(series):
            d.text((x*ww+ww-64,y+7),f"{time:06.2f}",fill='#c8d3da')
            a.paste(im,(x*ww,y+r))
    a.save(INSPECT/f'contact{m}.jpg',quality=94)
    a.resize((1096,round(h*1096/w)),Image.Resampling.LANCZOS).save(INSPECT/f'c{m}.jpg',quality=94)
def review():
    all=[];dirty=False
    for m,q in enumerate(range(0,len(L),5)):
        panels=[];redo=False
        for j in range(q,min(q+5,len(L))):
            src=status(j)
            if not src.is_file():continue
            meta=INSPECT/f'plate{j+1:02d}.json';dest=INSPECT/f'plate{j+1:02d}.png'
            if not meta.exists() or meta.stat().st_mtime<src.stat().st_mtime:
                a,cp=check(j);redo=True;dirty=True
                obj=Image.new('RGB',(5*304,171))
                for i,(tt,im) in enumerate(cp):obj.paste(im,(i*304,0))
                obj.save(dest)
                a['contact']=[tt for tt,_ in cp]
                meta.write_text(json.dumps(a,indent=2))
                print(j+1,a['slug'],a['decoded_delta'],'stills',a['longest_still_frames'],'peak',a['largest_step_time'],'flags',a['flagged_step_times'],flush=True)
            else:
                a=json.loads(meta.read_text());obj=Image.open(dest)
                cp=[(tt,obj.crop((i*304,0,(i+1)*304,171))) for i,tt in enumerate(a['contact'])]
            all.append(a);panels.append((j,cp))
        if panels and redo:sheet(m+1,panels)
    if dirty:
        (INSPECT/'motion.json').write_text(json.dumps(all,indent=2))
    print('Checked',len(all),'takes',sum(r['frames'] for r in all),'decoded frames',flush=True)
if __name__=='__main__':review()

