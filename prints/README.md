# 打印文件 / Print files

已经摆成躺在打印床上的样子，单位毫米，不开支撑。0.4 喷嘴，0.2 层高，三道外墙。
Already oriented for the bed, in millimetres, no supports. 0.4 nozzle, 0.2 layer, 3 walls.

**没有真的打印过 / not printed yet.** 松紧、漆面、温度都没有实测。先打 `lamp/04-pier` 一根和 `lamp/03-number-07`，能插进去、字不断，再打其余的。
结果请发到[试打反馈](../../../issues/new?template=print-report.yml)。

## lamp 发动机台灯

直径 172，高 264，180 × 180 × 180 的机器放得下。全套按 Ender-3 的配置切是约 59 小时，MK4 约 24 小时；PETG 约 225 g，PLA 约 240 g。

| 文件 | 几件 Qty | 料 | 填充 | 颜色 |
|---|---|---|---|---|
| `01-base` 底板 | 1 | PETG | 40% | 深灰 |
| `02-terraces` 台地 | 1 | 白 PLA | 15% | 外面喷中灰，里面留白 |
| `03-number-07` 号牌 | 1 | PETG | 100% | 深灰 |
| `04-pier_x16` 肋柱 | **16** | PLA | 20% | 灰白 |
| `05-tower` 塔芯 | 1 | PETG | 25% | 深灰 |
| `06-ring` 喉圈 | 1 | PETG | 40% | 深灰 |
| `07-plume` 光柱 | 1 | 白 PETG | 0，加 4 mm 裙边 | 不喷 |
| `08-funnel` 漏斗 | 1 | 白 PETG | 0 | 不喷 |
| `09-crane_x3` 塔吊 | **3** | PETG | 100% | 橙 |

靠近灯的件不要换成 PLA。只用 5 V USB 灯，灯带每米不超过 5 W。装之前请懂电的人看一遍。

## caddy 桌面工具舱

宽 132，深 97，高 135。全套按 Ender-3 的配置切是约 32 小时，MK4 约 11 小时；PLA 约 225 g，PETG 约 85 g。

| 文件 | 几件 Qty | 料 | 填充 | 颜色 |
|---|---|---|---|---|
| `01-body` 舱体 | 1 | PLA | 12% | 灰白 |
| `02-front-frame` 前框 | 1 | PETG | 30% | 深灰 |
| `03-drawer` 抽屉 | 1 | PLA | 15% | 中灰 |
| `04-lid` 顶板 | 1 | PETG | 30% | 深灰 |
| `05-handle` 提手 | 1 | PETG | 40% | 橙 |
| `06-foot_x2` 底脚 | **2** | PETG | 40% | 深灰 |
| `07-latch` 插扣 | 1 | PETG | 100% | 橙 |
| `08-number-T-21` 号牌 | 1 | 白 PLA | 100% | 灰白 |

提手没有算过受力，不要超过一公斤。

## 螺丝、灯、装配步骤

在 [`assets/print/README.md`](../skills/wandering-earth-ui/assets/print/README.md)。换编号、改尺寸就改同一个文件夹里的 `lamp.py`、`caddy.py`，几秒钟重新生成。

许可 CC BY-NC 4.0：可以自己打、可以改、可以转，要署名，不能卖。
