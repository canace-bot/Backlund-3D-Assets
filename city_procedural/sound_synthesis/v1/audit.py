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
print({k:v for k,v in result.items() if k not in ('intervals','fingerprints')},flush=True)
(folder/'audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
# 2 x 11-second listening comparisons; rendered locally, no normalization.
spans=[(.16,1.66),(11.65,13.10),(16.42,17.88),(24.57,25.64),(31.76,33.16),(44.97,45.62),(49.51,50.41),(58.74,59.98),(64.39,66.76),(71.04,72.12),(78.23,79.15),(84.34,86.07),(90.35,91.63),(100.66,102.25),(109.35,110.48),(112.94,115.78)]
clips=[]
for a,b in spans:
    new=phone[round(a*SR):round(b*SR)]
    new*=ease(T(b-a),.025,.04)
    clips.append(new)
x=sg.resample_poly(np.concatenate(clips),1,3)
wavfile.write(folder/'phone.wav',16000,(32767*x).clip(-32767,32767).astype('<i2'))
print('Montage duration',round(len(x)/16000,2))

