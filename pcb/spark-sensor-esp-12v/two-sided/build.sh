#!/bin/sh
# Placement study: board without tracks, its rule check, and the files for a price. Needs KiCad 10 and one run of
# ../build.sh before, for the netlist and the parts list.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3
rm -rf gerbers jlcpcb two-sided-gerbers-NOT-FOR-ORDER.zip
mkdir -p gerbers jlcpcb
"$KPY" gen_place.py
# courtyards, clearances, 1 mm around SPARK, board edge: all must pass. Only the missing tracks may be reported.
kicad-cli pcb drc --refill-zones --save-board --severity-all -o drc.rpt two-sided.kicad_pcb | tee /dev/stderr \
  | grep -q "Found 0 violations"
kicad-cli pcb export gerbers --check-zones -o gerbers/ \
  -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts two-sided.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th -o gerbers/ two-sided.kicad_pcb
(cd gerbers && zip -q -X ../two-sided-gerbers-NOT-FOR-ORDER.zip ./*)
rm -r gerbers
cp ../production/jlcpcb/bom.csv jlcpcb/bom.csv
for side in top bottom; do
  kicad-cli pcb render --side $side --background transparent --quality high -w 900 -h 1700 --zoom 0.95 \
    -o render-$side.png two-sided.kicad_pcb
done
echo "BUILD OK"
