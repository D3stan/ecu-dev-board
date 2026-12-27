#!/bin/sh
# Rebuild production/ (gerbers, drill, position file, variant-B BOM, gerber zip)
# from spark-sensor.kicad_pcb and spark-sensor.kicad_sch. Run from anywhere.
set -eu
cd "$(dirname "$0")"
OUT=production
# only what this script makes: jlcpcb-variant-* are kept by hand
rm -rf "$OUT/gerbers" "$OUT/spark-sensor-gerbers.zip"
mkdir -p "$OUT/gerbers"

kicad-cli pcb export gerbers --check-zones -o "$OUT/gerbers/" \
  -l F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts \
  spark-sensor.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-units mm --excellon-separate-th \
  --generate-map --map-format pdf -o "$OUT/gerbers/" spark-sensor.kicad_pcb
kicad-cli pcb export pos --side front --format csv --units mm \
  -o "$OUT/spark-sensor-top-pos.csv" spark-sensor.kicad_pcb

# BOM for the default variant B, columns as pcb/production/bom.csv.
# Q1, R5, R6 (variant C only) and H1, H2 (plain holes) are left out; see README.
NET=$(mktemp -t spark-sensor-net)
kicad-cli sch export netlist -o "$NET" spark-sensor.kicad_sch
python3 - "$NET" "$OUT/bom-variant-B.csv" <<'EOF'
import csv, re, sys
NOT_FITTED_B = {"Q1", "R5", "R6", "H1", "H2"}
text = re.sub(r"\s+", " ", open(sys.argv[1], encoding="utf-8").read())
parts = re.findall(r'\(comp \(ref "([^"]+)"\) \(value "([^"]*)"\) \(footprint "([^"]*)"\)', text)
assert {r for r, _, _ in parts} >= NOT_FITTED_B, "variant refs changed, update this list"
nat = lambda r: (re.sub(r"\d+", "", r), int(re.sub(r"\D+", "", r)))
groups = {}
for ref, value, fp in parts:
    if ref in NOT_FITTED_B:
        continue
    fp = fp.split(":")[-1]
    fp = re.sub(r"^[RC]_(\d{4})_.*", r"\1", fp)  # 0805 like the main board BOM
    fp = re.sub(r"^D_", "", fp)
    groups.setdefault((value, fp), []).append(ref)
rows = sorted((sorted(refs, key=nat), fp, value) for (value, fp), refs in groups.items())
rows.sort(key=lambda r: nat(r[0][0]))
with open(sys.argv[2], "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["Designator", "Footprint", "Quantity", "Value", "LCSC Part #"])
    for refs, fp, value in rows:
        w.writerow([", ".join(refs), fp, len(refs), value, ""])
EOF
rm -f "$NET"

(cd "$OUT/gerbers" && zip -q -X ../spark-sensor-gerbers.zip ./*)
ls -1 "$OUT" "$OUT/gerbers"
