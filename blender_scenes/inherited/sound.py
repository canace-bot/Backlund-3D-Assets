"""Short independent cue mixes from the original 48 kHz sessions."""
import sys, wave, json, subprocess
from pathlib import Path
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'.support'))
import numpy as np
from scipy import signal
tracks=base.parent/'Backlund_20261213/realism_city/sound'
rate=48000

def stem(name,at,seconds):
    if '-' in name:
        p=tracks/'handles'/name
        offset=json.loads(p.with_suffix('.json').read_text(encoding='utf8'))['start_sample']
    else:
        p=tracks/'candidate_02'/name
        offset=0
    with wave.open(str(p.with_suffix('.wav')),'rb') as src:
        assert (src.getsampwidth(),src.getframerate(),src.getnchannels())==(3,rate,2)
        src.setpos(round(rate*at)-offset)
        raw=src.readframes(round(seconds*rate))
    v=np.frombuffer(raw,np.uint8).reshape(-1,3).astype(np.int32)
    return ((v[:,0]<<8)+(v[:,1]<<16)+(v[:,2]<<24)).reshape(-1,2).astype('f')/(2**31)

def level(x):
    return np.round(20*np.log10([np.sqrt(np.mean(x*x))+1e-9,np.abs(x).max()+1e-9]),1)

def edge(x,left,right):
    for o,duration in [(x,left),(x[::-1],right)]:
        n=round(rate*duration)
        o[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
    return x

def field(number,start,duration):
    cmd=['ffmpeg','-nostdin','-v','error','-ss',str(start),'-i',str(base/'assets/field'/f'{number}.mp3'),
         '-t',str(duration),'-ar',str(rate),'-ac','2','-f','f32le','pipe:1']
    return np.frombuffer(subprocess.check_output(cmd),'f').reshape(-1,2)

def write(shot,x):
    print(shot,round(len(x)/rate,2),level(x))
    with wave.open(str(base/'renders'/(shot+'.wav')),'wb') as w:
        w.setparams((2,3,rate,0,'NONE',''))
        raw=np.rint(8388607*x).astype('<i4',order='C').view('u1').reshape(-1,4)[:,:3]
        w.writeframes(raw.tobytes())

def mix(shot):
    at,dur,levels={
        'A':(12.75,5,[-8.1,4.43,-7.3,-5.1]),
        'B':(60.84,4,[-4,.65,-5.8,None]),
        'C':(66.28,4,[1.5,1,-9.1,None]),
        'D':(23.19,4,[None,-.48,-13.6,-9.6]),
        'E':(170.75,5,[1,None,.2,-3.1])
    }[shot]
    x=np.zeros((dur*rate,2),'f')
    for track,db in zip(['Environment','Music','Foley','SFX'],levels):
        if db is None:continue
        y=stem(track,at,dur)
        if shot=='C' and track=='Foley':
            edge(y[:int(3.78*rate)],0,.38)
            y[int(3.78*rate):]=0
        if shot=='B' and track=='Environment':edge(y,.49,.14)
        if shot=='A' and track in ('Foley','SFX'):
            # The new shot passes left to right.
            y=y[:,::-1]
        x+=y*10**(db/20)
    if shot=='A':
        t=np.arange(len(x))/rate
        pan=np.linspace(-.284,.201,len(x))
        paddles=field(481793,13.91,5)
        paddles=signal.sosfilt(signal.butter(2,[64,3040],'bandpass',fs=rate,output='sos'),paddles,axis=0)
        # Pressure from the twelve paddle buckets reaches the quay in succession.
        pulse=.94+.157*np.cos(12*4.263*(t-.297))
        x+=paddles*np.sqrt(np.column_stack((1-pan,1+pan)))*(.405*pulse)[:,None]
        pier=field(758858,33.71,5).mean(axis=1)
        pier=signal.sosfilt(signal.butter(4,[58,1740],'bandpass',fs=rate,output='sos'),pier)
        x+=pier[:,None]*[1.18,.73]*np.interp(t,[0,1.4,2.3,5],[4.42,3.65,1.76,.65])[:,None]
    if shot=='B':
        iron=stem('06c-shared-door',70.047,1.62)
        iron=signal.resample_poly(iron,7,5,axis=0)
        n=round(1.65*rate)
        x[n:n+len(iron)]+=edge(iron,.09,.172)*2.03
        x+=stem('04e-avenue-rain',33.47,4)*np.linspace(3.29,1.54,len(x))[:,None]
    if shot=='C':
        esc=signal.resample_poly(stem('14a-escapement',169.056,1.),2,5,axis=0)
        ticks=np.tile(edge(esc,.012,.026),(10,1))
        x+=ticks*np.linspace(2.35,1.17,len(x))[:,None]
        rain=stem('04e-avenue-rain',33.82,4)
        x+=signal.sosfilt(signal.butter(3,1320,fs=rate,output='sos'),rain,axis=0)*1.96
    if shot=='D':
        # Two alternating cylinder vents, four exhaust beats per turn of the drivers.
        t=np.arange(len(x))/rate
        beat=6.19*2/(np.pi*.841)
        exhaust=signal.resample_poly(field(277497,22.605,2.1),round(9100/beat),1000,axis=0)[:len(x)]
        exhaust=signal.sosfilt(signal.butter(2,1300,fs=rate,output='sos'),exhaust,axis=0)
        hiss=field(574786,19.087,4).mean(axis=1)
        hiss=signal.sosfilt(signal.butter(2,341,'highpass',fs=rate,output='sos'),hiss)
        pan=np.interp(t,[0,1.6,2.6,3.4,4],[.06,.14,.238,.383,.552])
        air=hiss*(.718-.202*np.cos(np.pi*beat*t))
        live=exhaust*.667+air[:,None]*np.column_stack((1-pan,1+pan))
        # Time, camera distance, image position and axle coordinate from D.blend.
        hits=json.loads((base/'assets/field/rail.json').read_text())
        contact=edge(stem('11d-brake-wheels-and-shed',142.633,.173),.004,.046)
        ring=edge(stem('03b-platform-and-bogies',24.238,.132),.004,.067)
        low=signal.sosfilt(signal.butter(2,910,fs=rate,output='sos'),contact,axis=0)
        low[:len(ring)]+=ring*.376
        rail=field(578759,13,2.96).mean(axis=1)
        for i,(at,dist,pos,axle) in enumerate(hits):
            j=round(([.681,1.011,1.689,2.146,2.387][i%5]-.014)*rate)
            clack=edge(rail[j:j+len(low),None].copy(),.012,.109)
            sample=low+.747*clack
            n=round((at+dist/343-.012)*rate)
            pan=np.clip(1.16*(pos-.5),-.67,.67)
            volume=(5.405/dist)*(.91+.133*np.cos(6.8*axle))
            live[n:n+len(low)]+=sample*np.sqrt([1-pan,1+pan])*volume
        reflected=signal.sosfilt(signal.butter(2,3090,fs=rate,output='sos'),live,axis=0)
        x+=live
        for n,gain in [(1770,.201),(3133,.148),(5197,.082)]:
            x[n:]+=reflected[:-n,::-1]*gain
    if shot=='E':
        flock=edge(stem('09c-wing-flock',116.43,2.49),.417,.359)
        flock=signal.sosfilt(signal.butter(2,4920,fs=rate,output='sos'),flock,axis=0)
        pan=np.linspace(-.34,.667,len(flock))
        x[-len(flock):]+=flock*.463*np.column_stack((1.-pan,1.+pan))
    x=signal.sosfilt(signal.butter(2,27,'highpass',fs=rate,output='sos'),x,axis=0)
    edge(x,.084 if shot!='B' else .156,.287 if shot!='E' else .548)
    gain={'A':1.097,'B':1.158,'C':1.34,'D':.978,'E':.94}[shot]
    y=x*gain
    pk=np.abs(signal.resample_poly(y,3,1,axis=0)).max()
    write(shot,y*min(1,.757/pk))

if __name__=='__main__':
    for shot in sys.argv[1:]:mix(shot)

