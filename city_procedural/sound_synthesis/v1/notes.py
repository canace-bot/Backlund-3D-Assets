from pathlib import Path
from luft import *
import csv, zipfile
out=P/'final'
stats=json.loads((out/'audit.json').read_text())
main=stats['master_readback']; aac=stats['aac_readback']
entries=[
(0,8,'穿雾见红月','0.35 琴键落下，0.69 远钟；镜头下降时，风中的中频和雨丝浮现。'),
(8,16,'塔索克河与蒸汽船','明轮每 0.32 秒拍水，11.90 汽笛充压抬升，13.48 短促应答。'),
(16,24,'蒸汽机车穿城','16.60、18.63 两次更高的汽笛，双轮缘和连杆错拍，随后铁轮擦过弯道。'),
(24,32,'西区与皇后区煤气灯','炉火、雨水、远近轮辋和石面马蹄，旧琴回到三拍子。'),
(32,40,'教堂尖塔和彩窗','主钟提前 0.06 秒入画，34.37、36.64 另两口钟从两侧回应，留长尾。'),
(40,46,'无名安保事务所','七次湿鞋落地，雨点离镜头很近。45.20 门环微响，门始终不打开。'),
(46,54,'东区晾衣巷','布面掀动、晾衣绳和挂钩、两侧近远脚步在窄巷里交错。'),
(54,62,'工厂烟囱和阀门','活塞、偏心齿、铜管，55.62 远阀；59.00 近阀开启；60.90 余汽。'),
(62,68,'煤气灯熄闪与鸦群','64.25 灯芯开始回火，64.65 熄灭，短暂抽空；65.50 群翼掠过。'),
(68,75,'穿桥洞与倒影','71.20 至 71.85 进入石拱下方，音乐收窄，水滴与短反射绕到两侧。'),
(75,82,'码头仓库和吊机','绞盘、松紧不同的链节和落在湿木板上的货物；吊钩分布在镜头右侧。'),
(82,90,'追随夜行马车','每 0.50 秒一轮三拍跑步，0、0.125、0.25 秒着地，随后腾空。轴在右，马蹄偏左。'),
(90,98,'从街道升至红月','马车向后滑开，雨声变细，高声部弦乐托起旧琴，四音动机重新出现。'),
(98,106,'钟楼与教堂群','98.23、99.60 远钟；100.90 正面大钟；103.37 余音交叠。'),
(106,113,'薄雾里的象征性暗纹','109.40 暗纹到来，呼吸形气流收紧；111 秒后只留下几乎听不见的风。'),
(113,120,'回望贝克兰德','113.22 旧琴再现，最后一音由升 D 转为 E。117.94 后自然收束，尾帧静音。')]
with open(P/'cue-sheet.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['镜头','入点秒','出点秒（不含）','起始帧 24fps','结束帧（不含）','画面','声音'])
    for i,(a,b,name,cues) in enumerate(entries,1):w.writerow([i,a,b,24*a,24*b,name,cues])
text=f"""《雾都余烬》  |  贝克兰德 · 声音本
120 秒  /  24 fps，2,880 帧  /  48 kHz，24 位双声道，5,760,000 个采样帧

同一架旧琴反复问着同一个问题。片头是 C、B、G、升 D，结尾把悬而未决的升 D 换成 E。
前三个场景没有铺鼓。水轮、火车连杆和马车脚步轮流掌管速度。教堂的余音还没有散尽，
镜头已经降到离门环只有几步的地方。灯灭时让空气空掉一瞬，最后把整座城藏进薄雾，等琴声再回来。

乐器、钟、气流、机器、鸟、蹄、鞋、雨滴都是本地算法合成。没有对白、歌手、录音素材或外部音源。
旧琴用非整倍泛音和失谐弦列；弦乐给每把琴独立的弓压与微颤；簧风琴与闷音铜管分别塑形。
钟声由成对偏频的钟体振型发声。石拱、砖巷和钟塔使用不同长度的反射与扩散尾音。详细时点见 cue-sheet.csv。

播放与编辑
final/Backlund.wav 是影片合成母带。final/Embers.flac 是同一混音的无损压缩版，已逐采样比对。
final/Embers-Suite.flac 是两分钟独立聆听版《钟塔与室内乐》，仅钟声、旧琴、弦乐、簧风琴及铜管，去除其他环境音，按乐句重配音量。\n该版本为 24 位无损 FLAC，−16.90 LUFS，LRA 7.0 LU，−3.01 dBTP。\nfinal/01 至 10 是场景起点对齐的分轨。全部以 0 dB 增益原位相加即可还原混音，勿再叠加母带。
01 风雾与雨，02 塔索克河与汽船，03 火车，04 蹄声、车轮和湿鞋，05 工厂与码头，
06 门、煤气灯、晾衣和鸦群，07 群钟，08 旧琴，09 弦乐，10 簧风琴与铜管。
final/transport.m4a 是 192 kb/s AAC 校验版。final/phone.wav 是片段拼接的单声道频带试听，不是正片。

检查
母带 {main['input_i']:.2f} LUFS，LRA {main['input_lra']:.1f} LU，真峰值 {main['input_tp']:.2f} dBTP。
AAC 回读 {aac['input_i']:.2f} LUFS，LRA {aac['input_lra']:.1f} LU，真峰值 {aac['input_tp']:.2f} dBTP。
折叠单声道 {stats['fold_db']:.2f} dB；205 至 6150 Hz 频带 RMS {stats['phone_db']:.2f} dBFS；
十条分轨相加后与母带的误差 RMS {stats['sum_resid_dBFS']:.2f} dBFS。详见 final/audit.json。
母带 SHA256：{stats['sha256']}

复现
在本目录中使用 Python 3.9.11、NumPy 1.26.0、SciPy 1.11.3、FFmpeg 9.0.1（PATH）。
下列命令写入独立的 replay 目录，避免覆盖锁定母带。
py -3.9 -B mix.py --out replay --rebuild --stems --lossless
py -3.9 -B audit.py replay
py -3.9 -B suite.py replay
"""
(P/'README.txt').write_text(text,encoding='utf-8-sig')
with zipfile.ZipFile(P/'Embers-Source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for fn in ['README.txt','cue-sheet.csv','luft.py','rain.py','street.py','score.py','parts.py','mix.py','audit.py','suite.py','final/audit.json','final/mix.json']:
        z.write(P/fn,fn)
print('Source archive',sha(P/'Embers-Source.zip'))

