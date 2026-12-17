# EasyEDA Pro → KiCad / Gerber converter

Small scripts that turn `hardware/pcb/solder-fume-extractor.epro2` into open formats. They are written for this board, not as a general converter: only the object types this design uses (straight tracks, round vias, round/oval/rounded-rect pads, rectangular pours, polyline/circle silkscreen) are handled, and unknown pad, path or pour types raise an error instead of being skipped silently.

| Script | Does |
|---|---|
| `epro2_model.py` | Reads the `.epro2` (a zip holding a JSON-lines `.epru`) and returns the board as a plain dict in mm. No dependencies. |
| `make_netlist.py` | Writes `hardware/netlist.md`. No dependencies. |
| `epro2_to_kicad.py` | Builds `hardware/pcb/kicad/` with KiCad's `pcbnew` Python module: board, filled GND zone, design rules, footprint library. |
| `build_all.sh` | Runs all of the above, then exports Gerber/drill, `gerber.zip`, STEP, SVG, DXF and the layout PNGs. |

## Run

Tested on Ubuntu 24.04 with KiCad 7.0.11 (`apt install kicad gerbv zip python3-pil`):

```sh
sh tools/pcb-convert/build_all.sh
```

If `python3` on your PATH cannot `import pcbnew` (for example a venv or a separate Python install), point it at KiCad's interpreter:

```sh
KICAD_PYTHON=/usr/bin/python3 sh tools/pcb-convert/build_all.sh
```

On Windows, use the Python that ships with KiCad (`KiCad\bin\python.exe`) for `epro2_to_kicad.py` and run the `kicad-cli` lines of `build_all.sh` by hand.

## Checks done

- KiCad DRC on the result: 0 unconnected pads, no copper errors, only silkscreen warnings.
- The rendered Gerbers were compared by eye against EasyEDA's own preview image stored inside the `.epro2`.
