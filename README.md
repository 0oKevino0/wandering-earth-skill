# Wandering Earth design skill

**English** · [简体中文](README.zh-CN.md) · [Live examples](https://0okevino0.github.io/wandering-earth-skill/)

An open-source design skill (流浪地球设计 skill) for Claude Code, Codex, Cursor and other AI assistants. It makes web pages, control-room screens, title cards and 3D-printed objects look like they belong in *The Wandering Earth 2* (流浪地球2).

![Screen recording: BUILD IT in red brush strokes over a construction yard, a push into a live control screen, the same machine at night, then the sign-up section](docs/demo.webp)

That is a web page being scrolled: a recruiting page for an invented school robotics club. The rooms are pre-rendered. The screens are live SVG you can click, and the last part is ordinary HTML you can read and act on.

**An unofficial fan project, not connected with the film's producers.** Every picture, screen, machine and model here was modelled and drawn for this project. No film stills, emblems or title lettering are used.

## Your own machine, everywhere

The skill has your assistant build one small model of the thing your page is about, out of boxes and cylinders. Then it uses that model four times.

![Four pictures of one small robot: as a wireframe on a screen, mountain-high in a construction yard, outside a control-room window, and lit up at night](docs/one-machine.jpg)

So a page for a bakery doesn't look like a page for a robotics club. The one above came from [`mule.py`](skills/wandering-earth-ui/assets/club/mule.py), about 150 lines.

## What it makes

- **Pages.** Big brush titles, shots that push from a room into a monitor, then a section with the facts, the list and one button.
- **Lettering.** Chinese and English in one hand. The English alphabet was written for this project, stroke by stroke, the way someone trained in Chinese running script would write it. Two of the same letter in one word never look alike.
- **Screens.** Dense boards in five department palettes, with one thing going wrong on each. Every number on them follows from a short list of facts.
- **Software people really use.** The same look with readable type, keyboard access and honest empty and offline states.
- **Printable objects.** How to choose between "reads as a building" and "reads as a tool", block out the mass, split it into parts, paint, weather and light it. Comes with a parts library and three printability checks.

![Red brush lettering: the Chinese word for ignition beside the English word IGNITION, then the whole alphabet, the digits, and a place name in both languages](docs/brush.jpg)

| Megastructure: engine lamp | Equipment: desktop tool crate |
|---|---|
| ![Engine lamp, rendering](skills/wandering-earth-ui/references/print-lamp.jpg) | ![Tool crate, rendering](skills/wandering-earth-ui/references/print-caddy.jpg) |

The lamp and the crate are renderings.

## Install

**Claude Code**

```bash
claude plugin marketplace add 0oKevino0/wandering-earth-skill
claude plugin install wandering-earth-ui@wandering-earth-skill
```

**Codex, Cursor and other coding agents**

```bash
npx skills add 0oKevino0/wandering-earth-skill
```

**Claude app**: zip the `skills/wandering-earth-ui` folder and upload it in the Skills settings.

**Anything else**: have it start from `skills/wandering-earth-ui/SKILL.md`. It is plain Markdown, Python and HTML.

Then ask for what you want:

- "Make a recruiting page for our robotics club in the Wandering Earth style"
- "Design a monitoring screen for a cold-storage plant. Unit 3 is overheating"
- "Design a printable headphone stand that looks like equipment from the base"

The guides are written in Chinese, because the look comes from a Chinese film and its fans. You don't have to read them: ask in English, and you get English answers and English pages.

## Print without any AI

STL files are in [`prints/`](prints/), already lying the way they should print, without supports.

**Nobody has printed these yet.** They passed a clash check and a layer-by-layer check, and were sliced with two printer profiles. Fit, paint and the lamp's temperature are untested.

If you have a printer, start with one pier (`04-pier`) and the number plate (`03-number-07`), then [tell us how it went](../../issues/new?template=print-report.yml). Failures help most.

The lamp needs power: 5 V USB only. Have someone who knows electrics look it over first, and stay with it the first time it is lit.

## Run the scripts yourself

```bash
cd skills/wandering-earth-ui
pip install numpy opencv-python-headless pillow fonttools brotli playwright "manifold3d>=4"
python scripts/new_page.py ../../mysite --from club                             # start from the page in the recording
python scripts/brush.py "HOLD FAST" -o ../../mysite/ink/title.webp --role title  # write a title with the brush
python scripts/blender/render.py day --draft --hero assets/club/mule.py:mule -o ../../mysite/plates   # needs: pip install bpy OpenEXR
python assets/print/caddy.py -o ../../caddy --number T-08                       # rebuild the STL set with another number
```

Add `-h` to any script for its options. Slicing needs PrusaSlicer. To see whether everything runs on your machine, use `python tests/smoke.py` from the top folder; the same test is set up to run on Windows, macOS and Linux for every change.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Print results and photos are what this needs most.

The screen layouts were studied from Behai_Design's independent [recreation of the film's interfaces](https://www.zcool.com.cn/work/ZNjUzNzExMzY=.html). Thank you.

## License

| Part | License |
|---|---|
| Code and guides | [MIT](LICENSE) |
| Pictures, brush-lettering pictures, STL models | [CC BY-NC 4.0](LICENSE-ASSETS.txt) |
| Fonts, Earth imagery, coastlines | Their own licenses, see [THIRD_PARTY.md](THIRD_PARTY.md) |

*The Wandering Earth* belongs to its author and producers, and nothing here licenses it. The producers have [said publicly](https://www.ithome.com/0/676/186.htm) (in Chinese) that they welcome fan works but do not allow them to be commercialised without permission. Please label what you make as unofficial fan work.
