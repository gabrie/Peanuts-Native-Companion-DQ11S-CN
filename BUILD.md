# DQXI 1.0.3 编译打包方法（Peanuts Native / Lite+）

2026-12-23 实测全过程。游戏 DRAGON QUEST XI S，TitleID `01006C300E9F0000`，rom 为本体 + 1.0.3 更新（v196608）+ 5 DLC。

## 版本错位：先判断改哪边

- 官方 companion（igawa6/eden-duo-companions，DQXI 包 1.0.0）配的是 **1.0.3** 游戏；
- Peanut 宿主 profile 只登记了 **1.0.4**（v262144），1.0.3 包推上去直接报 wrong version。
- 核对主程序 build-id：1.0.3 与 profile 登记的 1.0.4 三个模块（main/subsdk0/sdk）**完全一致**（main `1719aabfa5eae42b132b65770b871288`），即 1.0.3→1.0.4 没改主程序，只改版本登记。
- 结论：改 Peanut 补 1.0.3 登记（`dm/games/01006C300E9F0000/game.tsv` 加 build v196608 行、`shader_versions` 加 v196608），companion 不动。fork 提交 `2389754d7`。
- 判断标准：build-id 一致才能只补登记；主程序变了（如 Kirby 1.0.0 vs 1.1.0）补登记通不过，要另做 profile/shader 表。

## Shader：LZ5 压缩 pak 的解码

- DQXI 是 UE4.18，shader 内嵌在 cooked package 里，zlib 压缩，外层 pak 又是 **LZ5** 压缩。Linux 端 shader split 默认解不出，读到 0 个 shader，空库打包会黑屏，`pack_android.py` 直接失败。
- LZ5 是开源格式（后改名 Lizard）。做法：下载 Lizard 源码在 Ubuntu 上编一个解码 worker，接上 shader split 的 `DM_OODLE` 协议（`DM_OODLE_HOST` / `DM_OODLE_MODULES` / serve 模式），用游戏自己的解码路径解 pak。
- 结果：**38,892 个 shader** 全部解码翻译，`pack_android` 成功，android-pack 497.7 MiB。不需要在掌机上 Prepare 编译。

## 顺序坑：先补登记，再 pack

- shader library 的 inputs 哈希 = shader tables + profile 里 `shader_*` 行的摘要。
- pack 若在补 1.0.3 登记**之前**编（`shader_versions v262144`），inputs 哈希与登记后编的 app 对不上，宿主判定「pack 是别的 tables 编的」，弹 Shaders missing，要求在掌机上 Prepare 重编 34–61 分钟。tables 本身没变，纯顺序问题。
- 正确顺序：**先改 profile 登记并编 APK，再用同步后的 profile 重新 pack**，两边 inputs 哈希一致，设备上不再弹 Prepare。

## pack.tsv 目录层级

- 宿主在游戏文件夹的 `01006C300E9F0000-work/` 根下找 `pack.tsv`；android-pack 内容多套一层子目录会报 `has no pack.tsv`。
- 交付时 pack 内容放 work 根下（pack.tsv 在根），`android-pack/` 子目录可双份覆盖，宿主认哪层都行。

## Crash：PSO CommandMemory OOM

- 症状：窗口初始化后几秒、开场动画前崩，游戏断言 `NVNPipeline.cpp Line 21 PSO CommandMemory OOM Event`，启动器 digest 归类为 not-supported。
- 根因：宿主 12-06 一个改动（修刺客信条程序对象提前释放）把整个程序快照塞进 BindProgram 记录，记录从 NVN 原生 24 字节涨到约 280 字节，写在游戏自己的命令内存里；UE4.18 的 PSO 命令池按原生记录大小定，录管线绑定时撑爆。
- 修复：快照改放宿主侧去重池（按内容去重、永不释放），记录恢复 24 字节，刺客信条修复效果保留。fork 提交 `c4746e4ff`，宿主 0.2.2.14。
- 验证：远程启动跑 50 多秒无断言，开场动画解码播放，54.5 fps。

## Companion 适配（1.0.2）

- 官方包 canvas 1240×1080，地图方形区域 rect `[70,0,1080,1080]` 全高居中。只改 manifest：canvas 1280×960，地图 rect `[0,0,1280,960]` 铺满，加 `follow_window: 1000` 纵向跟随主角、`min_zoom: 0.75` 可捏回整图全览、`clamp_view: true`。模块 .so 未动。
- manifest 必须紧凑（无缩进），文件名用官方格式 `<TITLEID>-<PackageName>-<version>.dsmod.zip`，每次交付 bump 版本，否则宿主不翻 Install 按钮。
- 现状：只有地图，未汉化，未做完。

## 交付验收清单

1. 游戏包在电脑上完整编译打包，推 TF 卡 `Peanut Roms/`，读回大小校验；不推半成品让掌机补编译。
2. companion zip 只推 `Download/Companion/`，删旧包，不动已安装目录。
3. 设备上确认：无 wrong version、无 Shaders missing/Prepare、进游戏不 crash、下屏显示。
4. 汇报前进程、日志、设备三边查完；没验的明说未验证。
