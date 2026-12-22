# 第三方素材署名与许可说明 / Third-Party Notices

本仓库的 `LICENSE` **仅适用于作者原创部分**。仓库内包含或引用的第三方资产各自保留其原始版权与许可条款，再分发或二次创作时请一并保留以下署名。

> 完整镜头引用关系见 [`docs/素材来源.md`](docs/素材来源.md)。

---

## 1. 必须保留署名的第三方资产

### Friesian Horse（CC BY 4.0）
- 位置：`blender_scenes/assets/horses/friesian-horse.glb`（附带 `CREDIT.txt`）
- 署名：`"Friesian Horse" by vinish.dev (https://vinish.dev/free-3d-models/), CC BY 4.0`
- 许可：<https://creativecommons.org/licenses/by/4.0/>
- 原始页面：<https://vinish.dev/free-3d-models/horses>
- 原始文件：<https://vinish-models.pages.dev/horses/friesian-horse.glb>
- 修改说明：K 镜头在原马匹骨骼与小跑动作基础上按位移重定时，调整落蹄、耳朵与鬃毛运动，另增配马勒、挽具、缰绳、乘用马车与车夫。原作者未参与本项目制作。

### CMU 动作捕捉数据库（CMU Graphics Lab Motion Capture Database）
- 位置：`blender_scenes/assets/motion/`（使用 `07_01`、`07_04`、`08_01`、`35_01`、`81_05`）
- 必留署名：
  > The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.
- 来源与说明：<https://mocap.cs.cmu.edu/> · <https://mocap.cs.cmu.edu/faqs.php>
- 注意事项：请遵循 CMU 原库条款使用，**请勿将动作捕捉数据单独转售**。

---

## 2. CC0 1.0 公共领域素材（仓库已包含）

### MakeHuman Community MPFB `hm08` 基础网格与成人脸型形变
- 位置：`blender_scenes/assets/hm08/`（附带 `LICENSE.ASSETS.md` 与 `ORIGIN.txt`）
- 许可：CC0 1.0（核心美术资产许可：<https://static.makehumancommunity.org/about/license.html>）
- 来源：<https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6/src/mpfb/data>
- 未使用该项目的程序代码。

### Poly Haven 材质贴图与 HDRI（仅保留场景实际引用的 29 项）
- 位置：`blender_scenes/assets/PolyHaven/`
- 许可：CC0 1.0（<https://polyhaven.com/license>）
- 清单：`brick_wall_09`、`brown_leather`、`chipped_concrete`、`clay_plaster`、`cobblestone_floor_09`、`courtyard_night.exr`、`dark_wood`、`large_sandstone_blocks_01`、`lion_head`、`metal_plate_02`、`modular_wooden_pier`、`old_sandstone_02`、`quatrefoil_jacquard_fabric`、`roof_slates_03`、`rust_coarse_01`、`rusty_metal_04`、`rusty_painted_metal`、`seaworn_stone_tiles`、`street_lamp_01`、`street_lamp_02`、`tea_set_01`、`venice_dawn_1.exr`、`vintage_oil_lamp`、`vintage_pocket_watch`、`vintage_suitcase`、`white_plaster_rough_01`、`white_plaster_rough_02`、`wood_table_worn`、`worn_brick_wall`。
- 各素材作者与原链接详见 [`docs/素材来源.md`](docs/素材来源.md)。

### Freesound 实地环境录音（25 份 CC0 HQ MP3 预览）
- 位置：`blender_scenes/assets/field/`（另附未使用备选 `874974` 及站台数据 `rail.json`）
- 许可：CC0 1.0（<https://creativecommons.org/publicdomain/zero/1.0/>）
- 编号与录音者（完整链接见 `docs/素材来源.md`）：
  `481793` neilraouf、`758858` Alex_hears_things、`574786` Dan_AudioFile、`277497` 7z7、`578759` Stek59、`181890` yurkobb、`216879` CastIronCarousel、`236980` mhtaylor67、`376461` Mystikuum、`398626` bobgon55、`428605` Erbsland-Music、`437103` craigsmith、`480020` craigsmith、`480042` craigsmith、`490547` simongray、`521590` Fission9、`561815` Kinoton、`616615` TRP、`807590` Patricio_San、`816018` qubodup、`832099` pnwheeler、`832100` pnwheeler、`843134` Iman.Media、`847217` apintofmild、`872737` SignatureSoundsOrg。

---

## 3. 开源字体（SIL OFL 1.1）

- `blender_scenes/assets/fonts/NotoSerifSC.ttf`（附 `NotoSerifSC-OFL.txt`）— Google Noto Serif SC
- `blender_scenes/assets/fonts/Cinzel.ttf`（附 `Cinzel-OFL.txt`）— Cinzel
- `blender_scenes/assets/UnifrakturMaguntia-Book.ttf`（附 `OFL.txt`）— UnifrakturMaguntia

以上字体均按 SIL Open Font License 1.1 随附原许可文件分发，不得单独售卖。

---

## 4. 未随仓库分发的外部资源与原因

- **VSCO 2: Community Edition 管弦采样库**（约 790 MB，CC0 1.0）：仅用于早期程序化配乐实验脚本，体积较大未打包入库。如需运行相关旧配乐脚本，可自行从官方 Release 下载：<https://github.com/sgossner/VSCO-2-CE/releases/tag/1.1.0>
- **《渡月桥思君》小提琴演奏录音及含该配乐的成品视频**：因未核验公开再分发许可，**未包含**在本仓库内。原工程文档中的文字说明仅作制作记录留存。
- **Windows 系统字体（Garamond、Times New Roman）**：部分 `.blend` 场景的 3D 文字对象引用了本机 `C:\Windows\Fonts\` 下的系统字体（`GARA.TTF`、`GARABD.TTF`、`GARAIT.TTF`、`times.ttf`、`timesbd.ttf`）。本仓库不分发系统字体文件；在非 Windows 系统打开时 Blender 会提示替换字体。

---

## 5. 原著设定声明

本项目以爱潜水的乌贼所著网络小说《诡秘之主》（*Lord of the Mysteries*）中的虚构城市“贝克兰德（Backlund）”为创作灵感。城市场景比例、街区方位、建筑造型、路人与报版均属独立同人美术设计与程序化创作，未使用任何影视改编镜头、官方模型、角色造型或原声配乐，不代表原著方授权或背书。
