"""Convert the EasyEDA Pro board (.epro2) into a KiCad project.

Usage (needs KiCad 7 or newer and its Python module `pcbnew`):
    python3 epro2_to_kicad.py ../../hardware/pcb/solder-fume-extractor.epro2 \
        ../../hardware/pcb/kicad/solder-fume-extractor.kicad_pcb

Writes the .kicad_pcb (zones filled), the .kicad_pro (design rules),
fp-lib-table and a solder-fume-extractor.pretty footprint library.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
import epro2_model as model

SRC, OUT = sys.argv[1], sys.argv[2]
m = model.load(SRC)
mm = pcbnew.FromMM
V = lambda p: pcbnew.VECTOR2I(mm(p[0]), mm(p[1]))
VALUE_FIX = {'SS14': 'SK34SMA'}   # design label vs. part actually used (see BOM)

b = pcbnew.BOARD()
b.SetCopperLayerCount(2)
ds = b.GetDesignSettings()
ds.SetBoardThickness(mm(1.5))
ds.m_TrackMinWidth = mm(0.127); ds.m_ViasMinSize = mm(0.45); ds.m_MinThroughDrill = mm(0.3)
ds.m_MinClearance = mm(0.127)
try:
    nc = ds.m_NetSettings.m_DefaultNetClass; nc.SetClearance(mm(0.127)); nc.SetTrackWidth(mm(0.254)); nc.SetViaDiameter(mm(0.6)); nc.SetViaDrill(mm(0.3))
except Exception as e: print("netclass:", e)
nets = {}
for n in m['nets']:
    if not n: continue
    ni = pcbnew.NETINFO_ITEM(b, n); b.Add(ni); nets[n] = ni
L = {'F.Cu': pcbnew.F_Cu, 'B.Cu': pcbnew.B_Cu, 'F.SilkS': pcbnew.F_SilkS, 'B.SilkS': pcbnew.B_SilkS,
     'F.CrtYd': pcbnew.F_CrtYd, 'F.Fab': pcbnew.F_Fab, 'Edge.Cuts': pcbnew.Edge_Cuts}

# outline
pts = m['outline']
for a, c in zip(pts, pts[1:]):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(a)); s.SetEnd(V(c))
    s.SetLayer(L['Edge.Cuts']); s.SetWidth(mm(0.15)); b.Add(s)

for c in m['components']:
    fp = pcbnew.FOOTPRINT(b)
    raw = c['footprint'].split(':')[-1]
    fp.SetFPID(pcbnew.LIB_ID('solder-fume-extractor', raw))
    fp.SetReference(c['ref']); fp.SetValue(VALUE_FIX.get(c['value'], c['value']))
    b.Add(fp)
    minx = miny = 1e9; maxx = maxy = -1e9
    for p in c['pads']:
        pad = pcbnew.PAD(fp)
        pad.SetNumber(p['num'])
        pad.SetSize(V(p['size']))
        shape = {'circle': pcbnew.PAD_SHAPE_CIRCLE, 'oval': pcbnew.PAD_SHAPE_OVAL, 'roundrect': pcbnew.PAD_SHAPE_ROUNDRECT}[p['shape']]
        pad.SetShape(shape)
        if p['shape'] == 'roundrect': pad.SetRoundRectRadiusRatio(0.25)
        if p['smd']:
            pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
            pad.SetLayerSet(pad.SMDMask())
        else:
            pad.SetAttribute(pcbnew.PAD_ATTRIB_PTH if p['plated'] else pcbnew.PAD_ATTRIB_NPTH)
            pad.SetLayerSet(pad.PTHMask() if p['plated'] else pad.UnplatedHoleMask())
            if p['slot']:
                pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_OBLONG); pad.SetDrillSize(V(p['drill']))
            else:
                pad.SetDrillShape(pcbnew.PAD_DRILL_SHAPE_CIRCLE); pad.SetDrillSize(V((p['drill'][0], p['drill'][0])))
        pad.SetPosition(V(p['pos'])); pad.SetPos0(V(p['pos']))
        if p['net']: pad.SetNet(nets[p['net']])
        fp.Add(pad)
        minx = min(minx, p['pos'][0] - p['size'][0] / 2); maxx = max(maxx, p['pos'][0] + p['size'][0] / 2)
        miny = min(miny, p['pos'][1] - p['size'][1] / 2); maxy = max(maxy, p['pos'][1] + p['size'][1] / 2)
    has_crt = False
    for g in c['graphics']:
        kind = g['shape'][0]
        if kind == 'circle':
            s = pcbnew.FP_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_CIRCLE)
            s.SetCenter(V(g['shape'][1:3])); s.SetEnd(V((g['shape'][1] + g['shape'][3], g['shape'][2])))
            s.SetLayer(L[g['layer']]); s.SetWidth(mm(max(g['width'], 0.05))); fp.Add(s)
        else:
            pl = g['shape'][1]
            for a, d in zip(pl, pl[1:]):
                s = pcbnew.FP_SHAPE(fp); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(a)); s.SetEnd(V(d))
                s.SetLayer(L[g['layer']]); s.SetWidth(mm(max(g['width'], 0.05))); fp.Add(s)
        has_crt |= g['layer'] == 'F.CrtYd'
    if not has_crt and c['pads']:   # library footprints: courtyard = pad bbox + 0.25 mm
        e = 0.25
        r = pcbnew.FP_SHAPE(fp); r.SetShape(pcbnew.SHAPE_T_RECT)
        r.SetStart(V((minx - e, miny - e))); r.SetEnd(V((maxx + e, maxy + e)))
        r.SetLayer(L['F.CrtYd']); r.SetWidth(mm(0.05)); fp.Add(r)
    for s in fp.GraphicalItems():
        if hasattr(s, 'SetLocalCoord'): s.SetLocalCoord()
    # references sit above the part; values go on the fab layer
    fp.Reference().SetLayer(L['F.SilkS']); fp.Reference().SetTextSize(V((0.8, 0.8))); fp.Reference().SetTextThickness(mm(0.12))
    fp.Value().SetLayer(L['F.Fab']); fp.Value().SetTextSize(V((0.8, 0.8))); fp.Value().SetTextThickness(mm(0.12))
    big = c['ref'][0] in 'USH'
    fp.Reference().SetPosition(V((0, 0) if big and c['ref'][0] != 'H' else (0, -(maxy - miny) / 2 - 0.9 if c['pads'] else -2.5)))
    fp.Value().SetPosition(V((0, 0)))
    fp.SetPosition(V(c['pos']))
    fp.SetOrientationDegrees(c['angle'])
    fp.Reference().SetTextAngleDegrees(0); fp.Value().SetTextAngleDegrees(0)

for t in m['tracks']:
    tr = pcbnew.PCB_TRACK(b); tr.SetStart(V(t['start'])); tr.SetEnd(V(t['end'])); tr.SetWidth(mm(t['width']))
    tr.SetLayer(L[t['layer']]); tr.SetNet(nets[t['net']]); b.Add(tr)
for v in m['vias']:
    vi = pcbnew.PCB_VIA(b); vi.SetPosition(V(v['pos'])); vi.SetWidth(mm(v['size'])); vi.SetDrill(mm(v['drill']))
    vi.SetViaType(pcbnew.VIATYPE_THROUGH); vi.SetLayerPair(L['F.Cu'], L['B.Cu']); vi.SetNet(nets[v['net']]); b.Add(vi)
for t in m['texts']:
    tx = pcbnew.PCB_TEXT(b); tx.SetText(t['text']); tx.SetLayer(L[t['layer']])
    tx.SetTextSize(V((t['size'] * 0.8, t['size'] * 0.8))); tx.SetTextThickness(mm(t['thickness']))
    tx.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); tx.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_BOTTOM)
    tx.SetPosition(V(t['pos'])); tx.SetTextAngleDegrees(t['angle']); b.Add(tx)
for z in m['zones']:
    zn = pcbnew.ZONE(b); zn.SetLayer(L[z['layer']]); zn.SetNet(nets[z['net']])
    ol = zn.Outline(); ol.NewOutline()
    for p in z['pts']: ol.Append(mm(p[0]), mm(p[1]))
    zn.SetLocalClearance(mm(0.3)); zn.SetMinThickness(mm(0.254))
    zn.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    zn.SetThermalReliefGap(mm(0.254)); zn.SetThermalReliefSpokeWidth(mm(0.254))
    zn.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    b.Add(zn)

title = b.GetTitleBlock()
title.SetTitle('Solder fume extractor controller'); title.SetRevision('v3')
title.SetComment(0, 'Converted from hardware/pcb/solder-fume-extractor.epro2 (EasyEDA Pro)')
title.SetComment(1, 'MIT License, (c) 2026 Szabolcs Hornyak')
b.Save(OUT)
b = pcbnew.LoadBoard(OUT)
b.BuildConnectivity()
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
pcbnew.SaveBoard(OUT, b)

# footprint library next to the board
import shutil
lib = os.path.join(os.path.dirname(OUT), 'solder-fume-extractor.pretty')
shutil.rmtree(lib, ignore_errors=True)
pcbnew.FootprintLibCreate(lib)
done = set()
for fp in b.GetFootprints():
    name = fp.GetFPID().GetLibItemName().wx_str()
    if name in done: continue
    done.add(name)
    f2 = pcbnew.FOOTPRINT(fp)
    f2.SetOrientationDegrees(0); f2.SetPosition(pcbnew.VECTOR2I(0, 0))
    for p in f2.Pads(): p.SetNetCode(0)
    f2.SetReference('REF**')
    pcbnew.FootprintSave(lib, f2)
with open(os.path.join(os.path.dirname(OUT), 'fp-lib-table'), 'w') as f:
    f.write('(fp_lib_table\n  (version 7)\n  (lib (name "solder-fume-extractor")(type "KiCad")'
            '(uri "${KIPRJMOD}/solder-fume-extractor.pretty")(options "")'
            '(descr "Footprints converted from the EasyEDA Pro project"))\n)\n')
prl = os.path.splitext(OUT)[0] + '.kicad_prl'
if os.path.exists(prl): os.remove(prl)   # per-user view state, not needed in git
print('saved', OUT, 'footprints', len(b.GetFootprints()), 'tracks', len(b.GetTracks()))
