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
m*=env(t,0,.92,8,.94,10,1.05,15,1.14,20,1.24,21.4,1.51,24.25,1.16,32,.97,39,.97,41.6,1.47,42.97,1.,49,.91,51,1.17,55,1.24,57.4,1.54,59.67,1.18,64,.91,69,.97,72,1.33,75.24,1.23,78,1.,82.6,1.26,87,1.04,93,1.40,96,1.10,100,1.14,102,1.34,105,1.23,107.67,1.17,108,1.22,112,1.3,114,1.13,116,1.14,118,.93,126,.86,135,.94,138,.94,144,1.02,147,1.15,149.5,1.04,159,1.)[:,None]
# Keep 3 dB sample headroom.
m*=.7071/abs(m).max()
scratch=P/'cache'/'solo.wav'
scratch.parent.mkdir(exist_ok=True)
wav(scratch,m)
file=folder/'Embers-Suite.flac'
ff('-i',scratch,'-compression_level','8','-c:a','flac','-metadata','title=雾都余烬 · 双线与钟塔','-metadata','album=贝克兰德',file)
proc=subprocess.run(['ffmpeg','-v','error','-i',str(file),'-f','s24le','-'],stdout=subprocess.PIPE,check=True)
with wave.open(str(scratch)) as f:
    assert proc.stdout==f.readframes(N)
mp4=folder/'Embers-Suite.m4a'
ff('-i',scratch,'-c:a','aac','-b:a','224k','-metadata','title=雾都余烬 · 双线与钟塔','-metadata','album=贝克兰德','-movflags','+faststart',mp4)
sc=dict(sha256=sha(file),bytes=file.stat().st_size,loudness=report(file),fold_db=db(rms(m.mean(axis=1))/rms(m)),aac_sha256=sha(mp4),aac_bytes=mp4.stat().st_size,aac=report(mp4))
assert sc['loudness']['input_tp'] < -2 and sc['aac']['input_tp'] < -2
(folder/'suite.json').write_text(json.dumps(sc,indent=2))
print(json.dumps(sc,indent=2))

