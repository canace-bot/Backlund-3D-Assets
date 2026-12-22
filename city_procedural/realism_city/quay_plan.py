from check import *
from PIL import ImageDraw
from coal import river
W,H=1660,544
X=521.;Y=-23.;f=4.
def xy(v):
    x,y=v[:2];yu=river(x)-52.-y
    return (int((x-X)*f),int((yu-Y)*f))
def draw():
    pil=Image.new('RGB',(W,H),'#232829');d=ImageDraw.Draw(pil)
    d.rectangle((0,0,W,(-Y)*f),fill='#223F4E')
    for name,ss,raw in groups():
        cnt=0
        if name in ('bk_minsk_r','bk_queen','bk_station','bk_station_link','bk_hall_r'):continue
        col={'core':'#7B6961','detail':'#444A43','bk_arch':'#BB7A44','bk_quaylife':'#578C82','bk_wharf_r':'#AB6991'}.get(name,'#6D615F')
        for k,inst in enumerate(ss):
            if not len(inst):continue
            x,y,z=inst[:,:3].T;r=river(x)-52-y
            hspan=np.abs(inst[:,5])+np.abs(inst[:,8])+np.abs(inst[:,11])
            ok=(x>X-24)&(x<X+W/f+24)&(r>Y-24)&(r<Y+H/f+24)&(z-hspan*.5<3.3)&(z+hspan*.5>.074)
            for a in inst[ok]:
                u,v,w=a[3:12].reshape(3,3)*np.asarray([[.5,.5,.5],[1.,1.,1.],[1.,1.,.5],[1.,1.,.5],[1.,1.,1.]])[k][:,None]
                pt=a[:3]
                if abs(w[2])<max(abs(u[2]),abs(v[2])):
                    if abs(u[2])>abs(v[2]):u=w
                    else:v=w
                pts=[xy(pt+b*u+c*v) for b,c in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                d.polygon(pts,fill=col);cnt+=1
        if cnt:print(name,cnt)
    for j in range(540,940,20):
        x=(j-X)*f;d.line((x,0,x,H),fill='#536160');d.text((x+2,22),str(j),fill='#FFCF79')
    for j in range(-20,110,10):
        y=(j-Y)*f;d.line((0,y,W,y),fill='#4E6059');d.text((6,y+2),str(j),fill='#F6BD6B')
    for key in ['Wharf tally line','Station to freight gate']:
        d.line([xy(p) for p in paths()[key]],fill='#F6DB70',width=3)
    pil.save(PROJECT/'review'/('quayPlan'+sys.argv[1]+'.png'))
if __name__=='__main__':draw()
