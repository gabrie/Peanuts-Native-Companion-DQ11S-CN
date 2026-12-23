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
