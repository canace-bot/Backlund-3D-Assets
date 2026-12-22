"""Rebuild the stereo mix from the twelve floating point reels. All faders are in dB."""
from acoustics import *
from timeline import start,frames
from scipy.ndimage import maximum_filter1d
import json

def ride(x,curve):
    t,g=np.array(curve).T
    x*=db(np.interp(length(x),t,g).astype('f'))[:,None]
    return x

def assemble():
    music=blank()
    for name,g in [('Strings',0),('Brass',1.3),('Winds',1.86),('Plucked',1.4),('Drums',2.21),('Hall',-2.23)]:
        music+=read(name)*db(g)
    music=eq(music,29,0)
    ride(music,[(0,1.2),(4,1.8),(6.9,1.1),(8,1.3),(10.2,1.7),(11,.24),(14.4,1.2),(16.3,2.4),(19.97,.8),
        (20.6,.16),(23,2.2),(24,2.86),(28.1,2.4),(30.6,1.2),(34.3,.7),(37.6,.9),(39.3,1.14),
        (41.84,-1.05),(43.71,2.23),(46.2,1.96),(50.26,1.2),(51.22,.5),(53.47,1.72),(57.87,1.97),
        (61.5,1.47),(65.48,1.08),(67.48,.2),(68.65,1.49),(70.51,1.1),(73,.23),(76.5,-.52),
        (78.89,.15),(79.14,-2.18),(80.34,.76),(82.44,1.43),(83.796,.98),(84.48,-.985),
        (85.39,1.58),(87.75,1.13),(89.02,.11),(89.833,-20)])
    edge(music,.216,.896)
    town=read('Air')+read('Rooms')*db(-1.46)
    sync=read('Original')
    ride(sync,[(0,0),(6.93,-1.51),(8.68,-.6),(9.66,-1.2),(10.68,-1.75),(15.8,.13),(22,-1.1),(23.98,-.73),
               (65.5,-1.44),(67.15,-2.32),(69.638,-1.422),(76.86,0),(79.14,.35)])
    machines=read('Machines')
    ride(machines,[(0,-1.5),(6,.12),(11.14,-.61),(14.2,-.11),(17.7,.67),(24,0),(36,-.45),
        (37.46,-.71),(40.41,-1.14),(42.22,-2),(43.51,0),(57.32,-.3),(62.39,-1.14),(65.6,-.74),(69.9,.2)])
    steps=read('Steps')
    ride(steps,[(0,0),(19.936,-.38),(23.73,1.23),(31,1.91),(35,1.06),(43,1.5),(44.6,.5),(50.69,.47),
        (55,1.47),(60,.47),(71,2.4),(76.42,1.5),(82.415,-1.48),(84.68,.7),(86.56,.54),(88.872,1.89)])
    sounds=eq(town+sync+steps+machines+read('Bell'),23,0)
    return music,sounds

def measure(src):
    cmd=['ffmpeg','-v','info','-nostdin','-hide_banner','-nostats','-i',str(src),
         '-af','loudnorm=I=-16.2:TP=-1.8:LRA=13:print_format=json','-f','null','-']
    log=subprocess.run(cmd,capture_output=True,check=True).stderr.decode(errors='replace')
    result=json.loads(log[log.rfind('{'):log.rfind('}')+1])
    return {name:float(result['input_'+name]) for name in ('i','tp','lra','thresh')}

def protection(y,ceiling=-1.91):
    # Linked stereo peak detector, 4x oversampling and 7.5 ms lookahead, no change to running time.
    peak=np.zeros(len(y),'f')
    for t in range(0,len(y),rate):
        a=max(0,t-128)
        b=min(len(y),t+rate+128)
        v=signal.resample_poly(y[a:b],4,1,axis=0)
        peak[t:t+rate]=np.abs(v).reshape(-1,8).max(axis=1)[t-a:t-a+rate]
    m=maximum_filter1d(peak,4560,origin=1850)
    needed=np.minimum(1,db(ceiling)/np.maximum(.00001,m))
    smoothed=signal.lfilter([.015],[1,-.985],needed,zi=[.985])[0]
    return smoothed.astype('f')[:,None]

def pcm24(name,x):
    dst=base/'audio'/(name+'.wav')
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0',
         '-af','aresample=osf=s32:output_sample_bits=24:dither_method=triangular_hp','-c:a','pcm_s24le',str(dst)]
    subprocess.run(cmd,input=np.ascontiguousarray(x,dtype='f').tobytes(),check=True)

if __name__=='__main__':
    music,fx=assemble()
    save('Before',music+fx)
    raw=measure(base/'audio/Before.wav')
    print('before',raw,flush=True)
    lift=db(-16.2-raw['i'])
    gain=lift*protection((music+fx)*lift)
    print('max reduction dB',round(20*np.log10(gain.min()/lift),3),'mean',round(20*np.log10(gain.mean()/lift),4),flush=True)
    a=music*gain
    b=fx*gain
    y=a+b
    pcm24('Master',y)
    save('Music',a)
    save('Effects',b)
    pcm24('Overture',music*db(-2.12-20*np.log10(np.abs(music).max())))
    report={'source':raw,'master':measure(base/'audio/Master.wav'),'max_reduction_dB':round(float(-20*np.log10(gain.min()/lift)),3),
            'per_shot_rms_peak_dBFS':{}}
    print('master',report['master'])
    for k,t in start.items():
        n=int(t*rate)
        report['per_shot_rms_peak_dBFS'][k]=level(y[n:n+frames[k]*2000]).tolist()
    (base/'checks/mix_report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
