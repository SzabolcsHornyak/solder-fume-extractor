# 3D-printed parts

`FanController.3mf` contains the six main bodies (named Body5, 9, 10, 11, 12, 14 in the file). `stl/` has one STL per part (Z-up, resting on the bed; the 3MF itself is Y-up). Orientation on the bed is up to you.

## Main parts

| STL | 3MF body | Size (mm) | Material | What it is |
|---|---|---|---|---|
| `base-box.stl` | Body12 | 150 x 184 x 38.5 | any | Base box (lower housing): UPS module + cells, switch cut-out, lid screw holes, and a tool holder on both the left and right side for soldering consumables |
| `base-lid.stl` | Body14 | 150 x 184 x 35 | any | Base lid / top plate with the two encoder holes and hinge bracket |
| `fan-housing.stl` | Body5 | 150 x 189.5 x 35 | any | Fan housing with hinge ears (cable passes through the hinge) |
| `grille-front-plate.stl` | Body9 | 158 x 145 x 20 | any | Hex-grille front cover plate |
| `fan-guard-plate.stl` | Body10 | 139.7 x 139.7 x 2 | any | Concentric fan guard plate |
| `led-cover-bar.stl` | Body11 | 150 x 10 x 5 | **clear PLA or PETG, print slowly** | LED strip cover / diffuser bar |
| `ec11-knob.stl` | - | 18 x 18 x 13.9 | any | Knob for the EC11 encoders (print 2) |

## Fasteners (print in PETG)

The hinge/fastening parts are recommended in **PETG**. STEP sources are in `step/`, ready-made STLs in `stl/`.

| STL / STEP | Size (mm) | Part |
|---|---|---|
| `hinge-bolt-head` | 27 x 27 x 10 | Bolt head |
| `hinge-bolt-rod-46mm` | approx. 9 x 46 | Threaded bolt rod, 46 mm |
| `hinge-nut` | 35 x 35 x 10 | Nut (knob style) |

## Assembly notes for the parts

- **Grille front plate (Body9)** is held on the fan housing (Body5) by **magnets (10 mm diameter x 2 mm)**. Gluing the magnets in is recommended.
- **Fan guard plate (Body10)** snaps into place, no glue needed. Put a **3 mm cuttable activated-carbon filter sheet** between the grille front plate (Body9) and the guard plate (Body10).
- **LED cover bar (Body11)** stays in place by itself; glue it if you want it permanent.
- 4 x M3 brass heat-set inserts (4.5 mm dia x 5.9 mm long) are needed. Screws: M3, **6-12 mm in several lengths**, countersunk (DIN 7991).
