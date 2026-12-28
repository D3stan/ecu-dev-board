#!/usr/bin/env python3
"""Make spark-sensor-esp-12v.pretty with the method of ../spark-sensor-esp/gen_footprints.py.

The module and the pad rows are the same; the terminal has three ways, and the USB socket is the board's own edge
(pcb-edge-usb-c/), so there is no footprint or 3D block for one.
"""
import os

from v1 import HERE, load

NAME = "spark-sensor-esp-12v"


def main():
    g = load("gen_footprints")
    g.LIB, g.MODELS = (os.path.join(HERE, NAME + end) for end in (".pretty", ".3dshapes"))
    for old in ("USB_C_TYPE-C-31-M-12", "Terminal_1x02_P5.08mm"):
        del g.MAKE[old]
    del g.BLOCKS["TYPE-C-31-M-12"]
    g.MAKE["Terminal_1x03_P5.08mm"] = (
        "TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-3-5.08_1x03_P5.08mm_Horizontal", (-6.0, 4.7), None)
    g.main()
    for f in os.listdir(g.LIB):         # the path of the 3D blocks
        path = os.path.join(g.LIB, f)
        with open(path, encoding="utf-8") as h:
            text = h.read()
        with open(path, "w", encoding="utf-8") as h:
            h.write(text.replace("${KIPRJMOD}/spark-sensor-esp.3dshapes/", f"${{KIPRJMOD}}/{NAME}.3dshapes/"))


if __name__ == "__main__":
    main()
