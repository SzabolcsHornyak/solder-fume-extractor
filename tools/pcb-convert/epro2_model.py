"""Read the routed board out of an EasyEDA Pro .epro2 project.

The .epro2 is a zip; inside, *.epru holds one JSON record per line in the form
`{"type": ...}||{data}|`, grouped into documents (FOOTPRINT, DEVICE, PCB, ...)
that start with a DOCHEAD line. PCB coordinates are in mil with y pointing up.
load() returns a plain dict in millimetres with y pointing down (KiCad style);
the board's top-left corner lands at (100, 50) mm.
"""
import json, zipfile, collections, io

MIL = 0.0254
OX, OY = 3937.00787, -3937.00787   # board top-left corner in EasyEDA mil
DX, DY = 100.0, 50.0               # where that corner lands in KiCad (mm)

# Some footprints in the EasyEDA project carry short names; use the KiCad library names.
FP_RENAME = {'HOLE': 'MountingHole:MountingHole_3.2mm_M3',
             'HDR2': 'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
             'HDR3': 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
             'HDR4': 'Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical'}

def bx(x): return round((x - OX) * MIL + DX, 5)
def by(y): return round((OY - y) * MIL + DY, 5)
def lx(x): return round(x * MIL, 5)
def ly(y): return round(-y * MIL, 5)

def _docs(text):
    out, cur = [], None
    for l in text.splitlines():
        if not l.strip(): continue
        p = l.split('||', 1)
        h = json.loads(p[0]); body = p[1].rstrip('|') if len(p) > 1 else ''
        d = json.loads(body) if body else None
        if h.get('type') == 'DOCHEAD':
            cur = {'head': d, 'items': []}; out.append(cur)
        else:
            cur['items'].append((h, d))
    return out

def _path_pts(path, conv_x, conv_y):
    """Polyline path [x,y,'L',x,y,...] -> list of points; CIRCLE -> ('circle', cx, cy, r)."""
    if path and path[0] == 'CIRCLE':
        return ('circle', conv_x(path[1]), conv_y(path[2]), lx(path[3]))
    nums = [v for v in path if not isinstance(v, str)]
    if any(isinstance(v, str) and v != 'L' for v in path):
        raise ValueError('unsupported path ' + str(path)[:80])
    return ('poly', [(conv_x(nums[i]), conv_y(nums[i + 1])) for i in range(0, len(nums), 2)])

def load(epro2):
    z = zipfile.ZipFile(epro2)
    name = [n for n in z.namelist() if n.endswith('.epru')][0]
    D = _docs(z.read(name).decode('utf-8'))
    byid = {d['head'].get('uuid'): d for d in D}
    pcbs = [d for d in D if d['head'].get('docType') == 'PCB' and len(d['items']) > 5]
    assert len(pcbs) == 1
    items = pcbs[0]['items']

    comps, attrs, padnets = {}, collections.defaultdict(dict), collections.defaultdict(dict)
    attr_obj = collections.defaultdict(dict)
    m = {'tracks': [], 'vias': [], 'outline': None, 'zones': [], 'texts': [], 'nets': set(), 'components': []}
    for h, d in items:
        t = h['type']
        if t == 'COMPONENT': comps[h['id']] = d
        elif t == 'ATTR' and d.get('parentId'):
            attrs[d['parentId']][d['key']] = d['value']; attr_obj[d['parentId']][d['key']] = d
        elif t == 'PAD_NET':
            i = json.loads(h['id']); padnets[i[1]][i[3]] = d['padNet']
        elif t == 'NET':
            m['nets'].add(json.loads(h['id'])[1])
        elif t == 'LINE':
            m['tracks'].append({'net': d['netName'], 'layer': {1: 'F.Cu', 2: 'B.Cu'}[d['layerId']],
                                'start': (bx(d['startX']), by(d['startY'])), 'end': (bx(d['endX']), by(d['endY'])),
                                'width': lx(d['width'])})
        elif t == 'VIA':
            m['vias'].append({'net': d['netName'], 'pos': (bx(d['centerX']), by(d['centerY'])),
                              'size': lx(d['viaDiameter']), 'drill': lx(d['holeDiameter'])})
        elif t == 'POLY' and d.get('polyType') == 'BOARD_OUTLINE':
            m['outline'] = _path_pts(d['path'], bx, by)[1]
        elif t == 'POUR':
            r = d['path'][0]; assert r[0] == 'R'
            x, y, w, hh = r[1:5]
            m['zones'].append({'net': d['netName'], 'layer': {1: 'F.Cu', 2: 'B.Cu'}[d['layerId']],
                               'pts': [(bx(x), by(y)), (bx(x + w), by(y)), (bx(x + w), by(y - hh)), (bx(x), by(y - hh))]})
        elif t == 'STRING':
            m['texts'].append({'layer': {3: 'F.SilkS', 4: 'B.SilkS'}[d['layerId']], 'text': d['text'],
                               'pos': (bx(d['x']), by(d['y'])), 'size': lx(d['fontSize']),
                               'thickness': lx(d['strokeWidth']), 'angle': d['angle'], 'origin': d['origin']})

    for cid, c in comps.items():
        a = attrs[cid]
        dev = byid[a['Device']]
        dmeta = [d for h, d in dev['items'] if h['type'] == 'META'][0]
        fp = byid[dmeta['attributes']['Footprint']]
        fname = [d['title'] for h, d in fp['items'] if h['type'] == 'META'][0]
        fname = FP_RENAME.get(fname, fname)
        pads, graphics = [], []
        for h, d in fp['items']:
            if h['type'] == 'PAD':
                dp, hole = d['defaultPad'], d['hole']
                drill = hole and hole['width'] > 0
                pads.append({'num': d['num'], 'net': padnets[cid].get(h['id'], ''),
                             'pos': (lx(d['centerX']), ly(d['centerY'])), 'angle': d['padAngle'],
                             'shape': {'ELLIPSE': 'circle', 'OVAL': 'oval', 'RECT': 'roundrect'}[dp['padType']],
                             'size': (lx(dp['width']), lx(dp['height'])),
                             'drill': (lx(hole['width']), lx(hole['height'])) if drill else None,
                             'slot': drill and hole['holeType'] == 'SLOT',
                             'plated': d['plated'], 'smd': d['layerId'] == 1})
            elif h['type'] == 'POLY':
                layer = {3: 'F.SilkS', 76: 'F.CrtYd'}.get(d['layerId'])
                if layer:
                    graphics.append({'layer': layer, 'width': lx(d['width']), 'shape': _path_pts(d['path'], lx, ly)})
        ref = attr_obj[cid].get('Designator')  # EasyEDA keeps label positions here
        m['components'].append({
            'ref': a.get('Designator'), 'value': a.get('Name'), 'footprint': fname,
            'pos': (bx(c['x']), by(c['y'])), 'angle': c['angle'], 'side': 'top' if c['layerId'] == 1 else 'bottom',
            'ref_pos': (bx(ref['x']), by(ref['y'])) if ref and ref.get('x') is not None else None,
            'pads': pads, 'graphics': graphics})
    m['components'].sort(key=lambda c: (c['ref'].rstrip('0123456789'), int(c['ref'].lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ') or 0)))
    m['nets'] = sorted(m['nets'])
    return m

if __name__ == '__main__':
    import sys
    print(json.dumps(load(sys.argv[1]), indent=1)[:3000])
