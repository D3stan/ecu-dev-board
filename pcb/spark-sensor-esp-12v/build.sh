#!/bin/sh
# Build everything from the scripts and check it. Stops at the first error. Needs KiCad 10 and ../spark-sensor-esp. Under a minute.
#   ./build.sh          all of it
#   ./build.sh check    without the production files and the pictures
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
P=spark-sensor-esp-12v
KPY=/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3

python3 sim/supply.py --check
python3 gen_footprints.py
python3 gen_sch.py
kicad-cli sch erc --severity-all --exit-code-violations -o erc.rpt $P.kicad_sch
kicad-cli sch export netlist -o $P.net $P.kicad_sch
python3 check_netlist.py
"$KPY" gen_pcb.py
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all --exit-code-violations \
  -o drc.rpt $P.kicad_pcb
"$KPY" sim/heat.py
[ "${1:-}" = check ] && exit

OUT=production
rm -rf $OUT
mkdir -p $OUT/gerbers
kicad-cli pcb export gerbers --check-zones -o $OUT/gerbers/ \
  -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts $P.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th \
  --generate-map --map-format pdf -o $OUT/gerbers/ $P.kicad_pcb
kicad-cli pcb export pos --side front --format csv --units mm -o $OUT/$P-top-pos.csv $P.kicad_pcb
python3 gen_jlcpcb.py $OUT/$P-top-pos.csv $OUT/jlcpcb
(cd $OUT/gerbers && zip -q -X ../$P-gerbers.zip ./*)
kicad-cli pcb export step --subst-models --force -o $OUT/$P.step $P.kicad_pcb
kicad-cli sch export pdf -o schematic.pdf $P.kicad_sch

for side in top bottom; do
  kicad-cli pcb render --side $side --background transparent --quality high -w 1000 -h 1800 --zoom 0.95 \
    -o render-$side.png $P.kicad_pcb
done
kicad-cli pcb render --side top --rotate "-45,0,-25" --perspective --background transparent --quality high \
  -w 1500 -h 1300 --zoom 0.8 -o render-3d.png $P.kicad_pcb
echo "BUILD OK"
