from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent/'review';Q=P/'proofs'
def pair(legacy,new,rects):
    W,H=604,375
    board=Image.new('RGB',(2*W+3,len(rects)*(H+24)),'#161D1A')
    brush=ImageDraw.Draw(board)
    for i,(f,x,y,label) in enumerate(rects):
        for j,tag in enumerate((legacy,new)):
            path=Q/(tag+f'-{f:02d}.jpg')
            with Image.open(path) as im:
                assert im.size==(3840,2160)
                x0=j*(W+3);y0=i*(H+24)
                board.paste(im.crop((x,y,x+W,y+H)),(x0,y0))
                brush.text((x0+6,y0+H+4),label+'  |  '+tag+f'  1:1  ({x},{y})',fill='#ECDABF')
    board.save(Q/(new+'-pixels.jpg'),quality=96,subsampling=0)
def match(tag):
    pair('base4k',tag,[(0,2138,844,'Clerk sash'),(1,2380,868,'Back court'),(3,2192,1068,'Communal'),(2,1260,945,'Return')])
    xx=648;yy=xx*9//16
    board=Image.new('RGB',(xx*2+3,3*(yy+21)),'#131916')
    draw=ImageDraw.Draw(board)
    for j,lab in enumerate(('base4k',tag)):
        for i,f in enumerate([0,1,4]):
            im=Image.open(Q/(lab+f'-{f:02d}.jpg'));assert im.size==(3840,2160)
            pos=(j*(xx+3),i*(yy+21));board.paste(im.resize((xx,yy),Image.Resampling.LANCZOS),pos)
            draw.text((pos[0]+5,pos[1]+yy+2),['Clerk','Courts','Quay'][i]+'  |  '+lab+'  3840x2160',fill='#DBC7A4')
    board.save(Q/(tag+'-pair.jpg'),quality=95)
if __name__=='__main__':
    import sys
    match(sys.argv[1] if len(sys.argv)>1 else 'run4k')
