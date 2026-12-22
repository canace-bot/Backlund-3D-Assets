from compare import *
import math
if __name__=='__main__':
    D=P/'first-review'
    for key,a,d in [('Bell',169.,9.),('Bridge',119.,6.6),('Wash',92.5,3.5),('Whistles',25.,5.6)]:
        equal(D/(key+'-refined.wav'),seconds(D/(key+'.wav'),d+.38,d),source(a,a+d),dict(A194='first',B194='refined'))
    out={}
    for room in ('bronze','under','river','shed','narrow','hall','nave'):
        b=Clip('probe',0,0,1,room)
        i=round(-b.at*S)
        b.audio[i,0]=b.audio[i,1]=.70711
        x=b.roomize(room,b.audio)[i:]
        p=(x*x).sum(1);tail=np.cumsum(p[::-1],dtype='d')[::-1]
        d=10*np.log10(1.e-24+tail/tail[0])
        arrival=np.argmax(p>np.max(p)*1.e-5)/S
        t60=2*(np.argmax(d<-35)-np.argmax(d<-5))/S
        out[room]=dict(first_ms=round(arrival*1000,2),strongest_ms=round(np.argmax(p)*1000/S,2),rt30_extrapolate_s=round(t60,3),wet_dB=round(db(rms(x)/rms(b.audio[i:])),2),wet_after_200ms=round(d[9600],2))
    (D/'chambers.json').write_text(json.dumps(out,indent=2))
    print(out)
