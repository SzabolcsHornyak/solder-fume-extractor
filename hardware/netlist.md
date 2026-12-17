# Netlist

Generated from the routed board in `pcb/solder-fume-extractor.epro2` by
`tools/pcb-convert/make_netlist.py`. The EasyEDA project has **no schematic**,
so this list (together with [wiring.md](wiring.md)) is the circuit reference.
Pin names are the footprint pad names (RP2040-Zero pads are GPIO names, EC11 pads are A/B/C/S1/S2,
MP = mounting lug).

## Parts

| Ref | Value | Footprint |
|---|---|---|
| C1 | 22uF 25V | `Capacitor_SMD:C_0805_2012Metric` |
| C2 | 22uF 25V | `Capacitor_SMD:C_0805_2012Metric` |
| C3 | 22uF 25V | `Capacitor_SMD:C_0805_2012Metric` |
| D1 | SS14 (fitted: SK34SMA, see BOM) | `Diode_SMD:D_SMA` |
| D2 | SS14 (fitted: SK34SMA, see BOM) | `Diode_SMD:D_SMA` |
| D3 | SS14 (fitted: SK34SMA, see BOM) | `Diode_SMD:D_SMA` |
| H1 | M3 | `MountingHole:MountingHole_3.2mm_M3` |
| H2 | M3 | `MountingHole:MountingHole_3.2mm_M3` |
| H3 | M3 | `MountingHole:MountingHole_3.2mm_M3` |
| J1 | 12V IN | `Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical` |
| J2 | FAN 4pin | `Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical` |
| J3 | LED 3pad | `Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical` |
| Q1 | AO3401A | `Package_TO_SOT_SMD:SOT-23` |
| Q2 | 2N7002 | `Package_TO_SOT_SMD:SOT-23` |
| R1 | 10k | `Resistor_SMD:R_0805_2012Metric` |
| R2 | 10k | `Resistor_SMD:R_0805_2012Metric` |
| R3 | 10k | `Resistor_SMD:R_0805_2012Metric` |
| R4 | 330 | `Resistor_SMD:R_0805_2012Metric` |
| R5 | 1k | `Resistor_SMD:R_0805_2012Metric` |
| R6 | 1k | `Resistor_SMD:R_0805_2012Metric` |
| SW1 | EC11 fan | `szivo:EC11_Vertical_H20mm` |
| SW2 | EC11 LED | `szivo:EC11_Vertical_H20mm` |
| U1 | RP2040-Zero | `szivo:RP2040_Zero_TH` |
| U2 | Buck 12V-5V | `szivo:Buck_Mini_4pad` |

## Nets

| Net | Connections | Notes |
|---|---|---|
| `GND` | C1.2, C2.2, C3.2, J1.2, J2.1, J3.3, Q2.2, R3.2, SW1.C, SW1.MP, SW1.S2, SW2.C, SW2.MP, SW2.S2, U1.GND, U2.IN-, U2.OUT- |  |
| `+12V` | C1.1, C2.1, J1.1, Q1.2, R1.1, U2.IN+ | Switched battery voltage from J1 (rocker switch is off-board). |
| `+5V` | D1.2, D2.2, U2.OUT+ | Buck output; feeds D1 (to the RP2040-Zero) and D2 (to the LEDs). |
| `+5V_RP` | D1.1, U1.5V | RP2040-Zero 5V pin, behind D1 so USB and the buck do not back-feed each other. |
| `EC1_A` | SW1.A, U1.GP2 |  |
| `EC1_B` | SW1.B, U1.GP3 |  |
| `EC1_SW` | SW1.S1, U1.GP4 |  |
| `EC2_A` | SW2.A, U1.GP5 |  |
| `EC2_B` | SW2.B, U1.GP6 |  |
| `EC2_SW` | SW2.S1, U1.GP7 |  |
| `FAN_12V` | J2.2, Q1.3 | High-side switched fan supply (Q1 drain). |
| `FAN_EN` | Q2.1, R3.1, U1.GP11 | GP11 drives the Q2 gate; R3 pulls it low so the fan is off while the MCU boots. |
| `FAN_PWM` | J2.4, R5.2 | Fan PWM input (J2 pin 4), after R5. |
| `FAN_PWM_MCU` | R5.1, U1.GP9 | GP9, 25 kHz PWM, before the 1 kΩ series resistor R5. |
| `FAN_TACH` | J2.3, R6.1 | Fan tach output (J2 pin 3), open collector. |
| `FAN_TACH_MCU` | R6.2, U1.GP12 | GP12 after the 1 kΩ series resistor R6; the firmware enables the internal pull-up. |
| `LED_5V` | C3.1, D3.1, J3.1 | LED strip supply, two Schottky drops below +5V (about 4.2 V). |
| `LED_DATA_MCU` | R4.1, U1.GP10 | GP10, before the 330 Ω series resistor R4. |
| `LED_DIN` | J3.2, R4.2 | LED strip data input, after R4. |
| `LED_V1` | D2.1, D3.2 | Between D2 and D3. |
| `Q1_DRV` | Q2.3, R2.2 | Q2 drain, connects to Q1 gate through R2. |
| `Q1_GATE` | Q1.1, R1.2, R2.1 | Q1 gate; R1 pulls it up to +12V (off), Q2 pulls it down through R2 (on). |

Unconnected RP2040-Zero pads: 3V3, GP0, GP1, GP8, GP13-GP15, GP26-GP29. H1-H3 are M3 mounting holes (not plated).
