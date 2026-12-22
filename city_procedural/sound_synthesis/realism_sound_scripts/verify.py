from mix import *
import csv
def probe(file):
    d=json.loads(subprocess.check_output(['ffprobe','-v','error','-i',str(file),'-show_entries','stream=channels,codec_name,sample_rate,bits_per_sample,start_time,duration_ts,time_base,duration','-of','json']))
    return d['streams'][0]
def verify(folder):
    p=P/folder;master=p/'Embers194.wav';x=read(master);b=np.zeros_like(x,dtype='d')
    assert x.shape==(N,2)
    check={}
    for f in [master]+[p/(name+'.wav') for name in TAGS]:
        row=probe(f)
        assert row['codec_name']=='pcm_s24le' and row['channels']==2 and int(row['sample_rate'])==S and int(row['duration_ts'])==N and int(row['bits_per_sample'])==24
        ff('-xerror','-i',f,'-f','null','-')
        y=read(f)
        row.update(detail(y))
        row['sha256']=sha(f)
        if f!=master:b+=y.astype('d')
        if f.stem=='Music':
            for a,d in [(115.65,1.86),(169.,13.84)]:
                silent=y[round(a*S):round((a+d)*S)]
                assert np.max(np.abs(silent))<=2**-22
                row['pause_at_'+str(a)]=round(db(rms(silent)),2)
            preroll=y[round(115.65*S):round(118.36*S)]
            row['gas_until_first_new_note_rms_dbfs']=round(db(rms(preroll)),2)
            assert db(rms(preroll))<-130 and db(np.max(np.abs(preroll)))<-117
        check[f.name]=row
    d=b-x
    residual=dict(rms_dbfs=round(db(rms(d)),2),peak_dbfs=round(db(np.max(np.abs(d))),2))
    assert residual['peak_dbfs']<-110
    tiny=p/'transport.m4a'
    ff('-i',master,'-ac','2','-ar','48000','-c:a','aac','-threads','1','-b:a','256k','-movflags','+faststart',tiny)
    ff('-xerror','-i',tiny,'-f','null','-')
    tr=probe(tiny);tr.update(metrics(tiny));tr['sha256']=sha(tiny)
    out=p/'decode.wav'
    ff('-i',tiny,'-c:a','pcm_f32le',out)
    dec=read(out);out.unlink()
    tr['decoded_samples_before_trim']=len(dec)
    tr['container_delta_samples']=int(tr['duration_ts'])-N
    tr['lag_at_cues_samples']={}
    for a in [14.87,45.85,70.14,115.62,128.22,142.65,150.9,172.25,190.5]:
        start=round((a-.03)*S);stop=round((a+.28)*S)
        z=sg.correlate(dec[start-2048:stop+2048,0],x[start:stop,0],mode='valid',method='fft')
        lag=int(np.argmax(np.abs(z))-2048)
        tr['lag_at_cues_samples'][str(a)]=lag
        assert abs(lag)<=2
    assert tr['input_tp']<-.65
    # Narrow mono check uses one constant fold gain; no compression, no hidden per-excerpt boosts.
    mono=x.mean(axis=1)
    phone=filt(mono,205,6200,3)
    windows=[(0,6),(14.5,4),(20.17,2.34),(25.2,5.1),(40.7,7.8),(49.,4.),(66.4,12.5),(92.45,4.2),
             (114.61,4.19),(121.,4.63),(128.18,2.84),(133.21,7.11),(142.,9.44),(153.2,3.58),(169.44,11.12),(184.,9.25)]
    montage=[]
    for a,d in windows:
        seg=phone[round(S*a):round(S*(a+d))]
        montage.extend([seg*taper(ts(len(seg)/S),.03,.079),np.zeros(12000,'f')])
    m=np.concatenate(montage);g=min(.932/np.max(np.abs(m)),1.28)
    wavfile.write(p/'phone.wav',S,np.rint(m*g*32767).astype('<i2'))
    qc=dict(format='194s @24 = 4656 frames, 2000 audio samples/frame, no rate change',files=check,
       residual=residual,aac=tr,phone=dict(hz=[205,6200],fold_db=round(db(rms(mono))-db(rms(x)),2),
       phone_vs_stereo=round(db(rms(phone))-db(rms(x)),2),preview_gain_db=round(db(g),2),preview_windows=windows),
       stereo_corr=round(float(np.corrcoef(x.T)[1,0]),4))
    entries=json.loads((p/'timeline.json').read_text(encoding='utf8'))
    cues=[]
    for v in entries:
        for e in v['events']:
            sample=e['sample']+v['start_on_cut']-v['start_sample']
            cues.append((sample/S,round(sample/2000),sample,v['bus'],v['clip'],e['name']))
    with (p/'cue-sheet.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['seconds','nearest_frame_zero_based','sample_zero_based','bus','clip','event']);w.writerows(sorted(cues))
    qc['cue_count']=len(cues)
    qc['source_count']=len(entries)
    (p/'verify.json').write_text(json.dumps(qc,indent=2))
    print('recombination',residual,'AAC',tr,'mono',qc['phone']['fold_db'],'correlation',qc['stereo_corr'],'cues',len(cues),flush=True)
if __name__=='__main__':verify(sys.argv[1])
