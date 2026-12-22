from compare import *
def pow10(x):return np.power(10.,x*.05)
def sha(f):
    h=hashlib.sha256()
    with open(f,'rb') as fd:
        for v in iter(lambda:fd.read(1024*1024),b''):h.update(v)
    return h.hexdigest()
def detail(y,v=False):
    mono=(y[:,0]+y[:,1])*.5
    p=filt(mono,205,6200,3)
    x=db(rms(y))
    return dict(rms=round(x,2),pk=round(db(np.max(np.abs(y))),2),mono=round(db(rms(mono))-x,2),phone=round(db(rms(p))-x,2))
faders={'01a':-.5,'02c':-2.,'03a':-2.7,'03b':-.7,'04a':1.,'04b':.9,'04c':-.4,'04d':1.,
    '04f':.4,'05a':-.71,'06b':1.5,'06c':.3,'06d':1.2,'06e':.8,'07b':-.3,'08a':-.8,
    '09a':.5,'09b':1.8,'09c':1.1,'10a':1.4,'10b':1.5,'11b':-.6,'11c':1.4,'11d':-.9,
    '12a':-1.5,'14a':1.5,'14b':1.2,'15a':1.,'16a':1.1}
roll={'M1':[0,1.6,9,1.,11,-.8,14,-1.9,17,-1.5,18.5,0.],
      'M2':[18,-1.,20,-2.,22.5,-.8,25.41,-2.4,30.,-2.8,31,-.4],
      'M3':[38,-2.,41.2,-2.,44,-3.4,45.2,-4.8,47.2,-4.4,49.,-3.6,52.67,-4.3,53.4,.0,59.9,-.6],
      'M4':[60,-1.,62,-2.4,66.42,-3.6,68.78,-3.9,69.77,-4.6,71.33,-4.85,72.43,-3.2,75.68,-4.4,78.01,-2.1,82.89,-3.3,83.23,-5.],
      'M5':[83,-1.7,88.,-.8,91.92,-1.1,92.7,-3.4,95.8,-3.5,99.9,-.8,107.61,-.4,110.7,-2.,113.93,-2.4,115.3,-8.,115.65,-65.,115.77,-95.],
      'M6':[118,-2.5,122.2,-2.9,125.,-1.3,128.11,-2.8,131.9,-3.,134.4,-3.41,137.29,-2.71,139.12,-3.2,145.9,-2.8,149.91,-2.,151.,-1.1],
      'M7':[151,-.9,158.98,-.7,161,1.1,167.,.4,168.,-1.,168.93,-38.,169.,-98.],
      'M8':[183,1.3,189.8,1.71,194.,.3]}
def mix(directory='candidate_01',lab=False):
    target=P/directory;target.mkdir(exist_ok=True)
    configs=handles()
    print('source count',len(configs),flush=True)
    if not lab:assert len(configs)==45 and {'11d-brake-wheels-and-shed','14b-tower-bell','M8-cinders'}.issubset(x['clip'] for x in configs)
    conf=P/'conform.json'
    if not conf.exists():conf.write_text('{}')
    old=json.loads(conf.read_text(encoding='utf-8-sig'))
    if len(old)<len(configs):conf.write_text(json.dumps({x['clip']:old.get(x['clip'],dict(offset_frames=0,db=0.)) for x in configs},indent=2))
    trims=json.loads(conf.read_text(encoding='utf-8-sig'))
    if not lab:assert set(trims)==set(x['clip'] for x in configs)
    meta=[];buses=[np.zeros((N,2),'f') for k in range(4)]
    for x in configs:
        clip=x['clip'];key=clip.split('-')[0];z=trims.get(clip,{})
        i=x['start_sample']+round(S*z.get('offset_frames',0)/F)
        file=P/'handles'/(clip+'.wav')
        assert file.stat().st_size==44+x['frames']*6,file
        y=read(file)
        assert len(y)==x['frames'] and np.isfinite(y).all(),file
        fader=faders.get(key,0.)+z.get('db',0.)
        t=ts(len(y)/S)+i/S
        if key in roll:y*=pow10(levels(t,*roll[key]))[:,None]
        if key=='M7':y[t>=169]=0
        if key=='M5':y[t>=115.65]=0
        if key=='M8':y[t<182.9]=0
        j=max(i,0);k=min(N,i+len(y));dst=buses[TAGS.index(x['bus'])]
        dst[j:k]+=y[j-i:k-i]*x['gain']*pow10(fader)
        meta.append(dict(**x,hash=sha(file),start_on_cut=i,gain_db=fader,db_curve=roll.get(key,[])))
    t=ts(194.);envelope=taper(t,.331,1.21)
    for y in buses:y*=envelope[:,None]
    master=sum(buses)
    scratch=target/'analyze.wav';wavfile.write(scratch,S,master)
    raw=metrics(scratch);scratch.unlink()
    print('raw',raw,flush=True)
    # Single attenuation envelope shared across all buses; exact additive stem reconstruction.
    target_loud=-15.84
    endgain=pow10(target_loud-raw['input_i'])
    master*=endgain
    pk=np.max(np.abs(master),axis=1)
    window=ndimage.maximum_filter1d(pk,size=round(.048*S)|1)
    ceiling=pow10(-2.64)
    limiter=np.minimum(1.,ceiling/np.maximum(window,.00001))
    for secs in (.021,.011,.007):limiter=ndimage.uniform_filter1d(limiter,int(secs*S)|1)
    amplitude=limiter*endgain
    for y in buses:y*=amplitude[:,None]
    master=sum(buses)
    reduction=dict(worst_db=round(db(limiter.min()),2),proportion=round(float(np.mean(limiter<.999)),5))
    stats=dict(units='48 kHz; signed 24-bit stereo; seconds; sample zero aligned',seconds=194,samples=N,rate=S,video_frames=4656,
        sources=len(meta),raw=raw,common_gain_db=round(db(endgain),2),reduction=reduction,master=detail(master))
    print(reduction,stats['master'],flush=True)
    windows=[0,10,20,25,33,38,41.25,45,49,53,61,64,66.5,70,73,76.25,79,84,89,92.5,96,99,108,113,115.65,116.5,119,122.2,125,128,134.5,138.5,142.65,147.17,151,152,160,169,172.25,177.4,178,183,194]
    spans=[]
    for a,z in zip(windows,windows[1:]):
        sub=slice(round(a*S),round(z*S))
        info=dict(a=a,b=z,**detail(master[sub]),layers=[round(db(rms(y[sub])),2) for y in buses])
        spans.append(info)
        print('%6.2f : %s | %s'%(a,info['rms'],info['layers']))
    stats['ranges']=spans
    print('writing for editorial review, not release',flush=True)
    path=target/('Embers194.wav' if not lab else 'MUSIC-TEST-ONLY.wav')
    w24(path,master)
    for tag,x in zip(TAGS,buses):w24(target/(tag+'.wav'),x)
    (target/'timeline.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding='utf8')
    stats['master'].update(metrics(path));stats['sha256']=sha(path)
    (target/'levels.json').write_text(json.dumps(stats,indent=2))
    print('mix',path,stats['master'],stats['sha256'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',default='candidate_01');p.add_argument('--lab',action='store_true')
    args=p.parse_args()
    mix(args.out,args.lab)
