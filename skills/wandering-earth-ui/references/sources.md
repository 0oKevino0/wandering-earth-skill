# 出处和授权

## 这个 skill 里的东西从哪来

| 东西 | 来源 | 授权 |
|---|---|---|
| 实景图、房间、人、机器、线框模型、毛笔字图片 | 自己建模、渲染、生成，没有用电影素材 | CC BY-NC 4.0：署名、不商用，见 `LICENSE.txt` |
| 发动机台灯、桌面工具舱的造型和零件（`assets/print/`） | 自己设计，原创造型，不是片中某一件的复制 | 同上 |
| 英文、数字、标点的毛笔笔画（`assets/kit/brush.js` 里的 `LETTERS`） | 照行书笔法自己写的 | 在代码里，和代码一样是 MIT |
| 地球影像（`moon-thrusters`、`earth-engines`、`globe`） | NASA Blue Marble、Black Marble，经 npm 包 three-globe | 影像为公有领域；three-globe 为 MIT，© 2019 Vasco Asturiano |
| 月面（`moon-thrusters`、`moon`） | 环形山和明暗全部由 `moon_tex.py` 生成，没有用现成的月面图 | 同第一行 |
| 海岸线（`map.js`） | Natural Earth | 公有领域 |
| 志莽行书 Zhi Mang Xing | ZhiMangXing Project Authors，Google Fonts | SIL OFL 1.1，授权文本在 `scripts/fonts/` |
| Rajdhani | Indian Type Foundry | SIL OFL 1.1，授权文本在 `assets/kit/fonts/` |
| D-DIN | Datto，照德国工业标准 DIN 1451 做的 | SIL OFL 1.1，同上 |
| 思源黑体 / Noto Sans SC Medium（4135 字的子集） | Adobe、Google | SIL OFL 1.1，同上 |

用这些图做页面时，片尾写上地球影像和字体的来源，并写一句：**非官方同人作品，和电影出品方没有关系。**

代码和说明文字是 MIT。《流浪地球》系列的权利属于原作者和出品方，这些许可都不包含它们；片方公开说过鼓励二创，但没有许可不能商业化 https://www.ithome.com/0/676/186.htm 。

## 界面语法参考

Behai_Design 在站酷发布的《流浪地球2》界面还原作品 https://www.zcool.com.cn/work/ZNjUzNzExMzY=.html 。那是影迷独立完成的还原，不是片方文件。这里学的是版式规律（分栏、线条、密度、状态的样子），屏幕、机器和文字都是另外画的。它抬头字卡里夹着几个毛笔写的字母和数字，英文毛笔的粗细和收笔参考了那种写法，整套字母是另外写的。看它可以，照搬它的某一块屏不行。

## 想自己看资料

| 资料 | 看什么 |
|---|---|
| 片方设定集总入口（机核作品集） https://www.gcores.com/portfolios/3130 | 同一件东西在各篇里的外观、操作和环境 |
| 太空电梯篇 https://www.gcores.com/articles/161691 | 工地升降机、海上平台、廊桥 |
| 月球与空间站篇 https://www.gcores.com/articles/161729 | 月面载具、舱体、模块化 |
| 笨笨与门框机器人篇 https://www.gcores.com/articles/161992 | 实体骨架、扫描端、正反两面 |
| UEG 篇 https://www.gcores.com/articles/162106 | 街区、会场、飞控中心 |
| 分镜设计 https://www.gcores.com/articles/164591 | 从人到月球的尺度变化 |
| 门框机器人设计者自述 https://www.gcores.com/articles/163766 | 一个形怎么一版版改过来 |
| 第一部道具访谈 https://www.163.com/dy/article/EB6JU3690514FHED.html | 能拆的都真能拆，金属和翻模各用在哪 |
| 摄影和调色访谈 https://zunzheng.com/news/archives/38398 | 影像风格怎样随地点变 |
| 月球车设计访谈 https://www.sohu.com/a/643302607_120865 | 八边形舱体和对接 |
| 郭帆谈世界观 https://www.jfdaily.com.cn/wx/detail.do?id=580396 | “未来的纪录片” |
| 倒计时字卡的影迷还原 https://github.com/xiaochengzina/TheWanderingEarth2Countdown | 字卡的元素和比例（推测） |
| 《流浪地球2电影制作手记》，朔方等编著，中信出版集团，2023 | 原书，这里没有读到 |

访谈里的草图、成片、影迷的还原是三种东西，引用时说清是哪一种。哪些说法有依据，见 `film-facts.md`。

拆一张画面时用 `assets/templates/observations.csv` 记：资料是谁的，构图分几块，最大最小的字，颜色几种，哪里坏了，能不能再分发。

## 可访问性

正文对比度 4.5∶1、大字 3∶1、不只靠颜色说话、放大到 200% 还能用，出自 WCAG 2.2 https://www.w3.org/TR/WCAG22/ 。
