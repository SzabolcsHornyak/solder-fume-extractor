# Solder Fume Extractor

A cheap, battery-powered, foldable soldering fume extractor with a PWM-controlled 140 mm fan and an 8-LED work light, built around an RP2040-Zero and a small hand-solderable PCB. Everything is open: firmware, PCB, 3D-printable enclosure and an assembly guide.

![Overview](docs/images/78-overview-closed.jpg)

## Features

- 12 V 4-pin PWM fan (be quiet! Pure Wings 3 140 mm), 25 kHz PWM, tach (RPM) readout over serial
- 8 × WS2812B LED strip as work light, 8 colours, adjustable brightness
- Tool holders on the left and right side of the base for soldering consumables
- Replaceable 3 mm activated-carbon filter sheet between the grille and the fan guard plate
- Two rotary encoders with push buttons:
  - **Encoder 1** – turn: fan speed (LEDs briefly show a status bar), push: fan on/off
  - **Encoder 2** – turn: LED brightness (never goes fully off), short push: next colour, hold 2 s: LED strip on/off
- Settings are stored in flash and restored at power-up
- Powered by a 2 × 18650 12 V UPS module (LX-2BUPS) via a rocker switch in the +12 V line
- Hinged, 3D-printed housing: the fan tilts from lying flat to upright (−25° … 90°), cable runs through the hinge

| | |
|---|---|
| ![](docs/images/81-fan-up-led-2.jpg) | ![](docs/images/85-internals-top.jpg) |

## Repository layout

| Path | Content |
|---|---|
| `firmware/` | PlatformIO project (Arduino-Pico / RP2040-Zero) |
| `hardware/pcb/` | Routed PCB: EasyEDA Pro original (no schematic), KiCad conversion, Gerber/drill, STEP – see the [PCB notes](hardware/pcb/README.md) |
| `hardware/` | [Bill of materials](hardware/BOM.md), [wiring & pin tables](hardware/wiring.md), [netlist](hardware/netlist.md) (the circuit reference, as there is no schematic) |
| `tools/pcb-convert/` | Scripts that regenerate the KiCad, Gerber and other open files from the EasyEDA project |
| `cad/` | `FanController.3mf`, one STL per part, knob and PETG hinge parts (STEP + STL) |
| `docs/` | [Assembly guide](docs/assembly.md) and photos |

## Quick start

1. Order the PCB (see [ordering the board](hardware/pcb/README.md#ordering-the-board)) and the parts in the [BOM](hardware/BOM.md).
2. Print the parts from `cad/` (see [print notes](cad/README.md)).
3. Solder and test the PCB, flash the firmware, assemble the housing – follow the [assembly guide](docs/assembly.md).

## Firmware

```
cd firmware
pio run -t upload
pio device monitor      # 115200 baud
```

All tunables (LED limits, fan kick-start, button timing, …) are constants at the top of `firmware/src/main.cpp`.

## Safety

Low-voltage (12 V) design, but it uses lithium cells: use a UPS module with protection, never short the cells, and check polarity before connecting. This is a hobby project provided as-is, without warranty. A fan-based extractor with no filter only moves fumes away; fit the carbon filter sheet (see the BOM) or vent outdoors if you solder lead-free for long periods.

## License

MIT – see [LICENSE](LICENSE). Copyright (c) 2026 Szabolcs Hornyák.
