# Wiring and pin assignment

## RP2040-Zero pins

| Function | GPIO | Notes |
|---|---|---|
| Encoder 1 A / B / SW | GP2 / GP3 / GP4 | Fan speed, fan on/off |
| Encoder 2 A / B / SW | GP5 / GP6 / GP7 | LED brightness, colour, LED on/off |
| Fan PWM | GP9 | 25 kHz, range 0…1000 |
| LED data | GP10 | via R4 (330 Ω) |
| Fan enable | GP11 | Q2 gate (switches fan +12 V) |
| Fan tach | GP12 | 2 pulses per revolution |

## Power

- UPS module 12 V → rocker switch (**+12 V line only; GND is never switched**) → J1.
- Buck 12 V → 5 V → D2 → D3 → J3 (+5 V).
- D1 isolates the RP2040 5 V pad, so USB and the buck never back-feed each other.
- Fan +12 V is switched high-side: Q1 (AO3401A) source = +12 V, drain = J2 pin 2; Q2 (2N7002) pulls Q1's gate low (gate ≈ 6 V when on).

## Connectors

| Connector | Pin 1 | Pin 2 | Pin 3 | Pin 4 |
|---|---|---|---|---|
| J1 (power) | +12 V | GND | | |
| J2 (fan, top → bottom) | GND | +12 V | TACH | PWM |
| J3 (LEDs) | +5 V | DATA | GND | |

**J2 has no shroud.** A fan plug inserted the wrong way round can put 12 V on the tach/PWM pins – check the orientation before powering up.
