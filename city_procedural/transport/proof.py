from bk_transit import *
from studio import Stage
def check(label,ts):
    w=832;h=w*9//16
    s=Stage(w,h,None,0)
    panel=Image.new("RGB",(1536,288*((len(ts)+2)//3)))
    for j,t in enumerate(ts):
        start=time.perf_counter()
        im=s.draw(t)
        im.save(TROOT/(label+f"_{t:05.2f}.jpg"),quality=95,subsampling=0)
        a=im.resize((512,288),Image.Resampling.LANCZOS)
        ImageDraw.Draw(a).text((6,5),f"{t:.2f}",fill='white',stroke_width=1,stroke_fill='black')
        panel.paste(a,((j%3)*512,(j//3)*288))
        print(t,round(time.perf_counter()-start,2),flush=True)
    panel.save(TROOT/(label+'.jpg'),quality=95,subsampling=0)
if __name__=='__main__':
    check(sys.argv[1],list(map(float,sys.argv[2:])) if len(sys.argv)>2 else [9.,11.7,14.,16.5,19.8,21.5,25.8,28.9,30.3,82.5,84.7,85.9,86.5,87.7,89.9])

