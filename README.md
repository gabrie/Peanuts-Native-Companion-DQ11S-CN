# Dragon Quest XI S — Peanuts Native Companion (1.0.3 游戏, 现状版)

《勇者斗恶龙XI S》下屏 companion，适配 Lite+ 下屏 1280×960。**现状版，未做完**：只有区域地图（跟随主角滚动），未汉化，其他页面还没做。

- 游戏：DRAGON QUEST XI S，TitleID `01006C300E9F0000`，版本 **1.0.3**（v196608）
- Companion 版本：1.0.2
- 宿主：Peanuts Native 0.2.2.14 或更新（宿主需含 DQXI 1.0.3 登记与 PSO 命令池修复，见 BUILD.md；companion 不打进 APK，单独安装 zip）
- 基于官方 igawa6/eden-duo-companions 的 DQXI companion 1.0.0，只改 manifest 适配下屏尺寸与地图铺满跟随，模块未动（.so sha256 与官方登记一致）

## 安装

把 zip 放到设备 `Download/Companion/`，在 Peanuts 里安装。文件名不要改：

`01006C300E9F0000-DragonQuestXIS-1.0.2.dsmod.zip`

仓库里存的是 base64 文本，还原：

```sh
cat 01006C300E9F0000-DragonQuestXIS-1.0.2.dsmod.zip.b64.part* | base64 -d > 01006C300E9F0000-DragonQuestXIS-1.0.2.dsmod.zip
sha256sum 01006C300E9F0000-DragonQuestXIS-1.0.2.dsmod.zip
# d132234fdbb9e6f2ffbfed7ea0b9b3158a2aca704243ddae754c8cda54d566bd
```

zip 大小 479,693 字节。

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
