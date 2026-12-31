---
name: wandering-earth-ui
description: Wandering Earth design skill. Makes websites and landing pages, sci-fi control-room screens and dashboards, app interfaces, posters, brush-lettered title cards, and 3D-printable models, lamps and equipment cases look like The Wandering Earth 2. Use it for Wandering Earth style, planetary engines, mission-control screens, countdown cards or Chinese heavy-industry sci-fi, and when a page, print or object should look more like the film. 流浪地球设计 skill，做出《流浪地球2》那种样子：网页、屏幕界面、字卡、海报、软件，还有能三维打印的模型、台灯、设备外壳。带零件库、实景图、建模和检查脚本。说到流浪地球风格、行星发动机、指挥大厅大屏、倒计时字卡、中国重工业科幻，或者想让页面、3D 打印件、实物更像流浪地球时用。
license: 代码和文字 MIT；图片和模型 CC BY-NC 4.0；字体见各自的 OFL 文件。全文在 LICENSE.txt
---

# 流浪地球2 风格：画面、屏幕、毛笔字、实物

目标一句话：**真实的房间里，一群人盯着一面密得读不完的屏，屏上一条大字说出事了；画面上的中文大字，是毛笔写的。**

做成实物时，这句话换成：**拿在手里，看得出它怎么受力、怎么装、谁碰过；凑近了，像真有人在里面上班。** 实物走“做实物”那一节，不走九步。

先打开这几张图，记住这个样子，后面每一步都拿它对照：

- `references/look.jpg`：成品页面，宽屏；`references/phone.jpg`：手机
- `references/club.jpg`：英文页，片子后面带正文。注意同一台机器在屏幕里、工地上、窗外和夜里各出现一次
- `references/boards-1.jpg`、`references/boards-2.jpg`：成品屏幕，十块，五套部门色
- `references/print-lamp.jpg`、`references/print-caddy.jpg`：实物的两类样子，一座发动机，一只工具舱（渲染图）

画面让人认出来的是四根柱子，缺一根就会掉回“普通科幻界面”：**世界**（屏幕长在真实的房间里）、**字**（画面大字全是毛笔）、**屏**（每个部门一套颜色，满幅亮线，一条大状态）、**镜头**（宽银幕，切黑，从房间推进屏幕）。为什么是这四样，读 `references/look.md`，十分钟，值得。

## 用哪种文字

这些说明是中文写的，和成品用什么文字没有关系。

- **跟人说话**，用对方写来的语言，进度、问题、交付说明都是。
- **页面上的字**，跟着看页面的人走。对方用英文提需求，页面就全是英文，`<html lang="en">`，标题、按钮、图片说明一个不漏。不要自作主张放中文：对方读不了，也没法替你检查。
- **英文大字照样是毛笔，和中文同一支笔**：`brush.py "BUILD IT"` 会一笔一笔写出来。不要拿现成的英文笔刷字体代替，那样像恐怖片海报，不像这部片子。一行一到三个词；词长就拆成两张图，上下摞。
- 对方想要中文字的味道，就放一两个字当图，旁边用英文写明意思，并告诉对方那是什么字。
- 屏幕里本来就是英文，不用动。双语大字条的中文那一行，换成英文短句。

## 先看要做的是哪一种

| 要做什么 | 从哪开始 | 主要读 |
|---|---|---|
| 招新、活动、产品、作品：片子后面还有要读、要点的正文 | `new_page.py --from club`（英文例子） | `page.md` |
| 纯看的首页、片头、展示页 | `new_page.py --from film` | `page.md` |
| 一个地方加一两块屏，或者第一次试 | `new_page.py --from single` 或 `--from tunnel` | `page.md`、`screens.md` |
| 真正给人用的软件、看板、小工具 | `new_page.py --from tool` | `tools.md` |
| 把已有的页面改过来 | 先把大字换成毛笔，再加一场实景，再换屏幕，一步一看 | `mistakes.md`、`page.md` |
| 一张界面图，拿去做海报、视频、投影 | 写一块屏，`shoot.py board` 导出 | `screens.md` |
| 只要毛笔标题 | `brush.py` | `lettering.md` |
| 三维打印的模型、台灯、摆件、设备外壳 | “做实物”那一节，从 `lamp.py` 或 `caddy.py` 改 | `physical.md`、`print.md`、`finish.md` |
| 已经有 STL，想让它更像 | 先看 `mistakes.md` 的实物表，再改形；只改漆读 `finish.md` | `print.md`、`finish.md` |
| 图纸、铭牌、喷漆字标、标志 | `drawing.py`、`logo.py` | `physical.md`、`marks.md` |

再看手边有什么工具：

| 你能做什么 | 走哪条路 |
|---|---|
| 能跑 Python，能开 Chrome | 全部脚本都能用，按下面九步走 |
| 只能读写文件 | 复制 `assets/`，大字用浏览器版 `assets/kit/brush.js`，场景用现成的图 |
| 只能交一个 HTML | 有 Python 就 `new_page.py --inline`；没有就把用到的脚本、样式、图片手动写进去，图片转成 data 网址，放进 `window.ASSETS` |
| 不能自己截图 | 照 `single` 例子的坐标改字、改数、换机器，少动布局；交的时候说明没有看过图，请对方看 |
| 没有 Blender | 用 `assets/plates/` 现成的六张；有照片或生图工具，用 `square_screen.py` 校成能用的房间。实物就不出图，交 STL 和尺寸 |
| 会用别的 CAD | 实物用自己的 CAD 建，尺寸表和检查脚本照用 |

## 九步

命令里的 `scripts/` 是这个 skill 文件夹里的，`mysite` 换成你自己的页面文件夹，放在 skill 外面。每个脚本加 `-h` 就能看到用法。一次装齐：

```bash
pip install numpy opencv-python-headless pillow fonttools brotli playwright      # 另外要有 Chrome，没有就 python -m playwright install chromium
```

**1. 先定出了什么事。** 填 `assets/templates/brief.md`：在哪，谁在值班，这一班出了什么事，坏了以后是什么样。再写六到十个事实（编号、坏的是哪台、下一件事几点），所有屏幕的数字都从这里推。没有事的屏幕只是一张好看的纹理。

**2. 开一页。**

```bash
python scripts/new_page.py mysite --from single
```

**3. 写毛笔字。** 地名四个字左右，房间六到八个字。每个词换几个 `--seed`，看图挑。

```bash
python scripts/brush.py 北港码头 -o mysite/ink/port.webp --role card
python scripts/brush.py 构件吊装调度室 -o mysite/ink/room.webp --role line
```

**4. 搭主角机器。** 题目换了机器就要换，不要用现成的发动机充数。写一个几十行的函数，`wire_model.py` 变成屏幕里会转的线框和设备卡里的白图、红图。同一个函数，第 6 步还能放大成远处的巨物。读 `machines.md`。

**5. 画屏幕。** 在 `mysite/boards.js` 里写。先选一套部门色 `WE.dept.xxx`，再从六种布局里挑一种，用零件拼。读 `screens.md`，它有零件表和每种布局的坐标。

**6. 定场景。** 现成的房间：`tower` 白天的控制塔台，`hall` 地下指挥大厅。现成的大景：白天基地、夜里点火、月球、地球。能装 Blender 就把画面换成自己的，这一步最能让它不像别人的：

```bash
python scripts/blender/render.py day   --hero mysite/crane.py:crane -o mysite/plates                 # 你的机器有山那么高，立在工地上
python scripts/blender/render.py tower --hero mysite/crane.py:crane --screens screens --uniform "NORTH PORT|LIFT CREW" -o mysite/plates
```

一台半人高的学校机器人这样放大以后，照样撑得起一部片子，`assets/club/` 就是。读 `scenes.md`。

**7. 接起来。** 改 `mysite/index.html`：场景的次序、字卡、每场停多久。明暗要交替。时间表读 `motion.md`。有要读、要点的内容，写成 `<section class="after">` 接在片子后面，不要塞进画面里，写法在 `page.md`。

**8. 看图，改。** 这一步不能省，做三轮以上：

```bash
python scripts/shoot.py page mysite -o out                       # 宽屏和手机各拍一遍，拼成 out/wide.jpg、out/phone.jpg
python scripts/shoot.py board mysite lifting -o out/lifting.png  # 单独看一块屏，原大
```

装不了 Playwright 就用你自己的截图工具，宽屏和手机各看一遍。把图和那几张样图并排看，按 `references/mistakes.md` 找症状，一次改一处。每一种状态都要看到。

**9. 查，收拾，交。**

```bash
python scripts/check.py mysite              # 缺文件、缺说明、对比度、不像的写法
python scripts/new_page.py --subset mysite  # 中文字体切小
python scripts/new_page.py --prune mysite   # 删掉没用到的
```

交的时候说清：看过哪几种宽度，哪些是自己编的示例数据，哪些没有试过。

## 做实物

先分清是**巨构**（读成一座建筑：小窗、环路、货箱、塔吊，螺丝全藏）还是**设备**（读成一件工具：切角、深色框、真螺丝、把手、标签）。规矩几乎相反，别混。然后：

```bash
pip install "manifold3d>=4" numpy                                  # 建模和检查只要这两样；出图另装 bpy opencv-python-headless OpenEXR，切片用 PrusaSlicer
python assets/print/lamp.py -o lamp                                # 先跑一遍例子，看它怎么写的，再复制一份改成自己的
python scripts/print/inspect_print.py lamp                         # 一层层看：悬空、薄墙、糊死的缝、放不放得进床
python scripts/print/slice_print.py lamp                           # 用真机配置切一遍：时间、用料、警告
python scripts/blender/product.py lamp --view day --draft -o a.jpg # 上漆做旧后的样子；还有 clay 灰模、parts 拆件、lit 点亮、steps 四格
```

1. **说一句话**：它替谁做什么。
2. **灰模**：只有大体块，十几行。看剪影，不对就在这一步改。
3. **并成三到五个大块。** 间距和坡度都不相等。这一条决定像建筑还是像积木，看 `references/print-masses.jpg`。
4. **按颜色和连接拆件**，缝就是零件的边。细节画在平躺的轮廓里，挑出来的地方都接 45°，不用支撑。
5. **要亮的留好光路**：里面空、留白，窗户一路暖、喷流一路冷。先渲一张点亮的小样。
6. **三道检查都过**，打一根试件，六遍漆走完，再打其余的。
7. **拍**：机位贴着桌面，旁边放铅笔。

尺寸表、零件库、每种警告是什么意思在 `references/print.md`；漆、灯、热在 `references/finish.md`。

交的时候分三类写清：算过的、切过的、真打过的。没打过就说没打过。通电的东西只用 5 V USB，写明温度是估算，用之前请懂电的人看一遍。

## 守住这几条

前六条管画面，最后两条管软件和实物，越过去就不像了：

- **画面上的中文大字一律毛笔，屏幕里一律工业字体。** 两边不串。标题用黑体，是最常见的失败。
- **一块屏一套部门色，一条大状态。** 不同的屏可以是不同的部门，同一块屏不能混。
- **屏幕是一个物件。** 先有屋子，再有屏。整页都是界面时，至少留一场室外或室内的画面。
- **三层字号一起在。** 90 以上一条，13 到 20 一片，5 到 9 当纹理。必须读到的信息不放进第三层。
- **线是亮的，角是直的，底是实的。** 不用圆角、毛玻璃、霓虹光晕、渐变标题、表情符号。
- **记号要对着东西。** 标尺量机器，引线指零件。飘着的准星和六边形删掉。
- **给人用的软件另有一套底线**：字不小于 13px，对比度 4.5∶1，能用键盘，断线时说断线。电影屏的微字和假动效不搬进去。
- **实物上每一样东西都说得出用处。** 缝是零件的边，螺丝真的拧着，橙色是手要碰的地方，旧是用出来的。

## 不能做的

- 不用电影截图、预告片画面、联合政府徽章、550 系列计算机的名字和正脸、片名字形、角色和演员的脸。不描、不改一改再用，也不让生图工具去仿某一帧。
- 不照搬参考作品或本 skill 例子里的某一块屏。学布局规律，内容、机器、文字全换成自己的。
- 不做武器和武器道具：枪、弹、炮，它们的零件、外壳、模型和仿制品，多小、多卡通都不做。车、船、飞行器只做工程和民用的。
- 实物的造型也是自己的：不照着剧照复刻片中某一件，不加联合政府徽章。
- 不把做出来的东西当商品卖：片方允许二创，没有许可不允许商业化。
- 页面写上“非官方同人作品，和电影出品方没有关系”（英文页写 unofficial fan work, no connection to the film or its makers）。不把页面做成官方活动、售票或登录页的样子。
- 不把自己定的数值说成片方规范。有依据的说法在 `references/film-facts.md`。

## 文件在哪

```
references/
  look.md        为什么像：四根柱子、五套颜色、字、密度、镜头
  lettering.md   毛笔字：中文、英文，怎么写、怎么挑、怎么拼成字卡
  screens.md     屏幕：六种布局的坐标、零件表、状态
  machines.md    线框机器：怎么搭、怎么拍
  motion.md      时间表：换场、毛笔、弹窗、屏幕里的节奏
  scenes.md      场景图：现成的、换成自己的机器重渲、自己搭、用照片
  page.md        接成一页：场景写法、推镜头、片子后面的正文、手机、交付
  tools.md       真正给人用的软件：状态表、组件、底线
  mistakes.md    哪里不像，改哪一处
  physical.md    实物怎么设计：巨构和设备、灰模、表面、磨损、图纸、交文件
  print.md       三维打印：大中小、拆件、尺寸表、零件库、检查
  finish.md      上漆六遍、两路灯、热、装配、出图
  marks.md       徽标、喷漆字标、编号
  film-facts.md  电影里有依据的和没依据的
  sources.md     出处和授权
assets/
  kit/           零件：screens.js 屏幕，film.js 滚动影片，wire.js 线框，brush.js 浏览器写毛笔，ui.css 软件组件，字体
  plates/        实景图：两间屋子（带人物层），四张大景
  ink/  lines/   现成的毛笔字和红色数字；线框机器、月球、地球、世界地图
  single/        例子：一间塔台加一块屏（北港码头）
  tunnel/        例子：一间大厅加两块屏，正常和涌水两种状态（天山隧道）
  film/          例子：七场戏的完整影片
  club/          例子（英文）：机器人社招新。三场戏加正文，画面和屏幕里是同一台自己搭的机器
  tool/          例子：真正能用的调度台
  print/         例子：lamp.py 发动机台灯，caddy.py 桌面工具舱，README.md 零件表和采购单
  templates/     开工单、状态表、文件核对表、拆画面记录表
scripts/
  new_page.py  brush.py  wire_model.py  shoot.py  check.py  subset_font.py  square_screen.py  logo.py  drawing.py
  blender/render.py     重渲实景图
  blender/product.py    给实物出图：灰模、拆件、上漆、点亮
  print/                wekit.py 零件库，inspect_print.py 能不能打，slice_print.py 真切一遍，heat.py 灯有多热
```
