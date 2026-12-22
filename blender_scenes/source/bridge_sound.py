"""Local J and L cuts on the stereo effects stem. The music and all sync cues stay in place."""
import csv,json
from acoustics import *
from master_sound import ride,pcm24,measure

fx=read('Effects')
music=read('Music')
events=[]
# Let the incoming locations have depth before the closest sounds take over.
ride(fx,[(0,0),(6.53,0),(7.04,-1.87),(7.71,0),(10.18,0),(10.77,-1.67),(11.24,0),
    (15.88,0),(16.21,-2.54),(16.89,0),(19.19,0),(19.75,-1.9),(20.19,-1.31),(20.88,0),
    (29.88,0),(30.57,-.91),(31,0),(43.16,0),(43.56,-.84),(44.2,0),
    (49.72,0),(50.46,-2.74),(50.95,0),(58.1,0),(65.57,-.45),(65.94,0),
    (69.49,0),(70.16,-2.1),(70.62,-1.43),(71.48,0),
    (77.1,0),(77.624,-3.22),(78.27,0),(82,0),(82.523,-.95),(82.91,0)])

def lay(name,t,src,gain,band,fade,pos=0):
    y=eq(src,*band)
    if isinstance(pos,tuple):pos=np.linspace(*pos,len(y))
    y=balance(y,pos)
    y=edge(at_level(tame(y,4.9),gain),*fade)
    place(fx,t,y)
    events.append((round(t*rate),len(y),name,gain))

def tail(name,at,span,room,gain,lo,hi):
    y=fx[round((at-span)*rate):round(at*rate)].copy()
    y=reflect(edge(y,.14,.03),room)
    lay(name,at-span,y,gain,(lo,hi),(.29,.74))

lay('平台蒸汽',6.145,field(574786,15.34,2.19),-31.4,(238,5188),(.928,.924),(.317,-.043))
tail('站棚内轮轨余响',10.94,.67,'stage',-36,64,2047)
lay('传动轮',10.46,field(480042,31.28,1.38),-29.8,(47,670),(.59,.66),(.42,-.07))
lay('印张翻过',15.746,speed(stem('06d-cast-iron-and-paper',75.654,.669),.898),-34.1,(332,7124),(.15,.343),(.11,-.33))
lay('门前小雨',15.19,field(398626,67.413,1.80),-32.6,(291,5109),(.78,.86))
# The same rain moves behind the window, losing top end as we enter the house.
rain=field(398626,123.61,2.28)
u=np.clip((length(rain)-.28)/1.26,0,1)[:,None]
rain=rain+u*u*(3-2*u)*(eq(rain,0,853,3)-rain)
lay('门厅到窗后',19.137,rain,-30.3,(122,5138),(.736,1.087),(-.09,.24))
lay('茶桌与花园',23.09,field(236980,22.86,2.22),-34.1,(160,4016),(.942,.98),.439)
lay('喷泉接屋檐',29.893,field(181890,26.882,1.51),-35.8,(411,7061),(.414,.726),(.55,.43))
lay('穿过砖墙的机声',36.53,field(832099,63.73,1.807),-30.7,(44,538),(.718,.855),.12)
lay('泄压接阵雨',42.864,field(574786,19.336,1.793),-32.7,(289,5277),(.56,.811),(.449,-.174))
tail('街口最后的落蹄',50.51,.84,'nave',-36.2,115,2248)
lay('近处衣料',50.204,field(816018,2.223,.701),-31.56,(379,5810),(.237,.317),(.554,-.58))
lay('拱廊外的雨',50.018,field(398626,266.187,1.77),-33.2,(120,1646),(.45,.846),-.18)
tail('教堂脚步余响',57.955,.93,'nave',-40.4,107,2730)
lay('河面与穹顶',57.085,field(561815,76.41,2.107),-34.6,(62,1877),(.842,1.016))
lay('擦过缆绳',65.386,speed(stem('11b-rope-and-winch',127.846,1.07),.86),-31.97,(80,3416),(.273,.556),(.616,-.63))
lay('河浪渐远',69.648,field(758858,26.737,1.923),-29.8,(101,1710),(.613,.899),.39)
lay('酒吧屋檐',69.449,field(428605,31.9,1.854),-34.11,(324,6389),(.868,.87),-.298)
lay('高处的风',76.77,stem('13a-roof-air',166.92,1.834),-32.33,(56,2601),(.744,.834),.12)
lay('雨从脚下远去',76.886,field(398626,27.66,1.48),-32.7,(161,5218),(.589,.706),.096)
# Continue the real five-beat escapement into the reflection, barely audible under the bell.
for i in (2,1):
    y=field(847217,(14.49 if i==2 else 14.288)-.037,.166)
    lay('表镜中的擒纵',82.5-(i+.23)/5-.037/.981,speed(y,.981),-36.61-3.22*i,(387,6730),(.012,.037))

save('Continuity',fx)
pcm24('Print',music+fx)
with (base/'edit/bridges.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f)
    w.writerow(['开始采样','采样数','过渡声','渐入渐出前 RMS dBFS'])
    w.writerows(sorted(events))
result=measure(base/'audio/Print.wav')
print(len(events),result,flush=True)
(base/'checks/transition_mix.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
