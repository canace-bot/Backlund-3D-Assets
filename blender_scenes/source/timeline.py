"""The edit is the common timebase for the score, sound effects, masters and NLE."""
from pathlib import Path
import csv
home=Path(__file__).resolve().parents[1]
rate=48000
fps=24
frames=dict(F=168,D=96,G=120,B=96,C=96,H=156,I=168,J=144,K=168,L=180,M=180,A=120,N=168,E=120,O=180)
places=dict(zip(frames,['晨雾与邮政飞空艇','蒸汽站台','贝克兰德邮报','明斯克街15号','尚温的早餐',
    '皇后区','东区','圣乔治区','希尔斯顿区','圣赛缪尔教堂','塔索克河码头','红月下的塔索克河',
    '勇敢者酒吧','高地钟楼','逆走的怀表与片名']))
starts={}
total=0
for shot,n in frames.items():
    starts[shot]=total
    total+=n
start={k:v/fps for k,v in starts.items()}
duration=total/fps

# On the finishing track, each range is relative to the first frame of the next shot.
# Frames outside these ranges come straight from the graded reels.
joins=dict(FD=(-10,27),DG=(-10,10),GB=(-18,25),BC=(-21,23),CH=(-21,10),
           HI=(-16,18),IJ=(-13,13),JK=(-9,21),KL=(-12,12),LM=(-14,17),
           MA=(-7,21),AN=(-22,9),NE=(0,24),EO=(-24,5))
def reels():
    # File stem, source in, timeline in, frame count. Both origins are zero.
    pos=0
    for pair,(i,j) in joins.items():
        a,b=pair
        cut=starts[b]
        yield a,pos-starts[a],pos,cut+i-pos
        yield pair,0,cut+i,j-i
        pos=cut+j
    yield 'O',pos-starts['O'],pos,total-pos

def tc(frame):
    sec,f=divmod(frame,fps)
    mm,s=divmod(sec,60)
    return f'01:{mm:02}:{s:02}:{f:02}'

if __name__=='__main__':
    with (home/'edit/cuts.csv').open('w',encoding='utf-8-sig',newline='') as file:
        w=csv.writer(file)
        w.writerow(['次序','镜头','场景','入点','出点（不含）','时间轴首帧（从0起）','帧数','起始采样','原始宽','原始高'])
        for i,(k,n) in enumerate(frames.items(),1):
            f=starts[k]
            w.writerow([i,k,places[k],tc(f),tc(f+n),f,n,f*2000,*( (2400,1000) if k in 'ABCDE' else (3840,1600) )])
    print(total,duration,start)
    with (home/'edit/Backlund.edl').open('w',encoding='ascii',newline='\r\n') as edl:
        edl.write('TITLE: BACKLUND\nFCM: NON-DROP FRAME\n\n')
        for i,(k,n) in enumerate(frames.items(),1):
            edl.write(f'{i:03}  {k:<8} V     C        {tc(0)} {tc(n)} {tc(starts[k])} {tc(starts[k]+n)}\n')
            edl.write(f'* FROM CLIP NAME: {k}.mov\n\n')
    with (home/'edit/Conform.edl').open('w',encoding='ascii',newline='\r\n') as edl:
        edl.write('TITLE: BACKLUND - FINAL\nFCM: NON-DROP FRAME\n\n')
        for i,(k,src,t,n) in enumerate(reels(),1):
            edl.write(f'{i:03}  {k:<8} V     C        {tc(src)} {tc(src+n)} {tc(t)} {tc(t+n)}\n')
            edl.write(f'* FROM CLIP NAME: {k}.mov\n\n')
