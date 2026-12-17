# Bill of materials

## PCB (42.5 × 88.5 mm, 2-layer, 1.5 mm, hand-soldered)

| Ref | Value | Package | Notes |
|---|---|---|---|
| U1 | RP2040-Zero | pin headers | Waveshare RP2040-Zero (not soldered directly, plugged into headers) |
| U2 | 12 V → 5 V mini buck module | 4 pads | Powers the LED strip |
| Q1 | AO3401A | SOT-23 | P-MOSFET, high-side fan switch |
| Q2 | 2N7002 | SOT-23 | N-MOSFET, drives Q1 gate from GP11 |
| D1, D2, D3 | SK34SMA (3 A Schottky; labelled SS14 in the EasyEDA design) | SMA | D1 isolates the RP2040 5 V pad; D2+D3 drop the LED supply to ≈4.2 V so 3.3 V data is read reliably |
| R1 | 10 kΩ | 0805 | Q1 gate pull-up to +12 V (fan off by default) |
| R2 | 10 kΩ | 0805 | Q2 drain → Q1 gate (with R1 sets the gate to ≈ 6 V below +12 V) |
| R3 | 10 kΩ | 0805 | GP11 / Q2 gate pull-down (fan stays off while the RP2040 boots) |
| R4 | 330 Ω | 0805 | LED data series resistor |
| R5 | 1 kΩ | 0805 | Series resistor in the fan PWM line (GP9 → J2 pin 4) |
| R6 | 1 kΩ | 0805 | Series resistor in the fan tach line (J2 pin 3 → GP12) |
| C1, C2, C3 | 22 µF / 25 V X5R | 0805 | e.g. Murata GRM21BR61E226ME44L |
| SW1, SW2 | EC11 rotary encoder with switch, 20 mm shaft | THT | |
| J1 | 2-pin 2.54 mm header | | 12 V in (1 = +12 V, 2 = GND) |
| J2 | 4-pin 2.54 mm header | | Fan (see [wiring](wiring.md)) |
| J3 | 3-pin 2.54 mm header | | LED strip |

If a Schottky pair does not give a clean 3.3 V data level at your strip, replace D3 with an S1M silicon diode and bridge D2.

## Other parts

| Qty | Part |
|---|---|
| 1 | 140 mm 4-pin PWM fan, 12 V (be quiet! Pure Wings 3 140 mm) |
| 1 | WS2812B strip, 8 LEDs (cut from a 5 V strip) |
| 1 | 12 V 2 × 18650 UPS module (LX-2BUPS) + 2 × 18650 cells |
| 1 | Rocker switch (cut-out 20.5 mm) |
| 2 | Knobs for EC11 (6 mm shaft) |
| 4 | M3 brass heat-set inserts, Ø4.5 × 5.9 mm |
| 1 | Cuttable activated-carbon filter sheet, 3 mm thick (sits between the grille front plate and the fan guard plate) |
| n | M3 countersunk screws (DIN 7991), mixed lengths 6-12 mm |
| n | Neodymium magnets 10 x 2 mm (hold the grille front plate) |
| 1 set | PETG-printed hinge bolt, rod (46 mm) and nut, see `cad/` |
| – | Hook-up wire, heat-shrink, self-adhesive strip tape |
