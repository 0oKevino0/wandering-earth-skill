# wandering-earth-skill

[English](README.md)

一套给 AI 用的设计 skill：让做出来的网页、屏幕、字卡和 3D 打印件，看着像《流浪地球2》里的东西。

![录屏：点火，然后镜头从控制塔推进一块能操作的屏幕](docs/demo.webp)

上面是示例网页的录屏。

![九个镜头：毛笔大字、控制塔、倒计时、指挥大厅、点火](skills/wandering-earth-ui/references/look.jpg)

**非官方同人项目，和电影出品方没有关系。** 画面、屏幕、机器和模型都是自己建模、自己画的，没有用电影截图、徽章和片名字形。

## 能做什么

**画面和屏幕**：毛笔大字、五套部门配色的密集屏幕、从房间推进屏幕的镜头、真正给人用的软件界面。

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

或者只要文件夹：

```bash
git clone https://github.com/0oKevino0/wandering-earth-skill
mkdir -p ~/.claude/skills && cp -r wandering-earth-skill/skills/wandering-earth-ui ~/.claude/skills/
```

**Claude 应用**：把 `skills/wandering-earth-ui` 这个文件夹压成 zip，在技能（Skills）设置里上传。

**别的 AI**：让它先读 `skills/wandering-earth-ui/SKILL.md`。里面都是普通的 Markdown、Python 和 HTML，不依赖某一家的模型。

装好以后直接说要做什么：

- “用流浪地球的风格，给我们的机器人社做一个招新页”
- “做一块冷冻机房的监控屏，三号机组过热”
- “设计一个能打印的耳机架，要像基地里的设备”

## 直接打印

不用 AI 也行：STL 在 [`prints/`](prints/)，已经摆成躺在打印床上的样子，不开支撑。

**这两件还没有人真的打印过。** 做过的是：零件之间不打架、逐层检查、用两种机器的配置切过片。松紧、漆面、台灯的温度都没有实测。

有打印机的话，先打一根肋柱（`04-pier`）和一片号牌（`03-number-07`），然后[告诉我们结果](../../issues/new?template=print-report.yml)。打坏了更要说，尺寸表就靠这个改。

台灯要通电：只用 5 V USB，装之前请懂电的人看一遍，第一次点亮守着它。

## 自己跑脚本

```bash
cd skills/wandering-earth-ui
pip install numpy opencv-python-headless pillow fonttools brotli playwright "manifold3d>=4"
python scripts/new_page.py ../../mysite --from single          # 开一页，再改成自己的
python scripts/brush.py 北港 -o title.webp --role title         # 写毛笔字
python assets/print/caddy.py -o caddy --number T-08            # 换个编号，重新生成一套 STL
python scripts/print/inspect_print.py caddy                    # 查能不能打
```

每个脚本加 `-h` 看用法。渲实景图和产品图另外要 `pip install bpy OpenEXR`，切片要装 PrusaSlicer。脚本在 Linux、Python 3.11 以上跑过，macOS 和 Windows 还没试过。

## 仓库里有什么

```
skills/wandering-earth-ui/   skill 本体：SKILL.md 入口，references/ 说明，assets/ 零件和例子，scripts/ 脚本
prints/                      两件东西的 STL 和零件表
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

看 [CONTRIBUTING.md](CONTRIBUTING.md)。最缺的是真打出来的结果和照片。

界面的版式规律参考过 Behai_Design 独立还原的[《流浪地球2》界面作品](https://www.zcool.com.cn/work/ZNjUzNzExMzY=.html)，谢谢。
