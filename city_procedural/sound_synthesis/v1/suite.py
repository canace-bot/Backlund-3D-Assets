"""Concert edit: ringing towers as a second keyboard, plus the three chamber desks.
Run only after the replay stems are created. Never modifies the film mix.
"""
from luft import *
from parts import parts
folder=P/(sys.argv[1] if len(sys.argv)>1 else 'final')
seed(4570)
m=stereo()
for i,w in [(7,.74),(8,1.),(9,1.),(10,1.)]:
    sr,y=wavfile.read(folder/('%02d-%s.wav'%(i,parts[i-1][2])))
    assert sr==SR and y.shape==(N,2)
    m+=w*(y.astype(F)/2147483648.)
t=T(LEN)
# Give space to the inner voices during stops in the film. Retain the ending breath.
m*=env(t,0,.92,7,.94,10,1.05,16,1.14,20,1.24,24,.98,34,.96,40,.97,48,.99,54,1,58,1.23,62,1.1,66,1.41,68,1.10,73,1.03,78,.97,83,.92,90,.86,98,.92,103,.97,106,1.01,109,1.12,112,1.15,114,1.04,120,1.)[:,None]
# Keep 3 dB sample headroom.
m*=.7071/abs(m).max()
scratch=P/'cache'/'solo.wav'
scratch.parent.mkdir(exist_ok=True)
wav(scratch,m)
file=folder/'Embers-Suite.flac'
ff('-i',scratch,'-compression_level','8','-c:a','flac','-metadata','title=雾都余烬 · 钟塔与室内乐','-metadata','album=贝克兰德',file)
proc=subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','s24le','-'],stdout=subprocess.PIPE,check=True)
with wave.open(str(scratch)) as f:
    assert proc.stdout==f.readframes(N)
print(json.dumps(dict(sha256=sha(file),bytes=file.stat().st_size,loudness=report(file),fold_db=db(rms(m.mean(axis=1))/rms(m))),indent=2))

