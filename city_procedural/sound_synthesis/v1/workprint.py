from luft import *
src=P.parent/'edit'/'rushes'/'Backlund_workprint_960.mp4'
w=0
r=subprocess.run(['ffprobe','-v','error','-show_entries','stream=index,codec_name,avg_frame_rate,start_time,duration,nb_frames,sample_rate,channels','-of','json',str(src)],capture_output=True)
print(r.stdout.decode())
def read(path):
    v=subprocess.run(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','48000','-ac','1','-c:a','pcm_f32le','-f','f32le','-'],capture_output=True,check=True)
    return np.frombuffer(v.stdout,dtype='<f4')
actual=read(src)
master=read(P/'final'/'Backlund.wav')
times=[11.9,16.60,18.63,26.11,32.0,45.2,59.0,64.65,65.50,71.4,84.62,86.21,88.65,100.9,109.4,113.22,118.5]
for t in times:
    i=round(t*SR)
    a=actual[i-SR:i+SR]
    b=master[i-SR:i+SR]
    r=sg.correlate(a,b,mode='full',method='fft');lag=np.argmax(abs(r))-(len(b)-1)
    corr=max(abs(r))/(np.linalg.norm(a)*np.linalg.norm(b))
    print(t,lag,'samples offset',round(float(corr),4))
print('Measured:',report(src))
frameids=[round(t*24) for t in [11.90,12.46,16.60,18.63,26.11,32.,45.20,59.,64.65,65.5,66.1,71.4,84.62,86.21,88.65,100.9,109.4,113.22,117.5,119.8]]
q="select='"+'+'.join("eq(n,"+str(i)+")" for i in frameids)+"',scale=300:-2,tile=4x5"
ff('-i',src,'-vf',q,'-frames:v','1','-q:v','2',P/'proxy-vs-foley.jpg')

