"""Registration and local, reversible sky radiance test. Native off/on in one scene, same camera and materials."""
from cut import *
from doppel import cameras
from PIL import Image, ImageDraw
import hashlib
def run(tag):
    calibrate()
    st=World(3840,2160,quality=1)
    steps=[cameras()[2],cameras()[4],cameras()[7],('shared yard',camera_at(2202)),('in warehouse',camera_at(3534))]
    pq=PROJECT/'review'/'proofs'
    small=Image.new('RGB',(1344,378*len(steps)))
    pixels=Image.new('RGB',(1344,324*len(steps)))
    metadata=[]
    for i,(label,c) in enumerate(steps):
        info={'name':label,'index':i,'eye':c.eye.tolist(),'focus':c.focus.tolist(),'t':c.t,'fl':c.fl,'passed':[]}
        for j in range(2):
            st.canyon=j
            im=st.view(c)
            xy=[(1310,990),(2010,990),(1320,1030),(1900,940),(1520,1250)][i]
            src=im.crop((xy[0],xy[1],xy[0]+672,xy[1]+324))
            path=pq/f'{tag}-{i}-{j}.jpg';im.save(path,quality=97,subsampling=0)
            with Image.open(path) as h:h.load();assert h.size==(3840,2160)
            pixels.paste(src,(672*j,324*i));small.paste(im.resize((672,378),Image.Resampling.LANCZOS),(672*j,378*i))
            ImageDraw.Draw(small).text((672*j+8,378*i+8),f'{i}: {label}, {j}',fill='#F5D7B3',stroke_width=1,stroke_fill='#17181b')
            info['passed'].append(dict(canyon=j,path=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),meanRGB=np.mean(np.asarray(im),axis=(0,1)).round(2).tolist()))
        print(label,info['passed'][0]['meanRGB'],info['passed'][1]['meanRGB'],flush=True)
        metadata.append(info)
    small.save(pq/(tag+'-pair.jpg'),quality=94,subsampling=0)
    pixels.save(pq/(tag+'-pixel.png'))
    (pq/(tag+'.json')).write_text(json.dumps(metadata,indent=2))
if __name__=='__main__':run(sys.argv[1])
