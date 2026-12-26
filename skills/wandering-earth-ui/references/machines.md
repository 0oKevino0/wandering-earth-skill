# 屏幕里的线框机器

每块主机屏都要有一台机器：白色的线，看得见背面的淡线，慢慢转。它让屏幕有了主角，也让设备卡、表格里的小图说的是同一件东西。

## 现成的

`assets/lines/` 里有发动机 `engine`、升降舱 `lift`、运输车 `truck`、推进器 `thruster`：`-w` 是白的，`-r` 是红的（坏了用），`-top-w` 是俯视。会转的模型只带了 `engine.js`，别的现做：`python scripts/wire_model.py build thruster -o mysite/lines/thruster.js`。

## 自己搭一台

题目换了，机器也要换，不然谁做出来都是同一座发动机。写一个文件：

```python
# drill.py
import math
from wire_model import M
def drill():
    """盾构机：刀盘、护盾、推进缸、后面的台车"""
    m = M()                                                   # z 朝上，单位随意，自己统一就行
    m.rev([(0, -9), (4.2, -9), (4.6, -8.4), (4.6, -2)], 40, axis='x')      # 旋转体：[(半径, 沿轴位置), …]，份数，朝哪根轴
    m.box((6, 0, -2), (14, 5, 3))                             # 方块：中心，尺寸
    for k in range(12):
        a = k * math.pi / 6; m.line((-9, 0, 0), (-9, 4 * math.cos(a), 4 * math.sin(a)))
    return m
```

```bash
python scripts/wire_model.py build drill.py:drill -o mysite/lines/drill.js                    # 屏幕里会转的
python scripts/wire_model.py shoot mysite/lines/drill.js -o mysite/lines/drill-w.webp --size 760x400 --view side          # 设备卡里的白图
python scripts/wire_model.py shoot mysite/lines/drill.js -o mysite/lines/drill-r.webp --size 760x400 --view side --red    # 坏了用的红图
```

方法：`box` 方块（可以收分），`rev` 旋转体，`prism` 把一个轮廓拉出厚度，`ring` 圆环，`line` 单根线，`path` 折线。现成的例子：`assets/single/lines/crane.py` 塔吊，`assets/tunnel/lines/tbm.py` 盾构机，`assets/club/mule.py` 四轮机器人，带上漆和两种姿势，都不长。

方法里还有一个 `paint`：`m.paint('orange')` 之后搭的面都是橙漆，可选 `steel` `dark` `white` `orange` `rust` `concrete`。线框里看不出来，把机器放进大景渲染时才用到（`render.py --hero`，见 `scenes.md`），搭的时候顺手写上，一个模型就能用两次。

**搭的次序。**

1. 先三五个大块，把轮廓定下来：底座、主体、伸出去的那一部分。缩到 100px 高看剪影，认得出是什么再往下做。
2. 加会重复的结构：桁架的斜杆、一圈管子、一排螺栓座。线框的密度几乎全从这里来。
3. 最后加人能碰到的东西：梯子、栏杆、检修门。没有它们看不出机器有多大。

线太少像玩具，太多糊成一团灰。例子里的塔吊两千条线，发动机三万条，都在合适的范围里；设备卡里的小图只有一百多像素宽，十几行的小机器就够，比如 `assets/tunnel/lines/pump.py`。

机器自己设计。找现实里的同类（施工升降机、盾构机、火箭的一级、港口的岸桥），把它放大、重复、加粗。不描电影里出现过的任何一台。

**同一台机器的两种姿势。** 升降架升起来、舱门打开，只差一个参数：再写一个函数，build 的时候给一样的 `--scale` 和 `--mid`，两个模型就在同一把尺子上。屏幕的状态变了，`wire.model` 换个名字，引擎会自己换过去。`assets/club/` 里的升降架就是这样从 92 厘米升到 150 的：

```bash
python scripts/wire_model.py build mule.py:mule   -o mysite/lines/mule.js   --scale .0107 --mid 82
python scripts/wire_model.py build mule.py:raised -o mysite/lines/raised.js --scale .0107 --mid 82
```

`--scale` 是一个单位缩成多少，取 0.95 除以最远那个点到转轴正中的距离；`--mid` 是放在画布正中的高度。正交镜头下，画布高 h、机器 1 个单位在屏上高 `h / 2 / (dist · tan(fov / 2)) · scale`，旁边就能画一把真的尺子。

## 放进屏幕

```js
wire: { model: 'drill', still: 'lines/drill-w.webp', x: 60, y: 88, w: 1010, h: 916,
        o: { ortho: true, dist: 6, fov: .30, pitch: .10, spin: .10, hidden: .15, width: .62, fill: [.24, .26, .25] } }
```

页面里还要有一行 `<script src="lines/drill.js"></script>`。

| 选项 | 意思 |
|---|---|
| `fov` | 越小机器越大。先 .34，出框就加，太小就减 |
| `pitch` / `yaw` | 俯仰、起始角度 |
| `spin` | 每秒转多少（弧度），发动机 .1；`swing: .5` 改成来回摆，适合塔吊这种有正面的东西 |
| `hidden` | 被挡住的线有多亮，.13 到 .18 是透视图的感觉 |
| `color2`、`split` | 高度 `split` 以上换成另一种颜色，点火后上半截变蓝就靠它 |
| `x` `y` | 画面里左右上下挪 |

机器绕自己的 x=0、y=0 那根竖轴转，所以引线只指轴上的零件（顶、环、底座）。指着臂端的引线，转半圈就指空了。

浏览器不支持 WebGL2 时会退回 `still` 那张静态图，所以两样都要给。
