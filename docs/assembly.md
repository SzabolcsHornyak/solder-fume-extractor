# Assembly guide

Tools: soldering iron (fine tip), flux, tweezers, multimeter, 3D printer, soldering iron for heat-set inserts, small screwdriver.

## 1. Order and print

1. Order the bare PCB: export Gerbers from `hardware/pcb/solder-fume-extractor.epro2` (EasyEDA Pro → Fabrication), or use `hardware/pcb/gerber.zip` (see the [PCB notes](../hardware/pcb/README.md#ordering-the-board)). Parts: see the [BOM](../hardware/BOM.md).
2. Print the parts in [`cad/`](../cad/README.md).

## 2. Solder the PCB

Order: smallest to largest.

1. SMD parts: Q1 (AO3401A) and Q2 (2N7002) – SOT-23, pin 1 = gate, 2 = source, 3 = drain; resistors R1–R6; capacitors C1–C3; Schottky diodes D1–D3 (**cathode stripe toward the load / J3**).
2. Pin headers for the RP2040-Zero, the buck module (U2) and J1–J3.
3. The two EC11 encoders last.

Reflow every SOT-23 and resistor joint – cold joints on Q1's source and R4 caused a dead fan and a dead LED strip during the prototype.

## 3. Bench test (before connecting anything)

With the UPS module connected but no fan/LEDs:

1. 12 V at J1, ≈5 V on the buck output, 4.6–4.8 V at the RP2040's 5 V pad (after D1).
2. Flash the firmware and open the serial monitor (115200 baud). You should see one status line per second.
3. Turn encoder 1: PWM on GP9, Q1 gate ≈ 6 V when the fan is on, +12 V on J2 pin 2.
4. Then plug in the fan (check the orientation of J2!) and the LED strip.

## 4. Firmware

```
cd firmware
pio run -t upload
```

Hold BOOT while plugging in USB if the board is not detected.

## 5. Assemble the housing

![Internals](images/85-internals-top.jpg)

1. Melt the M3 heat-set inserts (4 pcs.) into the base box and base lid. Glue the 10 x 2 mm magnets into the fan housing and the grille front plate (mind the polarity).
2. Mount the UPS module and the two 18650 cells, the PCB and the buck module.
3. Fit the rocker switch in the +12 V line only.
4. Route the fan and LED cables through the hinge.
5. Stick the LED strip on top of the fan housing and fit the cover bar (it stays in place; glue it if you like). Cut the 3 mm activated-carbon filter sheet to size and lay it between the fan guard plate and the grille front plate. Snap the fan guard plate in (it clicks into place, see the photo below), then attach the grille front plate with its magnets.
6. Join the hinge with the PETG bolt, rod and nut, close the lid with the M3 screws (6-12 mm, DIN 7991) and fit the knobs.

![Fan guard plate snapped into place, LED strip below the cover bar](images/87-fan-interior.jpg)
![Finished](images/79-overview-side.jpg)

## Using it

| Control | Action |
|---|---|
| Encoder 1 turn | Fan speed (5 % steps; LEDs show a bar for ≈0.5 s) |
| Encoder 1 push | Fan on/off |
| Encoder 2 turn | LED brightness (minimum 5 %) |
| Encoder 2 short push | Next colour |
| Encoder 2 hold 2 s | LED strip on/off |
