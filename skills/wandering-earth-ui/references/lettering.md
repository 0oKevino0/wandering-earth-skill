# 毛笔大字

画面上的中文大字全是毛笔。这是最省力、也最管用的一步：同一张图，标题换成毛笔，立刻就往《流浪地球》那边靠过去。

## 写哪些字

| 角色 `--role` | 用在哪 | 颜色 | 样子 |
|---|---|---|---|
| `title` | 片名、章节名，三到五个字 | 朱红 | 飞白重，墨点多 |
| `hit` | 一个动作：点火、起航、撤离 | 朱红 | 最干最狂，只写两三个字 |
| `card` | 地名，字卡第一行，四个字最好 | 米白 | 干净一些 |
| `line` | 字卡第二行，六到八个字 | 米白 | 最干净，缩小了也认得出 |
| `--digits` | 倒计时的大数字 | 朱红 | 每个数字两种写法，挨着的两个相同数字不会一模一样 |

一场戏里红色的毛笔字只出现一次。每张字卡都用红的，红就不说明任何事了。

**怎么起名字。** 第一行是地方，第二行是房间，念出来像广播：“昆仑基地 / 行星发动机控制塔”“北港码头 / 构件吊装调度室”“地下四千米 / 联合指挥大厅”。英文两行，全大写，直译。不用电影里的地名组合和机构名。

## 用脚本写

```bash
pip install numpy opencv-python-headless pillow
python scripts/brush.py 北港码头 -o mysite/ink/port.webp --role card
python scripts/brush.py 构件吊装调度室 -o mysite/ink/room.webp --role line
python scripts/brush.py 起航 -o mysite/ink/go.webp --role hit --seed 5
```

每次跑完会打印一行 `<img …>`，宽高和类名都填好了，直接贴进页面。除了第一场戏，把 `src` 改成 `data-src`，图就会到了那一场再加载。

**写完一定要看图。** 同一个词换三四个 `--seed`，挑最好的一张。看这几点：

- 字还认得出吗？笔画多的字（港、装、器、警）最容易糊，`--dry .24 --fray .4` 会干净些。
- 几个字高矮一样、站得笔直，就是字库感。用 `--set` 逐字调：

```bash
python scripts/brush.py 移山工坊 -o title.webp --role title --set "移:1.12,0,-.02,-2 山:.92,.0,.06,1.5,1.1 工:.94,.02,.05,-1,1.08 坊:1.1,.02,0,2"
#                                                          字:大小,与前一字的间隔,上下移动,旋转角度,横向拉伸（后四项可省）
```

  头尾两个字大一点，山、工、四这类矮字放低、拉宽，相邻两个字的倾斜方向相反。
- 飞白顺着笔画走吗？飞白应该像一根根笔毛拖出来的，不是撒上去的噪点。
- 缩到真正显示的大小再看一次。字卡第二行显示时只有五六十像素高。

字形来自志莽行书（SIL OFL 1.1，字体在 `scripts/fonts/`）。换别的行书用 `--font`，先看授权。库里没有的字脚本会直接说，换个说法，或换字体。阿拉伯数字不要用字库里的，它的 4 像 9；用 `--digits` 或者 `assets/ink/red-*.webp`。

## 没有 Python：在浏览器里写

同一套算法的浏览器版是 `assets/kit/brush.js`。把 `scripts/fonts/zhi-mang-xing.woff2` 复制到页面的 `kit/fonts/`，然后：

```html
<img class="ink l1" data-brush="北港码头" data-role="card" alt="北港码头">
<img class="ink l2" data-brush="构件吊装调度室" data-role="line" data-seed="4" alt="构件吊装调度室">
…
<script src="kit/brush.js"></script>
```

页面一打开就写好。每张要算一到三秒，会卡住页面一下，字体文件也有 1.9 MB，所以能跑 Python 就先跑 Python。只能交一个 HTML 文件、又读不到本地字体时，把 `Brush.font` 指到能访问的字体网址。

两条路都走不通，就用 `assets/ink/` 里现成的字和数字，把内容写成这些词能用的样子；不要退回黑体大字。

## 字卡怎么拼

```html
<div class="card">
  <h2><img class="ink l1" data-src="ink/port.webp" width="1113" height="300" alt="北港码头">
      <img class="ink l2" data-src="ink/room.webp" width="1398" height="250" alt="构件吊装调度室"></h2>
  <p class="en">NORTH PORT<br>LIFTING CONTROL ROOM</p>
</div>
```

左边一条橙红竖条（`film.css` 自动加），第一行大、第二行小，下面两行英文。放在画面左下，后面压一层从角落出来的暗影，字才立得住。手机上字卡在画面上方的黑处。

片名直接压在画面上，用 `.ttl`；压在浅色天空上加 `.sky`，小字会变深。倒计时用 `.cd`，黑场字卡用 `.black`，片尾用 `.fin`。例子都在 `assets/film/index.html`。

## 一处要说清的取舍

电影里的地名字卡是书法字拼出来的，配 Rajdhani；而“距……还剩……”那种倒计时字卡，中文是粗黑体，数字是 DIN 1451（影迷的辨认，见 `film-facts.md`）。这里把倒计时也写成毛笔，是为了整站的大字只有一种声音。想贴着电影做，就把倒计时那一场换成粗黑体加 `WE DIN` 数字，其余不动。
