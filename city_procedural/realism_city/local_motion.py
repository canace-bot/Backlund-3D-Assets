"""Native-time short motion proofs for internal occupancy review. No chapter-length render or titles."""
from cut import *
import subprocess,hashlib,time
def go(tag,ids,w):
    h=w*9//16
    calibrate()
    st=World(w,h,quality=0)
    board=Image.new('RGB',(4*376,len(ids)*2*229),'#171D21');dr=ImageDraw.Draw(board)
    meta=[]
    for j,k in enumerate(ids):
        shot=L[k];out=OUT/(tag+f'-{k:02d}.mp4')
        frames=range(shot['first'],shot['last'])
        key=[0]+[int(x) for x in np.linspace(.124,.862,6)*len(frames)]+[len(frames)-1]
        cmd=['ffmpeg','-loglevel','error','-nostdin','-y','-f','rawvideo','-pix_fmt','rgb24','-framerate','24','-s:v',f'{w}x{h}','-i','pipe:0','-an','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-threads','3','-crf','15','-preset','veryfast','-g','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(out)]
        t=time.time();p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for i,f in enumerate(frames):
            cam=camera_at(f);a=st.view(cam,bytes_out=True);p.stdin.write(a)
            if i in key:
                idx=key.index(i)
                x=idx%4*376;y=(j*2+idx//4)*229
                im=Image.frombytes('RGB',(w,h),a).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                board.paste(im.resize((376,211),Image.Resampling.LANCZOS),(x,y))
                dr.text((x+2,y+213),f"{shot['name']}   {f/24.:.3f} s",fill='#DCBF8F')
        p.stdin.close();assert p.wait()==0
        subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',str(out),'-f','null','-'],check=True)
        item=dict(shot=k,file=out.name,frame_count=len(frames),width=w,height=h,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),seconds=time.time()-t)
        meta.append(item);print(item,flush=True)
        board.save(OUT/(tag+'.jpg'),quality=94)
        (OUT/(tag+'.json')).write_text(json.dumps(meta,indent=2),encoding='utf8')
if __name__=='__main__':go(sys.argv[1],[int(x) for x in sys.argv[3:]],int(sys.argv[2]))
