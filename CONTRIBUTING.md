# Contributing

**English** · [简体中文](CONTRIBUTING.zh-CN.md)

## What this needs most

1. **Real prints.** Send a [print report](../../issues/new?template=print-report.yml) with your printer, filament, the part, and how many millimetres it was off. Failures too.
2. **Something made on another subject.** Use the skill for a page, a screen or an object, and open an issue about the places where you got stuck.
3. **The result of `python tests/smoke.py` on your computer.** If something fails, paste those lines into an issue with your system and Python version.

## Before you change something

- For a number in the dimension table, say whether it was printed, sliced or calculated. If nobody has printed it, write that.
- After changing a modelling script, run all three checks again: build it, `inspect_print.py`, `slice_print.py`.
- After changing any script, run `python tests/smoke.py`.
- After changing the page kit, run `scripts/check.py` and attach one desktop and one phone screenshot.
- Format with `black .` and `npx prettier@3 --write .`, in a commit of its own. The settings are in the repository.
- For every new picture, font or texture, add its source and license to `THIRD_PARTY.md`. Material without a clear source can't go in.

Issues and pull requests are welcome in English or Chinese.

## What can't go in

- Film stills, trailer footage, the United Earth Government emblem, the name or face of the 550 series computers, title lettering, the faces of characters or actors, or anything traced from them.
- A model that copies a specific prop from the film. Design your own shape.
- Weapons and weapon props: guns, ammunition, artillery, their parts, housings, models and replicas, at any scale.
- Pages that could be taken for official ones.

By contributing you agree that code and text are offered under MIT, and pictures and models under CC BY-NC 4.0.
