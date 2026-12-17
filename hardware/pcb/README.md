# PCB

42.5 × 88.5 mm, 2 layers, 1.5 mm, top-side GND pour. All parts are on the top side.

| Top (copper + silkscreen) | Bottom (seen from below) |
|---|---|
| ![Top layer](layout-top.png) | ![Bottom layer](layout-bottom.png) |

The pictures are rendered from the Gerbers in `gerber/`.

## Files

| File | Format | Open with | Status |
|---|---|---|---|
| `solder-fume-extractor.epro2` | EasyEDA Pro project | EasyEDA Pro (free, closed source) | **Original design.** Routed PCB only, there is no schematic in it. This is the board that was built and works. |
| `kicad/` | KiCad project (`.kicad_pro`, `.kicad_pcb`, footprint library) | [KiCad](https://www.kicad.org/) 7 or newer | Converted from the `.epro2` (see below). Loads in KiCad 7.0.11 with 0 unconnected pads. Not yet opened in KiCad 8/9 (they should upgrade it on open). |
| `gerber/`, `gerber.zip` | Gerber X2 + Excellon drill | any PCB fab, [gerbv](https://gerbv.github.io/), FlatCAM, KiCad's Gerber viewer, Sprint-Layout (Gerber import) | Exported from the KiCad conversion. **No board has been ordered from these files yet.** |
| `exports/solder-fume-extractor.step` | STEP (bare board with holes, no component models) | FreeCAD, Fusion, Onshape, any MCAD | Exported from KiCad. |
| `exports/outline-and-courtyards.dxf` | DXF (board edge + part courtyards, mm) | LibreCAD, FreeCAD, Inkscape, any CAD | For enclosure work. |
| `exports/layout-top.svg`, `layout-bottom.svg` | SVG | browser, Inkscape | Vector copy of the layout (bottom is mirrored). |
| `../netlist.md` | Markdown | – | Every net and pin, generated from the `.epro2`. Use it as the circuit reference, since there is no schematic. |

## Ordering the board

Two options:

1. **Safest:** open the `.epro2` in EasyEDA Pro and use *Fabrication → PCB Fabrication File (Gerber)*. This is the source the working prototype came from.
2. Upload `gerber.zip` to your fab. It was generated from the KiCad conversion and checked only on screen (gerbv render, KiCad DRC). Compare it with the layout picture before you order.

## About the KiCad conversion

The KiCad files are produced by [`tools/pcb-convert`](../../tools/pcb-convert/README.md) from the `.epro2`, not drawn by hand. What is carried over:

- every track, via, pad (with its net), the board outline, the silkscreen labels and the top GND pour;
- footprints rebuilt from the EasyEDA pad data: copper is exact, silkscreen and courtyard are simplified (outline rectangles, no fab drawings, no 3D models);
- design rules: 0.127 mm minimum clearance. Three gaps on the original board are 0.136–0.143 mm (FAN_EN next to GND near R3, FAN_PWM_MCU next to FAN_TACH near R5/R6), below EasyEDA's 0.152 mm default but well within normal fab limits.

What is different from the EasyEDA file:

- The GND pour is refilled by KiCad (0.3 mm clearance, 0.254 mm thermal spokes), so its exact shape differs slightly from EasyEDA's fill. The connections are the same.
- Diodes D1–D3 are labelled SS14 in the EasyEDA design; the KiCad file uses SK34SMA, the part listed in the [BOM](../BOM.md). Same SMA footprint.
- No schematic. KiCad's DRC reports only silkscreen warnings (labels touching pads, the RP2040-Zero outline past the board edge where its USB end overhangs).

To rebuild everything after editing the `.epro2`, see [`tools/pcb-convert`](../../tools/pcb-convert/README.md).
