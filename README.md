# wandering-earth-skill

[中文](README.zh-CN.md)

A design skill for AI assistants. It makes web pages, control-room screens, title cards and 3D-printed objects look like they belong in *The Wandering Earth 2*.

![Screen recording: ignition, then the camera pushes from a control tower into a live screen](docs/demo.webp)

That is a web page being scrolled. The rooms are pre-rendered; the screens are live SVG you can click.

![Nine shots: brush titles, control tower, countdown, command hall, ignition](skills/wandering-earth-ui/references/look.jpg)

**An unofficial fan project, not connected with the film's producers.** Every picture, screen, machine and model here was modelled and drawn for this project. No film stills, emblems or title lettering are used.

The guides are written in Chinese. You can still ask for things in English: the model reads the guides, not you. Brush lettering is Chinese only; English titles use an industrial sans.

## What it makes

- **Pages and screens**: brush-written titles, dense screens in five department palettes, shots that push from a room into a monitor, and calmer interfaces for software people really use.
- **Printable objects**: how to choose between "reads as a building" and "reads as a tool", block out the mass, split it into parts, paint, weather and light it. Comes with a parts library and three printability checks.

| Megastructure: engine lamp | Equipment: desktop tool crate |
|---|---|
| ![Engine lamp, rendering](skills/wandering-earth-ui/references/print-lamp.jpg) | ![Tool crate, rendering](skills/wandering-earth-ui/references/print-caddy.jpg) |

Both pictures are renderings.

## Install

**Claude Code**

```bash
claude plugin marketplace add 0oKevino0/wandering-earth-skill
claude plugin install wandering-earth-ui@wandering-earth-skill
```

Or copy `skills/wandering-earth-ui` into `~/.claude/skills/`.

**Claude app**: zip the `skills/wandering-earth-ui` folder and upload it in the Skills settings.

**Other assistants**: ask it to start from `skills/wandering-earth-ui/SKILL.md`.

Then ask for what you want:

- "Make a recruiting page for our robotics club in the Wandering Earth style"
- "Design a monitoring screen for a cold-storage plant. Unit 3 is overheating"
- "Design a printable headphone stand that looks like equipment from the base"

## Print without any AI

STL files are in [`prints/`](prints/), already lying the way they should print, without supports.

**Nobody has printed these yet.** They passed a clash check and a layer-by-layer check, and were sliced with two printer profiles. Fit, paint and the lamp's temperature are untested.

If you have a printer, start with one pier (`04-pier`) and the number plate (`03-number-07`), then [tell us how it went](../../issues/new?template=print-report.yml). Failures help most.

The lamp needs power: 5 V USB only. Have someone who knows electrics look it over first, and stay with it the first time it is lit.

## Run the scripts yourself

```bash
cd skills/wandering-earth-ui
pip install numpy opencv-python-headless pillow fonttools brotli playwright "manifold3d>=4"
python scripts/new_page.py ../../mysite --from film            # start from the page in the recording
python assets/print/caddy.py -o caddy --number T-08            # rebuild the STL set with another number
python scripts/print/inspect_print.py caddy                    # check whether it can be printed
```

Add `-h` to any script for its options. Rendering new scenes also needs `pip install bpy OpenEXR`; slicing needs PrusaSlicer. Everything was run on Linux with Python 3.11 or later. macOS and Windows are untested.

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
