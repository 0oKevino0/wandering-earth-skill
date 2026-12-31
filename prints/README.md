# Print files

**English** · [简体中文](README.zh-CN.md)

Already lying the way they should print, in millimetres, without supports. 0.4 nozzle, 0.2 layer height, three walls.

**Nobody has printed these yet.** Fit, paint and temperature are untested. Start with one `lamp/04-pier` and `lamp/03-number-07`. If the pier slots in and the digits hold together, print the rest.
Then send a [print report](../../../issues/new?template=print-report.yml).

## lamp: engine lamp

172 across, 264 tall. Every part fits a build volume of 180 × 180 × 180. Sliced with an Ender-3 profile the whole set takes about 59 hours, with an MK4 profile about 24. About 225 g of PETG and 240 g of PLA.

| File | Qty | Filament | Infill | Color |
|---|---|---|---|---|
| `01-base` | 1 | PETG | 40% | dark gray |
| `02-terraces` | 1 | white PLA | 15% | mid gray outside, left white inside |
| `03-number-07` | 1 | PETG | 100% | dark gray |
| `04-pier_x16` | **16** | PLA | 20% | off-white |
| `05-tower` core | 1 | PETG | 25% | dark gray |
| `06-ring` throat ring | 1 | PETG | 40% | dark gray |
| `07-plume` light column | 1 | white PETG | 0, with a 4 mm brim | leave unpainted |
| `08-funnel` | 1 | white PETG | 0 | leave unpainted |
| `09-crane_x3` | **3** | PETG | 100% | orange |

Don't swap the parts near the light to PLA. Use 5 V USB lights only, with a strip of 5 W per metre or less. Have someone who knows electrics look it over before you assemble it, and stay with it the first time it is lit.

## caddy: desktop tool crate

132 wide, 97 deep, 135 tall. About 32 hours with an Ender-3 profile, about 11 with an MK4 profile. About 225 g of PLA and 85 g of PETG.

| File | Qty | Filament | Infill | Color |
|---|---|---|---|---|
| `01-body` | 1 | PLA | 12% | off-white |
| `02-front-frame` | 1 | PETG | 30% | dark gray |
| `03-drawer` | 1 | PLA | 15% | mid gray |
| `04-lid` | 1 | PETG | 30% | dark gray |
| `05-handle` | 1 | PETG | 40% | orange |
| `06-foot_x2` | **2** | PETG | 40% | dark gray |
| `07-latch` | 1 | PETG | 100% | orange |
| `08-number-T-21` | 1 | white PLA | 100% | off-white |

The handle has not been checked for strength. Don't carry more than one kilogram.

## Screws, lights and assembly

See [`assets/print/README.md`](../skills/wandering-earth-ui/assets/print/README.md) (in Chinese). To change the number or a dimension, edit `lamp.py` or `caddy.py` in the same folder. The set is rebuilt in seconds.

Licensed under CC BY-NC 4.0: print, change and share them with credit. Don't sell them.
