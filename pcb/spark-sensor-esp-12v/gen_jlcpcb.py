#!/usr/bin/env python3
"""Write production/jlcpcb/bom.csv and cpl.csv, with ../spark-sensor-esp/gen_jlcpcb.py and this board's rotations.

ROTATE and SHIFT were found on 2026-12-28 by the method described there. For the diodes, pad 1 is the cathode in both
JLCPCB's and KiCad's footprint. The USB contacts are part of the board and in neither file.
"""
import sys

from v1 import load

v1 = load("gen_jlcpcb")
v1.ROTATE = {"U2": 180, "U3": 270, "U4": 270, "Q1": 180}
v1.SHIFT = {"U1": (0, 2.55)}
v1.FIELDS |= {"C_1206_3216Metric": "1206", "Fuse_1206_3216Metric": "1206"}

if __name__ == "__main__":
    v1.main(*sys.argv[1:])
