from parts import *
from pathlib import Path
folder=P/(sys.argv[1] if len(sys.argv)>1 else 'final')
def load(path):
    sr,y=wavfile.read(path)
    assert sr==SR and y.shape==(N,2)
    return y.astype(np.float64)/2147483648.
master=folder/'Backlund.wav'
with wave.open(str(master)) as f:
    assert f.getframerate()==SR and f.getsampwidth()==3 and f.getnchannels()==2 and f.getnframes()==N
m=load(master)
resid=-m
result=json.loads((folder/'mix.json').read_text())
assert result['sha256']==sha(master)
if (folder/'01-Mist-and-rain.wav').exists():
    for i,p in enumerate(parts):resid+=load(folder/('%02d-%s.wav'%(i+1,p[2])))
    result['sum_resid_dBFS']=db(rms(resid))
    assert result['sum_resid_dBFS']<-121.
else:raise RuntimeError('Render the stems with --stems first')
if (folder/'Embers.flac').exists():
    f=subprocess.run(['ffmpeg','-v','error','-i',str(folder/'Embers.flac'),'-f','s24le','-'],stdout=subprocess.PIPE,check=True)
    with wave.open(str(master)) as w:
        result['exact_lossless_pcm_match']=w.readframes(N)==f.stdout
    assert result['exact_lossless_pcm_match']
mono=m.mean(axis=1);phone=bp(mono,205,6150,3)
result['correlation']=float(np.corrcoef(m[:,0],m[:,1])[0,1])
result['fold_db']=db(rms(mono)/rms(m))
result['phone_db']=db(rms(phone))
result['fingerprints']={p.name:sha(p) for p in folder.glob('*') if p.suffix.lower() in ('.flac','.wav','.m4a') and p.name!='phone.wav'}
result['aac_readback']=report(folder/'transport.m4a')
result['master_readback']=report(master)
assert result['master_readback']['input_tp']< -2 and result['aac_readback']['input_tp']< -2
assert result['fold_db']> -2.5 and result['phone_db']> -28
# Both an AAC transport simulation and a sample-accurate PCM spot frame map.
critical=[.69,15.3625,21.421,24.83125,26.7978125,1006/24,42.94,51.358,57.28,58.442,63.20,72.372,75.988,83.625,92.0916667,93.08333,99.38,102.837,108.483,109.894,111.856,114.45,118.125,120.62,122.21,124.65,138.2625,146.43,149.46,156.18]
audio=subprocess.run(['ffmpeg','-v','error','-i',str(folder/'transport.m4a'),'-vn','-ar','48000','-ac','1','-f','f32le','-'],capture_output=True,check=True)
a=np.frombuffer(audio.stdout,dtype='<f4')
result['transport_sync']=[]
for pos in critical:
    n=round(pos*SR)
    w=slice(n-23960,n+24040)
    x=a[w];y=mono[w]
    cross=sg.correlate(x,y,mode='full',method='fft')
    corr=float(max(abs(cross))/(np.linalg.norm(x)*np.linalg.norm(y)))
    delta=int(np.argmax(abs(cross))-len(y)+1)
    result['transport_sync'].append(dict(time=pos,sample=n,nearest_frame=round(pos*24),offset=delta,correlation=corr))
    assert delta==0 and corr>.96,(pos,corr,delta)
print('Transport',len(critical),'positions; min correlation',min(row['correlation'] for row in result['transport_sync']))
print({k:v for k,v in result.items() if k not in ('intervals','fingerprints','transport_sync')},flush=True)
(folder/'audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
# Listening extracts only, not a trailer or a film edit.
spans=[(.19,1.63),(15.289,16.794),(21.314,22.366),(24.61,27.47),(40.92,43.18),(51.211,52.218),(56.971,58.731),(63.25,63.93),(72.29,73.98),(83.54,84.24),(91.62,93.53),(99.02,99.79),(102.62,103.24),(108.27,110.26),(111.55,112.451),(114.19,115.),(118.02,119.384),(124.36,125.07),(129.12,129.92),(138.12,139.33),(146.31,147.15),(148.53,149.96),(155.43,156.991)]
clips=[]
for a,b in spans:
    new=phone[round(a*SR):round(b*SR)]
    new*=ease(T(b-a),.025,.04)
    clips.append(new)
x=sg.resample_poly(np.concatenate(clips),1,3)
wavfile.write(folder/'phone.wav',16000,(32767*x).clip(-32767,32767).astype('<i2'))
print('Montage duration',round(len(x)/16000,2))

