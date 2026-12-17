#!/bin/sh
# Regenerate every derived PCB file from hardware/pcb/solder-fume-extractor.epro2.
# Needs: KiCad 7+ (kicad-cli and the pcbnew Python module), gerbv, python3 with Pillow, zip.
# Run from anywhere: sh tools/pcb-convert/build_all.sh
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ROOT=$(cd "$HERE/../.." && pwd)
PCB="$ROOT/hardware/pcb"
SRC="$PCB/solder-fume-extractor.epro2"
KDIR="$PCB/kicad"
BOARD="$KDIR/solder-fume-extractor.kicad_pcb"
PY=${KICAD_PYTHON:-python3}

rm -rf "$KDIR" "$PCB/gerber" "$PCB/exports"
mkdir -p "$KDIR" "$PCB/gerber" "$PCB/exports"

"$PY" "$HERE/epro2_to_kicad.py" "$SRC" "$BOARD"
python3 "$HERE/make_netlist.py" "$SRC" > "$ROOT/hardware/netlist.md"

# Gerber X2 + Excellon (what PCB fabs want)
kicad-cli pcb export gerbers -o "$PCB/gerber/" --ev --subtract-soldermask \
  -l F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts "$BOARD"
kicad-cli pcb export drill -o "$PCB/gerber/" --format excellon --excellon-separate-th "$BOARD"
(cd "$PCB/gerber" && rm -f ../gerber.zip && zip -q -X ../gerber.zip *)

# 3D model, vector drawings, outline for enclosure CAD
kicad-cli pcb export step --subst-models -f -o "$PCB/exports/solder-fume-extractor.step" "$BOARD"
kicad-cli pcb export svg -l F.Cu,F.SilkS,Edge.Cuts --page-size-mode 2 --exclude-drawing-sheet \
  -o "$PCB/exports/layout-top.svg" "$BOARD"
kicad-cli pcb export svg -l B.Cu,B.SilkS,Edge.Cuts --mirror --page-size-mode 2 --exclude-drawing-sheet \
  -o "$PCB/exports/layout-bottom.svg" "$BOARD"
kicad-cli pcb export dxf -l Edge.Cuts,F.CrtYd --ou mm -o "$PCB/exports/outline-and-courtyards.dxf" "$BOARD"

# Layout pictures, rendered from the Gerbers (so they show exactly what gets made)
G="$PCB/gerber/solder-fume-extractor"
gerbv -x png -D 400 -B 0 -b '#0b3d1f' -o "$PCB/layout-top.png" \
  -f '#000000' "$G-PTH.drl" -f '#000000' "$G-NPTH.drl" -f '#ffffff' "$G-F_Silkscreen.gto" \
  -f '#d4a13a' "$G-F_Cu.gtl" -f '#ffff00' "$G-Edge_Cuts.gm1" 2>/dev/null
gerbv -x png -D 400 -B 0 -b '#0b3d1f' -o "$PCB/layout-bottom.png" \
  -f '#000000' "$G-PTH.drl" -f '#000000' "$G-NPTH.drl" -f '#ffffff' "$G-B_Silkscreen.gbo" \
  -f '#d4a13a' "$G-B_Cu.gbl" -f '#ffff00' "$G-Edge_Cuts.gm1" 2>/dev/null
python3 -c "import sys; from PIL import Image; p=sys.argv[1]; Image.open(p).transpose(Image.FLIP_LEFT_RIGHT).save(p)" \
  "$PCB/layout-bottom.png"   # seen from below
echo "done"
