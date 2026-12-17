"""Print hardware/netlist.md (Markdown) from the EasyEDA Pro board.

Usage: python3 make_netlist.py ../../hardware/pcb/solder-fume-extractor.epro2 > ../../hardware/netlist.md
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import epro2_model

NOTES = {
    '+12V': 'Switched battery voltage from J1 (rocker switch is off-board).',
    '+5V': 'Buck output; feeds D1 (to the RP2040-Zero) and D2 (to the LEDs).',
    '+5V_RP': 'RP2040-Zero 5V pin, behind D1 so USB and the buck do not back-feed each other.',
    'LED_V1': 'Between D2 and D3.',
    'LED_5V': 'LED strip supply, two Schottky drops below +5V (about 4.2 V).',
    'LED_DATA_MCU': 'GP10, before the 330 Ω series resistor R4.',
    'LED_DIN': 'LED strip data input, after R4.',
    'FAN_12V': 'High-side switched fan supply (Q1 drain).',
    'FAN_EN': 'GP11 drives the Q2 gate; R3 pulls it low so the fan is off while the MCU boots.',
    'Q1_GATE': 'Q1 gate; R1 pulls it up to +12V (off), Q2 pulls it down through R2 (on).',
    'Q1_DRV': 'Q2 drain, connects to Q1 gate through R2.',
    'FAN_PWM_MCU': 'GP9, 25 kHz PWM, before the 1 kΩ series resistor R5.',
    'FAN_PWM': 'Fan PWM input (J2 pin 4), after R5.',
    'FAN_TACH': 'Fan tach output (J2 pin 3), open collector.',
    'FAN_TACH_MCU': 'GP12 after the 1 kΩ series resistor R6; the firmware enables the internal pull-up.',
}

def main(path):
    m = epro2_model.load(path)
    nets = {}
    for c in m['components']:
        for p in c['pads']:
            if p['net']:
                nets.setdefault(p['net'], []).append('%s.%s' % (c['ref'], p['num']))
    def key(n): return (n != 'GND', not n.startswith('+'), n)
    out = ['# Netlist', '',
           'Generated from the routed board in `pcb/solder-fume-extractor.epro2` by',
           '`tools/pcb-convert/make_netlist.py`. The EasyEDA project has **no schematic**,',
           'so this list (together with [wiring.md](wiring.md)) is the circuit reference.',
           'Pin names are the footprint pad names (RP2040-Zero pads are GPIO names, EC11 pads are A/B/C/S1/S2,',
           'MP = mounting lug).', '',
           '## Parts', '', '| Ref | Value | Footprint |', '|---|---|---|']
    for c in m['components']:
        val = c['value'] + (' (fitted: SK34SMA, see BOM)' if c['value'] == 'SS14' else '')
        out.append('| %s | %s | `%s` |' % (c['ref'], val, c['footprint']))
    out += ['', '## Nets', '', '| Net | Connections | Notes |', '|---|---|---|']
    for n in sorted(nets, key=key):
        pins = sorted(set(nets[n]), key=lambda s: (s.split('.')[0], s))
        out.append('| `%s` | %s | %s |' % (n, ', '.join(pins), NOTES.get(n, '')))
    out += ['', 'Unconnected RP2040-Zero pads: 3V3, GP0, GP1, GP8, GP13-GP15, GP26-GP29. '
            'H1-H3 are M3 mounting holes (not plated).', '']
    sys.stdout.write('\n'.join(out))

if __name__ == '__main__':
    main(sys.argv[1])
