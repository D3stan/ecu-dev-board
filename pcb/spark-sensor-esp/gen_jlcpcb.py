#!/usr/bin/env python3
"""Write production/jlcpcb/bom.csv and cpl.csv from the netlist and KiCad's position file.

JLCPCB turns and shifts some footprints differently from KiCad. ROTATE and SHIFT say by how much: found on
2026-12-28 by laying the pads of the footprint JLCPCB shows for each LCSC number (EasyEDA's public part data)
over the KiCad pads, pin by pin. The same method gives 0 for 0805 parts and 180 for SOT-23, as on the v1 boards
JLCPCB has built (../spark-sensor/production/jlcpcb-variant-C).
"""
import csv
import math
import os
import sys

from check_netlist import read

HERE = os.path.dirname(os.path.abspath(__file__))
ROTATE = {"U2": 270, "U3": 270, "U4": 270, "Q1": 180}                 # degrees to add; all other parts: 0
SHIFT = {"U1": (0, 2.55), "J2": (0, -1.571)}               # mm in the footprint's own axes, y down
FIELDS = {"R_0603_1608Metric": "0603", "C_0603_1608Metric": "0603", "C_0805_2012Metric": "0805",
          "R_0805_2012Metric_Pad1.20x1.40mm_HandSolder": "0805", "LED_0805_2012Metric": "0805"}


def natural(ref):
    return ref.rstrip("0123456789"), int(ref.lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))


def main(pos_csv, out):
    parts = {ref: p for ref, p in read()[1].items() if p["lcsc"]}
    with open(pos_csv, encoding="utf-8") as f:
        pos = {row["Ref"]: row for row in csv.DictReader(f)}
    assert set(parts) <= set(pos), sorted(set(parts) - set(pos))
    assert all(pos[r]["Side"] == "top" for r in parts)

    groups = {}
    for ref in sorted(parts, key=natural):
        p = parts[ref]
        groups.setdefault((p["value"], p["fpid"].split(":")[1], p["lcsc"]), []).append(ref)
    assert len(groups) == len({p["lcsc"] for p in parts.values()}), "one LCSC number with two values or footprints"
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "bom.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (value, fp, lcsc), refs in groups.items():
            w.writerow([value, ",".join(refs), FIELDS.get(fp, fp), lcsc])
    with open(os.path.join(out, "cpl.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for ref in sorted(parts, key=natural):
            x, y, rot = (float(pos[ref][k]) for k in ("PosX", "PosY", "Rot"))
            dx, dy = SHIFT.get(ref, (0, 0))
            a = math.radians(rot)                          # counter-clockwise; the file's y points up
            x += dx * math.cos(a) + dy * math.sin(a)
            y += dx * math.sin(a) - dy * math.cos(a)
            w.writerow([ref, f"{x:.4f}", f"{y:.4f}", "top", round(rot + ROTATE.get(ref, 0)) % 360])
    print(f"{len(parts)} parts of {len(groups)} types in bom.csv and cpl.csv")


if __name__ == "__main__":
    main(*sys.argv[1:])
