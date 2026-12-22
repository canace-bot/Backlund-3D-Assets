《雾都余烬》｜贝克兰德
159 秒，16 段，31 个镜头。24 fps，3,816 帧。声音：48 kHz，24 位双声道，7,632,000 个采样帧。

怎么听
先听一包洗过的白布。东区的搓板上，它湿得发沉。到了货栈，声音变成麻绳绷紧和铁轮轻跳。切到宅邸的茶桌，水和车都消失了，瓷器下只剩很轻的布角声。旧琴跟了它一路，最后把 E、B、C 三个音升高八度。
水轮、火车连杆和马蹄先后来掌管速度。小铜铃刚落，大钟就把门口的几步路推远成整片屋顶。灯灭时，听一听第一双翅膀从哪边来。
所有乐器与拟音都由本地算法合成。没有对白、歌手、旁白、外部采样或实地录音。空间位置与画外动作来自本片场景设计。两段较静的地方是有意保留的：书房的空椅，和结尾薄雾里的一秒多钟。

本地文件
final/Backlund.wav：影片母带。final/Embers.flac：同版无损压缩，已逐采样比对。
final/Embers-Suite.flac：独立配乐《双线与钟塔》。只保留钟、旧琴、弦乐、簧风琴与铜管，按乐句重平衡。-16.88 LUFS，真峰值 -3.01 dBTP。
final/Embers-Suite.m4a：同一独立配乐的 224 kb/s AAC 便携版。
final/01 至 12：同步分轨，推子各置 0 dB 同步相加可还原影片母带，勿再叠母带。
01 风雨，02 河面与汽船，03 铁路，04 马车与鞋底，05 工厂与货栈，06 煤气、门与鸟，
07 钟楼，08 旧琴，09 弦乐，10 簧风琴与铜管，11 室内及洗衣，12 站台及渡口货运。
cue-sheet.csv：全片分镜声音表。inserts/geographic-cues.csv：16 段可移位拟音的位置、片内时间和用法。
NOTES.txt：街声地图。inserts/source.zip：独立拟音工程。Embers-Source.zip：重建全片声音的源码和参考检查记录。
final/transport.m4a 及 final/phone.wav 仅供压缩与手机听感检查，不是交付片。

回读
母带 -15.55 LUFS，LRA 8.7 LU，真峰值 -3.11 dBTP。
影片声音 AAC 回读 -15.60 LUFS，LRA 8.7 LU，真峰值 -3.07 dBTP。
折叠单声道 -1.63 dB；手机频带 RMS -22.06 dBFS；12 分轨相加残差 -133.35 dBFS。
AAC 对母带 30 个窗口均为 0 采样延迟。这项是编码回读，不代替最终成片的画面核验。
母带 SHA256：bac29e38b6778f7402341e37ea61596654f9270518bde9b80c102680045452c0

重建
Python 3.9、NumPy 1.26.0、SciPy 1.11.3、FFmpeg。建议先解压到空目录再顺序执行。
py -3.9 -B make.py inserts
py -3.9 -B audit.py inserts
py -3.9 -B mix.py --out replay --rebuild --stems --lossless
py -3.9 -B suite.py replay
py -3.9 -B check.py replay
