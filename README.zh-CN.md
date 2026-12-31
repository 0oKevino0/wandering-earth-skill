# 流浪地球设计 skill

[English](README.md) · **简体中文** · [在线例子](https://0okevino0.github.io/wandering-earth-skill/zh/)

开源的流浪地球设计 skill（Wandering Earth design skill），给 Claude Code、Codex、Cursor 这类 AI 助手用。让做出来的网页、屏幕、字卡和 3D 打印件，看着像《流浪地球2》里的东西。

![录屏：红色毛笔大字 BUILD IT 压在工地上，镜头推进一块能操作的屏幕，同一台机器的夜景，最后是报名的正文](docs/demo.webp)

上面是一张网页的录屏，给一个虚构的学校机器人社做的招新页。中文的例子是七场戏的[《移山工坊》](https://0okevino0.github.io/wandering-earth-skill/film/)：

![九个镜头：毛笔大字、控制塔、倒计时、指挥大厅、点火](skills/wandering-earth-ui/references/look.jpg)

**非官方同人项目，和电影出品方没有关系。** 画面、屏幕、机器和模型都是自己建模、自己画的，没有用电影截图、徽章和片名字形。

## 每个人做出来的都不一样

它会先用方块和圆柱，给你的题目搭一台自己的小模型，然后把这一个模型用四次：屏幕里的线框，工地上山一样高的巨物，控制室窗外那一座，夜里亮着灯的那一座。

![同一台小机器人的四张图：屏幕里的线框、工地上的巨构、控制室窗外、夜里](docs/one-machine.jpg)

换一个题目，画面就换了。图里这台来自 [`mule.py`](skills/wandering-earth-ui/assets/club/mule.py)，一百五十行左右。

## 能做什么

**网页**：毛笔大字，从房间推进屏幕的镜头，后面接正文：几个事实、一张清单、一个按钮。

**毛笔字**：中文和英文是同一支笔。英文字母是给这个项目写的，按行书的笔法一笔一笔来，不是现成的笔刷字体；一个词里的两个 O，长得也不一样。

![红色毛笔的“点火”和 IGNITION，下面是整套字母和数字，右边是中英文两行的地名字卡](docs/brush.jpg)

**屏幕**：五套部门配色，每块屏上都有一件正在出的事；还有真正给人用的软件界面，字够大、能用键盘、断线会说断线。

![六块屏幕：发动机、升降井、雷达、网络、自运算、点火](skills/wandering-earth-ui/references/boards-1.jpg)

**能打印的实物**：先分清是“一座建筑”还是“一件工具”，再定体块、拆件、上漆、打灯。带零件库和三道检查。

| 巨构：发动机台灯 | 设备：桌面工具舱 |
|---|---|
| ![发动机台灯，渲染图](skills/wandering-earth-ui/references/print-lamp.jpg) | ![桌面工具舱，渲染图](skills/wandering-earth-ui/references/print-caddy.jpg) |

这两张是渲染图。

## 安装

**Claude Code**

```bash
claude plugin marketplace add 0oKevino0/wandering-earth-skill
claude plugin install wandering-earth-ui@wandering-earth-skill
```

**Codex、Cursor 和其他编程助手**

```bash
npx skills add 0oKevino0/wandering-earth-skill
```

**Claude 应用**：把 `skills/wandering-earth-ui` 这个文件夹压成 zip，在技能（Skills）设置里上传。

**别的 AI**：让它先读 `skills/wandering-earth-ui/SKILL.md`。里面都是普通的 Markdown、Python 和 HTML，不依赖某一家的模型。

装好以后直接说要做什么：

- “用流浪地球的风格，给我们的机器人社做一个招新页”
- “做一块冷冻机房的监控屏，三号机组过热”
- “设计一个能打印的耳机架，要像基地里的设备”

## 直接打印

不用 AI 也行：STL 在 [`prints/`](prints/README.zh-CN.md)，已经摆成躺在打印床上的样子，不开支撑。

**这两件还没有人真的打印过。** 做过的是：零件之间不打架、逐层检查、用两种机器的配置切过片。松紧、漆面、台灯的温度都没有实测。

有打印机的话，先打一根肋柱（`04-pier`）和一片号牌（`03-number-07`），然后[告诉我们结果](../../issues/new?template=print-report.yml)。打坏了更要说，尺寸表就靠这个改。

台灯要通电：只用 5 V USB，装之前请懂电的人看一遍，第一次点亮守着它。

## 自己跑脚本

```bash
cd skills/wandering-earth-ui
pip install numpy opencv-python-headless pillow fonttools brotli playwright "manifold3d>=4"
python scripts/new_page.py ../../mysite --from single                  # 开一页，再改成自己的
python scripts/brush.py 北港 -o ../../mysite/ink/title.webp --role title  # 写毛笔字，英文也行
python scripts/blender/render.py day --draft --hero assets/club/mule.py:mule -o ../../mysite/plates     # 把一台机器放大成巨物，要先 pip install bpy OpenEXR
python assets/print/caddy.py -o ../../caddy --number T-08               # 换个编号，重新生成一套 STL
python scripts/print/inspect_print.py ../../caddy                       # 查能不能打
```

每个脚本加 `-h` 看用法。渲实景图和产品图要 `bpy` 和 `OpenEXR`，切片要装 PrusaSlicer。想知道在自己电脑上能不能跑，在最外层运行 `python tests/smoke.py`；同一套自检已经设成每次改动在 Windows、macOS、Linux 上各跑一遍。

## 仓库里有什么

```
skills/wandering-earth-ui/   skill 本体：SKILL.md 入口，references/ 说明，assets/ 零件和例子，scripts/ 脚本
prints/                      两件东西的 STL 和零件表
tests/smoke.py               自检：把每个脚本真跑一遍
tools/build_demo.py          生成介绍页和三个在线例子，介绍页的文字在 tools/site/text.json
THIRD_PARTY.md               字体、地球影像、海岸线的来源
```

## 许可

| 哪部分 | 许可 |
|---|---|
| 代码和说明文字 | [MIT](LICENSE) |
| 图片、毛笔字图片、STL 模型 | [CC BY-NC 4.0](LICENSE-ASSETS.txt)：可以改、可以转，要署名，不能商用 |
| 字体、地球影像、海岸线 | 各自的许可，见 [THIRD_PARTY.md](THIRD_PARTY.md) |

《流浪地球》系列的权利属于原作者和出品方，这里的许可不包含它们。片方[公开说过](https://www.ithome.com/0/676/186.htm)鼓励二创，但没有许可不能拿去商业化。用这套东西做的作品，请写明“非官方同人作品”，也不要做成官方活动、售票或登录页的样子。

## 一起做

看[怎么参与](CONTRIBUTING.zh-CN.md)。最缺的是真打出来的结果和照片。

界面的版式规律参考过 Behai_Design 独立还原的[《流浪地球2》界面作品](https://www.zcool.com.cn/work/ZNjUzNzExMzY=.html)，谢谢。
