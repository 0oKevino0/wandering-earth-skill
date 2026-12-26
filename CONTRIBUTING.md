# 一起做 / Contributing

## 最缺的三样

1. **真打出来的结果。** 用[试打反馈](../../issues/new?template=print-report.yml)。说清机器、料、哪件、差多少毫米。
2. **换一个题目做的作品。** 用 skill 做一页、一块屏或一件东西，把过程里卡住的地方写进 issue。
3. **自己电脑上跑 `python tests/smoke.py` 的结果。** 有坏的，把那几行贴进 issue，写上系统和 Python 版本。

## 改东西之前

- 改了尺寸表里的数，说明是打过的、切过的，还是算的。没打过就写没打过。
- 改了建模脚本，把三道检查重跑一遍：生成、`inspect_print.py`、`slice_print.py`。
- 改了脚本，跑一遍 `python tests/smoke.py`。
- 改了页面零件，跑 `scripts/check.py`，附桌面和手机两张截图。
- 代码用 `black .` 和 `npx prettier@3 --write .` 排版，配置在仓库里。排版单独一次提交，不要和改动混在一起。
- 新加图片、字体、贴图，写清来源和许可，记进 `THIRD_PARTY.md`。说不清来源的不收。

## 不收的

- 电影截图、预告片画面、联合政府徽章、550 系列计算机的名字和正脸、片名字形、角色和演员的脸，以及描摹它们的东西。
- 照着剧照复刻片中某一件道具的模型。要自己的造型。
- 武器和武器道具：枪、弹、炮，它们的零件、外壳、模型和仿制品，不管多小。
- 让人误以为是官方的页面。

提交就表示同意：代码和文字按 MIT，图片和模型按 CC BY-NC 4.0 提供。

---

**In English:** print reports are what we need most, failures included. Run `python tests/smoke.py` after changing a script, and format with `black .` and `npx prettier@3 --write .` in a commit of its own. Say whether a number was printed, sliced or calculated. List the source and license of any new picture or font. Please don't send film stills, emblems, replicas of a specific film prop, or weapons and weapon props of any kind. Code and text are contributed under MIT, pictures and models under CC BY-NC 4.0.
