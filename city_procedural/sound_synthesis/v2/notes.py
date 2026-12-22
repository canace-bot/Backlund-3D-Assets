from luft import *
import csv,zipfile
out=P/'final'
stats=json.loads((out/'audit.json').read_text())
main=stats['master_readback'];aac=stats['aac_readback']
suite=json.loads((out/'suite.json').read_text())
street=json.loads((P/'inserts'/'readback.json').read_text())
names=[
('红月下的城','旧琴第一音 0.35，远钟 0.69。俯冲时风从低处的铁鸣变成细雨。'),
('塔索克河大船','左右明轮每 0.44 秒入水。汽笛 15.3625，短答 17.535。'),
('铁棚站台','21.421 座架受力；21.818 起，听见棚下钟摆每半秒一动。'),
('双声汽笛','机车近笛 24.83125、26.7978125。轮缘在第二声过后向远处退。'),
('西区大道','右侧车轮溅水约 33.72，煤气火苗在另一边发颤。'),
('宅邸车道','36.91 一点轮辋水声。马车由前景退开。'),
('送货侧门','红边布料轻响，41.9167 铜铃短震，听点暂时留在门口。'),
('教堂飞扶壁','42.94 大钟先到画面一步，45.37、47.64 两侧答钟。'),
('拱廊里的信','51.358 笔尖触纸。脚步和纸角声移向两侧，不接到空椅上。'),
('明斯克街外','继续沿路走，细雨隔着窗玻璃变暗。'),
('书房空椅','57.28 木地板受力；58.442 隔间瓷杯碰碟。椅前不添写字的人。'),
('无名事务所门前','门缝低鸣，63.20 锁舌轻震；门保持关闭。'),
('东区街坊','几组不同步的鞋底、晾衣绳与风掀布边。'),
('穿过砖拱','71.65 近墙回声放开。水泵比盆沿先到，雨点随之移向院子两侧。'),
('共用水泵与木盆','72.372 湿布压住锌棱，回程轻，余水晚停。'),
('双红边洗衣包','75.988 布角拂过。旧琴再弹 E、B、C 三个音。'),
('厂房阀门','活塞、旧齿和管道。79.8225 远阀，83.625 近阀，85.7625 余汽。'),
('煤铺','脚步穿过机器的尾响，音乐从低弦减到短短两音。'),
('灯灭与黑翼','91.625 回火；92.0917 熄灭。空出片刻，约 93.0833 成群掠过。'),
('桥洞下方','99.07 至 99.70，水声收窄；桥腹的短反射向两侧返回。'),
('渡船与石阶','102.837 船抵护舷。104.456 登阶方向传来轻纸响。'),
('吊机','绞盘链节和吊钩，货物落在潮湿的木梁上。'),
('收工','108.483 货单压印；109.894 冷壶碰柜，盖沿弹跳。'),
('手推车','111.856 麻绳勒住干布，铁轮回震。三音动机跟着布包走。'),
('茶具下的白布','114.45 绳声变轻；115 秒左右瓷器从屋内传来。三音升高八度。'),
('等客马车','蹄声由路边转进中景，下一辆车的轮轴先入。'),
('湿石路','118 秒起，三拍跑步每半秒一轮：0、0.125、0.25 秒着地，再腾空。'),
('升到屋脊上空','轮声滑走。高弦、旧琴和闷音铜管托起这一段。'),
('钟楼','135.259 和 136.8 两次远钟；138.2625 正面大钟，141.041 回答。'),
('雾中暗纹','约 146.43 气流收紧，147.45 至 148.58 几乎只剩薄风。'),
('回望贝克兰德','钢琴回到 C、B、G，以 E 解开升 D。156.94 起自然退入静音。')]
sheet=out/'picture-map.json'
if not sheet.exists():sheet.write_text((P.parent/'edit/rushes_v2/sheet.json').read_text(encoding='utf-8'),encoding='utf-8')
j=json.loads(sheet.read_text(encoding='utf-8'))
assert len(j['pieces'])==len(names)==31 and j['frames']==3816 and j['fps']==24
with (P/'cue-sheet.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(('段落','分镜','入点秒','出点秒(不含)','首帧','尾界帧(不含)','本片世界时钟入点','本片世界时钟出点','场景','声音与动作'))
    for i,(row,(name,desc)) in enumerate(zip(j['pieces'],names),1):
        w.writerow((row['beat'],i,row['start'],row['end'],row['first'],row['last'],row['t0'],row['t1'],name,desc))
text=f"""《雾都余烬》｜贝克兰德
159 秒，16 段，31 个镜头。24 fps，3,816 帧。声音：48 kHz，24 位双声道，7,632,000 个采样帧。

怎么听
先听一包洗过的白布。东区的搓板上，它湿得发沉。到了货栈，声音变成麻绳绷紧和铁轮轻跳。切到宅邸的茶桌，水和车都消失了，瓷器下只剩很轻的布角声。旧琴跟了它一路，最后把 E、B、C 三个音升高八度。
水轮、火车连杆和马蹄先后来掌管速度。小铜铃刚落，大钟就把门口的几步路推远成整片屋顶。灯灭时，听一听第一双翅膀从哪边来。
所有乐器与拟音都由本地算法合成。没有对白、歌手、旁白、外部采样或实地录音。空间位置与画外动作来自本片场景设计。两段较静的地方是有意保留的：书房的空椅，和结尾薄雾里的一秒多钟。

本地文件
final/Backlund.wav：影片母带。final/Embers.flac：同版无损压缩，已逐采样比对。
final/Embers-Suite.flac：独立配乐《双线与钟塔》。只保留钟、旧琴、弦乐、簧风琴与铜管，按乐句重平衡。{suite['loudness']['input_i']:.2f} LUFS，真峰值 {suite['loudness']['input_tp']:.2f} dBTP。
final/Embers-Suite.m4a：同一独立配乐的 224 kb/s AAC 便携版。
final/01 至 12：同步分轨，推子各置 0 dB 同步相加可还原影片母带，勿再叠母带。
01 风雨，02 河面与汽船，03 铁路，04 马车与鞋底，05 工厂与货栈，06 煤气、门与鸟，
07 钟楼，08 旧琴，09 弦乐，10 簧风琴与铜管，11 室内及洗衣，12 站台及渡口货运。
cue-sheet.csv：全片分镜声音表。inserts/geographic-cues.csv：16 段可移位拟音的位置、片内时间和用法。
NOTES.txt：街声地图。inserts/source.zip：独立拟音工程。Embers-Source.zip：重建全片声音的源码和参考检查记录。
final/transport.m4a 及 final/phone.wav 仅供压缩与手机听感检查，不是交付片。

回读
母带 {main['input_i']:.2f} LUFS，LRA {main['input_lra']:.1f} LU，真峰值 {main['input_tp']:.2f} dBTP。
影片声音 AAC 回读 {aac['input_i']:.2f} LUFS，LRA {aac['input_lra']:.1f} LU，真峰值 {aac['input_tp']:.2f} dBTP。
折叠单声道 {stats['fold_db']:.2f} dB；手机频带 RMS {stats['phone_db']:.2f} dBFS；12 分轨相加残差 {stats['sum_resid_dBFS']:.2f} dBFS。
AAC 对母带 {len(stats['transport_sync'])} 个窗口均为 0 采样延迟。这项是编码回读，不代替最终成片的画面核验。
母带 SHA256：{stats['sha256']}

重建
Python 3.9、NumPy 1.26.0、SciPy 1.11.3、FFmpeg。建议先解压到空目录再顺序执行。
py -3.9 -B make.py inserts
py -3.9 -B audit.py inserts
py -3.9 -B mix.py --out replay --rebuild --stems --lossless
py -3.9 -B suite.py replay
py -3.9 -B check.py replay
"""
(P/'README.txt').write_text(text,encoding='utf-8-sig')
with zipfile.ZipFile(P/'Embers-Source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for fn in ['README.txt','NOTES.txt','cue-sheet.csv','luft.py','rain.py','street.py','score.py','parts.py','mix.py','suite.py','check.py','grain.py','district.py','places.py','make.py','audit.py','notes.py','inserts/geographic-cues.csv','inserts/geographic-cues.json','inserts/readback.json','final/picture-map.json','final/suite.json','final/audit.json','final/mix.json']:
        z.write(P/fn,fn)
print('Source archive',sha(P/'Embers-Source.zip'))
