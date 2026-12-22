# Backlund 3D Assets｜贝克兰德城市建模与可复用资产

受《诡秘之主》启发的维多利亚蒸汽朋克风城市——**贝克兰德（Backlund）**三维建模工程、Blender 5.0 场景文件、程序化城市生成脚本、动作适配与声音合成源码。

> An independent, non-commercial fan-made 3D Backlund city modeling kit: Blender 5.0 scenes, procedural Python city generator, GLSL shaders, animation/rendering scripts, and procedural sound synthesis code.

## 使用许可（请先阅读）

- **原创资产可自由下载、学习、修改与非商业使用，但必须标明出处。**
- **任何商业用途均需事先获得作者本人的书面授权。**
- 完整条款与署名格式见 [`LICENSE`](LICENSE)。
- 仓库内包含的第三方资产（CC0 / CC BY 4.0 / SIL OFL 1.1 / CMU Mocap 等）保留各自原许可协议，详见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

---

## 目录结构

```text
Backlund-3D-Assets/
├── blender_scenes/            # Blender 5.0 分镜场景、绑定脚本与依赖贴图（保持相对路径）
│   ├── A.blend ~ E.blend      # 样片五镜：轮船河港、明斯克街15号、早餐书房、蒸汽站台、高地钟楼
│   ├── scenes/                # 正片十镜与前景层：F.blend ~ O.blend、KL/MA_foreground.blend
│   ├── source/                # 建模、人物、动作、灯光、马车/马匹、天气、渲染与显影脚本
│   ├── inherited/             # A~E 样片构建脚本历史快照
│   ├── edit/                  # 时间轴元数据（cuts/joins/sound/bridges CSV、EDL、MIDI）
│   └── assets/                # 共享资产：20 个原始 .npz 网格、远景绘景与提示词、
│                              # PolyHaven(29 项引用资产)、hm08、horses、motion、fonts、field
├── city_procedural/           # 纯 Python 程序化贝克兰德城市建模与实时预览工程
│   ├── architecture/          # 建筑群与地标生成脚本、结构参数与预览图
│   ├── architecture_transition/ # 过渡街区/门槛建筑
│   ├── direction/             # 早期世界观与分镜数据（world.json）
│   ├── district_bridge/       # 跨区桥梁与河岸衔接
│   ├── district_work/         # 东区工业与码头生活模块
│   ├── fx/                    # 雾、烟与特效模块
│   ├── layout/                # 城市总平面、路网、步行检测数据（walk.csv / inventory.json）
│   ├── station/ station_link/ # 火车站与站区衔接
│   ├── transport/             # 马车、列车与交通调度
│   ├── edit/                  # 实时预览与相机脚本 + GLSL 着色器（src/）
│   ├── realism_city/          # 写实细化城市模块：planning、homes_*、tack、weather、
│   │                          # wharf_edge、sky_lookdev、render/*.glsl、review_notes 文档
│   └── sound_synthesis/       # 算法合成音效与配乐源码（v1、v2 及 realism 音场脚本，不含 WAV）
├── tools/
│   └── motion_qc.py           # 镜头运动质检脚本
├── docs/                      # 分镜表、渲染记录、工程说明、素材来源及早期 39 镜文档快照
├── LICENSE                    # 署名-非商业性使用许可（商用需授权）
├── THIRD_PARTY_NOTICES.md     # 第三方资产署名与许可清单
├── .gitignore
└── .gitattributes
```

---

## 快速上手

### 1. 打开 Blender 场景（`blender_scenes/`）

- 推荐使用 **Blender 5.0** 打开 `blender_scenes/A.blend`～`E.blend` 或 `blender_scenes/scenes/F.blend`～`O.blend`。
- 场景内全部贴图、HDRI 与远景图均为**相对路径**（`//assets/...` 或 `//../assets/...`），请**不要移动** `blender_scenes/` 内部目录结构，否则会出现贴图丢失。
- **已知跨平台路径说明**：
  - `blender_scenes/source/develop.py` 与 `inherited/finish.py` 中硬编码了 Blender 色彩配置路径 `D:\blender-5.0.0-windows-x64\5.0\datafiles\colormanagement\config.ocio`，在其他机器运行时请改为你本机的 Blender 5.0 `config.ocio` 路径。
  - 部分 `.blend` 场景的 3D 文字对象引用了 Windows 系统字体（`Garamond`、`Times New Roman`）；在 Linux/macOS 打开时如提示缺失，可手动替换为本机衬线字体。

### 2. 运行程序化城市生成（`city_procedural/`）

基础环境：`Python 3.12`、`NumPy`、`Pillow`、`ModernGL`、`glcontext`（预览需 OpenGL 3.3+）。

进入 `city_procedural/` 目录后可参考 [`city_procedural/layout/READ_ME.txt`](city_procedural/layout/READ_ME.txt) 与 [`city_procedural/realism_city/模型与审片说明.txt`](city_procedural/realism_city/模型与审片说明.txt) 中的命令检查几何与生成视点预览（例如 `py -B edit/world.py check`）。

### 3. 运行声音合成脚本（`city_procedural/sound_synthesis/`）

纯算法合成（无需外部采样库），依赖 `Python`、`NumPy`、`SciPy`、`FFmpeg`，具体参数见各子目录 `README.txt`。

---

## 未纳入本仓库的内容

为控制仓库体积、保护隐私并规避未核验版权素材，以下内容**刻意未收录**：

- 渲染中间帧与成片视频（OpenEXR 序列、ProRes MOV、MP4 预览与交付片）；
- 未核验公开许可的第三方小提琴配乐《渡月桥思君》及相关混音/视频文件（同时未包含引用该文件的 `violin_mix.py` 与 `配乐剪辑.md`）；
- 本机虚拟环境/预编译二进制包（`.support/`、`Lantern.exe`、`preview_host.cmd` 等含本机路径文件）；
- 个人本地工作日志（如含本机路径的 `PROGRESS.md`）；
- 大体积第三方采样库 `VSCO 2: CE`（~790 MB，如需可按 `THIRD_PARTY_NOTICES.md` 链接自行下载）及未被引用的 6 项 Poly Haven 冗余资产、2 张已废弃草稿远景图；
- 剪辑合成用字版序列 `edit/Type/`（可通过 `blender_scenes/source/letterpress.py` 重建）与大体积本地 `.wav` 音频缓存。

---

## 致谢

感谢《诡秘之主》原著作者爱潜水的乌贼，以及 Poly Haven、MakeHuman Community、CMU Graphics Lab、vinish.dev、Freesound 和 Google Fonts / SIL OFL 等开源与公共领域社区。
