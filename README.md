# Dragon Quest XI S — Peanuts Native Companion 汉化版 1.1.2 (1.0.3 游戏)

《勇者斗恶龙XI S》下屏 companion 汉化版，适配 Lite+ 下屏 1280×960。基于官方 companion 1.1.0（地点/队伍道具配方/任务图鉴/战斗页/可选触摸），动态文本改读游戏简体中文文本表。Gabrie 2026-12-31 实机验过可用。

- 游戏：DRAGON QUEST XI S，TitleID `01006C300E9F0000`，版本 **1.0.3**（v196608）
- Companion 版本：1.1.2（汉化版，官方 1.1.0 适配+汉化）
- 宿主：Peanuts Native 0.2.2.14 或更新（宿主需含 DQXI 1.0.3 登记与 PSO 命令池修复，见 BUILD.md；companion 不打进 APK，单独安装 zip）
- 基于官方 igawa6/eden-duo-companions 的 DQXI companion 1.1.0，manifest 缩放适配 1280×960，模块改读游戏 zh-Hans 文本表并换中文游戏字体

## 安装

把 zip 放到设备 `Download/Companion/`，在 Peanuts 里安装。文件名不要改：

`01006C300E9F0000-DragonQuestXIS-1.1.2.dsmod.zip`

仓库里存的是 base64 文本，还原：

```sh
cat 01006C300E9F0000-DragonQuestXIS-1.1.2.dsmod.zip.b64.part* | base64 -d > 01006C300E9F0000-DragonQuestXIS-1.1.2.dsmod.zip
sha256sum 01006C300E9F0000-DragonQuestXIS-1.1.2.dsmod.zip
# f3101147896226a721c09f6b7bdb629e9d34a98c81c1d8bdf4aaaf65551e1cad
```

zip 大小 1,132,828 字节。触摸操作默认关；开触摸前先备份存档，触摸会写存档。

## 地图显示

官方地图是方形区域，整图全览在 4:3 下屏上左右必然留蓝边。本版地图铺满全宽，纵向跟随主角滚动；捏合缩小到 0.75 可回整图全览。

## 编译方法

游戏本体在电脑上完整编译打包的方法、shader 解码、踩过的坑，见 [BUILD.md](BUILD.md)。

## 许可

GPL-3.0，见 LICENSE。包内另含 Exo 2 字体许可文件。地图图片运行时从玩家自己的游戏文件解码，包内不含游戏素材。

## 代码修改存档（2026-12-23 补记）

- companion 模块未改（官方 .so 原样），改动只有 manifest（地图铺满跟随），最终版补传在 `source/manifest.json`。
- 宿主侧代码修改在 fork 仓库 gabrie/peanuts-native-duo-fullscreen：DQXI 1.0.3 登记提交 `2389754d7`、UE4 PSO 命令池 crash 修复提交 `c4746e4ff`，过程见 BUILD.md。
- 编译用的 LZ5/Lizard 解码 worker 是当时在 Ubuntu 上临时构建的工具，源码未随本仓库保存、构建残余已清理；BUILD.md 记录了做法（Lizard 源码编 worker 接 DM_OODLE 协议），重做需按文档重建。这是缺口，如实标注。


## 完整源码重建（2026-12-24）

此前本地源码文件夹已删，仓库只有成品包和部分改动记录。现按官方源码
（igawa6/eden-duo-companions 基线 `14e09fb`，与交付版 1.0.2 的官方基线一致）
加本汉化/适配改动记录重建完整源码：`source/` 下含 `native/`、`tools/`、
`packages/DragonQuestXIS/`、`docs/`，只收源码、不收编译过程文件。
构建命令见 `source/BUILD.md`，克隆后按命令可直接编译出 `01006C300E9F0000.so`（已实测）。
重建产物功能与交付版一致，逐字节不保证相同。
Ubuntu 本地源码文件夹与本仓库 main 一致。


## 1.1.2 汉化与适配（2026-12-31）

问题：官方 1.1.0 是英文版，manifest 1240×1080 不合 Lite+ 1280×960；道具名、怪物名、任务文本等动态文本由模块从玩家游戏文件读，钉死英文文本表 `L10N/en/DataTables/Text/DT_TextPack*` 的偏移+校验和，字体是游戏英文 TTF 现场光栅化、只有拉丁字母，界面翻中文也解决不了动态文本全英文。

解法：
- manifest 全部 rect 及滚动区/行高/wrap 按 1240×1080→1280×960 比例缩放，边界校验不溢出，compact JSON。
- 动态文本改读游戏 zh-Hans 文本表，重新生成全部偏移表（道具 2740/怪物 739/提示 415 等抽查正确）；中文字体钉游戏中文 TTF，字体系统加 CJK 字形。
- manifest 静态文本与模块自有字符串汉化，名词查游戏官方简中；无官方对应词的（暗属性、Pep 元气、任务状态/筛选/排序等）按意思译，官方表少量日文残留原样保留，如实标注。
- 触摸开关 `dq.touch_items`/`dq.touch_party` 保持默认关。
- 版本 1.1.2，成品 zip sha256 `f3101147896226a721c09f6b7bdb629e9d34a98c81c1d8bdf4aaaf65551e1cad`，host tests 21 过，Gabrie 实机验过可用。
- 源码在 `source/`（native/tools/packages/DragonQuestXIS/docs，官方最新克隆加汉化改动），完整可编译，只收源码。
- 游戏本体重新完整编译打包时官方 packer 缺 LZ5 解码器（unoodle 解不了 LZ5，shader 0 报错）：用开源 lizard 源码编 LZ5 worker 喂给 packer，解出 38,892 个 shader 与 profile 全对上。worker 二进制保留在 Ubuntu `~/dqxi-lz5worker/`，源码为开源 lizard，重做按 BUILD.md。
