from compare import *
from pathlib import Path
sets=[('00-Motif',0.,7.7,'旧试样过亮，琴槌咬字像铜管；B 缩弱高次共振，保留弓弦对座的微小时差。'),
      ('01-River',13.7,5.21,'按 p01 的画面中间到偏左运动重排船与桨，A 与画面方向相反。'),
      ('02-Rail',24.93,6.1,'A 的车头横向过宽，B 将汽笛落在 p04 车体附近，轨缝仍可分离。'),
      ('03-Hall',41.24,6.23,'p07 右移壁炉与左侧画布；A 在左侧生火，且画室脚下缺绒面。B 收敛画笔并保留鞋面蹭地。'),
      ('04-Dining',48.98,4.02,'p10/11 反打时银罩由右转左；A 反向且响度盖住桌布。'),
      ('05-Church',52.88,7.87,'p12 是窗外高空，A 足音太近；B 透石低通、单列山墙空气。'),
      ('06-Minsk',63.91,5.91,'p14 是地毯楼梯，A 硬鞋太脆；B 杯盏仍在窗前。'),
      ('07-Lodgers',70.,9.,'p16 的门闩保留，p17 炉火由左移中，p18 纸声由前一镜轻预叠。A 一直偏左。'),
      ('08-Gas',111.25,7.71,'p26 煤袋在右；p27 鸟群先在上空，118.16 才近。A 的翼声太早冲到前景。'),
      ('09-Bridge',121.39,4.85,'p28 在 122.833 已脱离拱底，A 拱反射拖到 125。B 保留尾韵但缩短反射发送时长。'),
      ('10-Turn',133.18,7.94,'A 与 B 保持同一条真实吊车轨迹；B 的弦乐更暗，换班切镜留出远后方链条。'),
      ('11-Shed',142.53,8.73,'保留同一箱体声源：比较琴声与坡板接触，B 的配乐不挤占箱体。'),
      ('12-Clock',169.1,10.72,'两者钟体为同一精修版，保留 A/B 做响度阴性对照；不应听成两种钟。')]
if __name__=='__main__':
    d=P/'paired-review';d.mkdir(exist_ok=True)
    v=[read(P/name/'Embers194.wav') for name in ['candidate_01','candidate_02']]
    report=[]
    for key,a,dur,reason in sets:
        report.append(equal(d/(key+'.wav'),*[seconds(y,a,dur) for y in v],dict(A194='candidate_01',B194='candidate_02',start=a,reason=reason)))
    (d/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    out=['等响对照 / 左右双声道均保留；每项依次 A 版、0.38 秒停顿、B 版。试听不做动态压缩。','以整体等响而非峰值相等为校准：每一对单独测量，观察接近耳边和远离时的动态变化。','']
    for spec,row in zip(sets,report):
        key,t,dur,reason=spec; measured=row['matched']
        out.append('%s.wav   %.3f s 起，单边 %.3f s，A %.2f / B %.2f LUFS。'%(key,t,dur,measured[0]['input_i'],measured[1]['input_i']))
        out.append(reason+'\n')
    (d/'试听说明.txt').write_text('\n'.join(out),encoding='utf-8-sig')
    print('max difference',max(abs(x['matched'][0]['input_i']-x['matched'][1]['input_i']) for x in report))
