# 把场景接成一页

一页就是一部滚着看的短片。所有场景叠在同一个固定的画框里，滚到哪，放到哪。引擎是 `assets/kit/film.js`，页面里只写场景。

## 开一页

```bash
python scripts/new_page.py mysite --from single      # 一间房加一块屏，从这里改起最快
python scripts/new_page.py mysite --from film        # 七场戏的完整例子
python scripts/new_page.py mysite --from club        # 三场戏加正文，英文，机器人社招新
```

没有 Python 就手动复制：`assets/kit`、`assets/plates`、`assets/ink`、`assets/lines` 四个文件夹，加上 `assets/single/` 里的全部文件，放进同一个文件夹。

直接双击 `index.html` 也能看，有深度图的静帧除外（浏览器不让本地文件进 WebGL），会退回普通图片。用本地服务器最稳：`python -m http.server -d mysite`。

## 四种场景

```html
<main id="film">

<!-- 1 静帧加片名 -->
<section class="sc" id="open" data-nav="开场" data-len="1.2">
  <div class="pic" data-depth="plates/base-day-depth.png" data-fx="haze" data-at=".70 .55 .455" data-fy=".42">
    <img data-src="plates/base-day.webp" alt="白天的工地：没完工的发动机、塔吊、集装箱和车流"></div>
  <div class="ttl sky"><h1><img class="ink" data-src="ink/title.webp" width="2422" height="760" alt="移山工坊"></h1><p class="en">YISHAN WORKS</p></div>
</section>

<!-- 2 房间加屏幕：滚动时镜头从屋里推进屏幕，推到底屏幕是活的 -->
<section class="sc" id="tower" data-nav="控制塔" data-room="tower" data-board="control" data-focus="0" data-alt="控制塔台里，操作员坐在屏幕前">
  <div class="card">…</div>
</section>

<!-- 3 黑场字卡，然后直接上屏 -->
<section class="sc" id="run" data-nav="自运算" data-board="ignition">
  <div class="black"><div class="card">…</div></div>
</section>

<!-- 4 片尾 -->
<section class="sc" id="end" data-nav="片尾" data-len="1">
  <div class="pic drift" style="--pos-s:18% 50%"><img data-src="plates/earth-engines.webp" alt="…"></div>
  <div class="fin">…</div>
</section>

</main>
<script src="plates/plates.js"></script><script src="kit/screens.js"></script><script src="kit/wire.js"></script><script src="kit/film.js"></script><script src="boards.js"></script>
<script>Film.start({ boards: Boards, countdown: '2027-02-06T00:00:00+08:00' });</script>
```

| 属性 | 意思 |
|---|---|
| `id`、`data-nav` | 跳转用的名字；下面那条里显示的字，两到四个字 |
| `data-len` | 这场戏停几屏。不写就按内容自动算 |
| `data-room` | `plates.js` 里的房间名 |
| `data-board` | `Boards` 里的名字 |
| `data-focus` | 手机上屏幕先露出哪一截，0 最左，1 最右 |
| `data-alt` | 房间图的文字说明 |
| `data-depth`、`data-fx` | 深度图；`haze` 白天的雾，`ignition` 夜里点火和雪，`snow` 只有风雪，`still` 只有视差 |
| `data-at="x y 宽屏x"` | 画面的重点在图里的位置（0 到 1）：手机上以 `x` 为中心裁，宽屏以第三个数为中心 |
| `data-fy` | 上下裁切时以哪里为中心 |
| `--pos`、`--pos-s` | 普通图片的裁切位置，后一个只管手机 |

`Film.start` 还收 `rooms`（自己渲的房间写在这里，不用改 `plates.js`）、`navLabel`、`skipLabel`、`onScene(id)`。引擎自己写到页面上的几个词（重放、跳过片子）跟着 `<html lang>` 走。脚本里可以调用 `Film.to('tower', 1.2)` 跳到某场戏的第 1.2 屏。

倒计时：`countdown` 给一个带时区的时间，屏幕里的 `WE.Clock` 会自己走；`<span data-days="ink/red-"></span>` 换成毛笔的天数；`data-days-text="… IN # DAYS|… IN 1 DAY|… IS HERE"` 写英文，三段分别是多天、一天、已经到了。归零以后带 `data-days-row` 的那一行整个消失，不会变成负数。

## 戏的次序

像剪预告片那样排，不像写目录：

1. 室外大景加片名。先给地方。
2. 一间白天的屋子，推进屏幕。给人，给工作。
3. 一张安静的画面，一个数字。喘口气，也说清为什么急。
4. 一间更大、更暗的屋子。升级。
5. 黑场字卡，弹窗流程。最紧的一段。
6. 重击：两个字，室外夜景。
7. 片尾：一句话，出处。

不用全做。三场就能成立：大景，屋子加屏幕，片尾。明暗要交替，两场暗的挨着就分不出换场。

## 片子后面的正文

画面让人记住，正文让人读、让人点。招新、活动、产品、作品都有这一半：时间、地点、价钱、清单、报名。写在 `</main>` 后面，一块一个 `<section class="after">`。引擎让它从下面推上来盖住画面，底下那条里自动加上它的名字：

```html
</main>
<section class="after" id="posts" data-nav="岗位">
  <div class="side">
    <header class="name"><h2><img class="ink l1" data-src="ink/crew.webp" width="814" height="300" alt="招人"></h2><p class="en">SIX POSTS OPEN</p></header>
    <figure class="keyed"><img data-src="lines/mule-w.webp" width="736" height="1021" alt="机器人的线稿，1 在升降架上……"><b style="left:42%;top:49%">1</b></figure>
  </div>
  <div>
    <div class="txt"><p class="lead">两三句话，说清这是什么、差什么。</p><p>再一段，打消顾虑。</p></div>
    <table class="list"><thead><tr><th scope="col">岗位</th><th scope="col">做什么</th><th scope="col">时间</th></tr></thead>
      <tbody><tr><td><b>1</b>升降架</td><td>换掉弯的链轮，让它升过 92 厘米。</td><td>每周 4 小时</td></tr></tbody></table>
    <p class="acts"><a class="do" href="mailto:join@…">报名</a><span>join@…，或者周二下午直接来</span></p>
  </div>
</section>
```

| 类名 | 用在哪 |
|---|---|
| `.after` | 一块正文。左窄右宽两栏，手机上叠成一列 |
| `.side` | 左栏，往下滚的时候留在原地。毛笔小标题 `.name`，下面可以放一张线稿 |
| `.keyed` | 图上编号，和清单里的 `<td><b>1</b>` 对得上。图用主角机器的线稿：哪个岗位、哪项功能管哪一处，一眼看清 |
| `.lead`、`.txt` | 开头那段大一号；正文一行不超过四十个汉字 |
| `.facts` | 三四个关键事实：`<dl class="facts"><div><dt>时间</dt><dd>周二、周四</dd><dd>15:30 到 17:30</dd></div>…</dl>` |
| `.list` | 清单，三列以内，手机上一行拆成一块。已经满了的行加 `class="off"` |
| `.acts`、`.do` | 一块正文只放一个实心按钮，其余用带下划线的字 |
| `.ask` | 一问一答，里面放 `<details><summary>问</summary><p>答</p></details>` |

- **必须让人知道的事都要写进正文**，时间、地点、价钱、怎么报名，不能只出现在屏幕里。屏里的字是画面，手机上读不全，读屏软件也读不到。
- 后面有正文的页面，片子放三场就够，别让人滚二十屏才看到报名。用键盘的人第一下 Tab 就是“跳过片子，看正文”，引擎自动加。
- 按钮写按下去会发生什么：`报名`、`写信问一个位置`。不写 `立即开启`。按钮是写信或打电话的，旁边把地址、号码也写成看得见的字：不少人的浏览器点了没有反应。
- 不加圆角卡片、阴影和图标。这一块靠亮线、灰表头和大数字撑起来，和屏幕是同一套东西。
- 非官方声明、出处放在最后一块的末尾，用 `<small>`。

## 推镜头的算法

每一层是一张平面图，离镜头 `d` 米。镜头往前走 `c` 米，这一层放大 `d / (d − c)` 倍。屏幕在 5 米外，人在 3.7 米外，走到 3 米时屏幕放大 2.5 倍，人已经放大 5 倍、滑出画面了。`plates.js` 里 `d` 和 `people` 就是这两个数，乱填会让人和屋子粘在一起。

滚动的节拍（单位是一屏高）：停 .55，推 1.45，之后每块标签屏 .85。屋子在最后一小段路上淡掉，画面下面的屏幕按钮在走到八成时出现。

## 画框和手机

- 宽屏：画面是 2:1 的一条，上下黑边；推进屏幕时黑边退开。
- 窄屏（小于 860）：画面占屏高的五成二，从二成七的地方开始，上面的黑处放字卡，下面留给按钮。屏幕比手机宽，左右能拖。
- 底下一条：刻度、进度、场景名、屏幕按钮。手机上按钮挪到它上面，44px 高。

## 看不见的部分

- 每张毛笔字都有 `alt`，标题在 `h1`、`h2` 里，读屏软件能按标题走。
- 每块屏有一句 `label`，说清楚屏上发生了什么。屏里的小字只是纹理，任何人必须知道的事要在画面外再写一次。
- 图片按需加载：到了这一场才取这一场和下一场的图。
- 键盘：场景名和按钮都能 Tab 到，焦点有框；有正文的页面，第一下 Tab 能直接跳到正文。

## 一个 HTML 装下全部

能跑 Python 就用 `new_page.py --inline`。只能手写时，按这个次序拼：

1. `kit/fonts.css`、`screens.css`、`film.css` 的内容放进 `<style>`，里面的 `url(fonts/…)` 换成 data 网址；放不下就删掉那一行，用系统字体顶着。
2. 图片全部转成 data 网址，放进一个对象，写在所有脚本前面：`<script>window.ASSETS = { 'plates/tower.webp': 'data:image/webp;base64,…' }</script>`。页面和屏幕里照旧写 `plates/tower.webp`，引擎会自己去对象里找。页面里的 `<img>` 要写 `data-src`，写成 `src` 的不会去找。
3. `plates.js`、机器的 `.js`、`screens.js`、`wire.js`、`film.js`、`boards.js` 依次放进 `<script>`。
4. 毛笔字没有图，就用 `brush.js`，中文要把 `Brush.font` 指到能打开的字体网址，英文不用字体。

## 交付之前

```bash
python scripts/shoot.py page mysite -o out          # 1440 和 390 两种宽度各拍一遍，拼成一张
python scripts/check.py mysite                      # 缺文件、缺说明、不像的写法
python scripts/new_page.py --subset mysite          # 中文字体切小：570 KB 变几十 KB
python scripts/new_page.py --prune mysite           # 删掉没用到的图和字
python scripts/new_page.py --inline mysite -o page.html   # 只能交一个文件时，全部塞进去
```

裁过字体再改文字，要重新 `--subset`。`--prune` 以后再 `shoot.py` 看一遍，确认没删错。单文件版会大不少：一间房一块屏约 1 MB，七场的约 6 MB。
