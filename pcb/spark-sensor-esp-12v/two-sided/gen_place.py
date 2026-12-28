#!/usr/bin/env python3
"""Placement study: the circuit of spark-sensor-esp-12v with parts on both sides. No tracks, not a board to order.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_place.py

Writes two-sided.kicad_pcb and jlcpcb/cpl.csv. ../gen_pcb.py does the work, with the numbers below in place of its own.
Coordinates as there: mm, seen from the top on both sides, antenna edge at y = -0.5, USB edge at x = W.
"""
import csv
import os
import shutil
import sys

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import gen_jlcpcb  # noqa: E402
import gen_pcb as g  # noqa: E402

W, H = 23.2, 44.5                        # outline: 23.2 x 45
FRONT = {
    "U1": (11.6, 9.75, 0),
    "J4": (1.5, 6.4, 0),
    "J3": (21.55, 19.1, 180),
    "J2": (W - 6.2, 25.6, 0),
    "J1": (2.8, H - 4.8, 0),
    "H1": (3.6, 24.45, 0),
    "H2": (W - 3.6, H - 3.6, 0),
    # what a hand or an eye must reach, and what is heavy or tall
    "SW1": (10.2, 22.25, 180),
    "LED1": (9.5, 25.3, 180),
    "TP1": (8.4, 27.6, 0),
    "R4": (4.4, 29.8, 180),
    "L1": (20.5, 33.0, 0),
    "D4": (14.2, 27.95, 90),
    "C13": (9.5, 30.05, 180),
    "C3": (20.6, 36.35, 180),
    "R8": (14.2, 22.3, 90),
    "R9": (15.78, 22.3, 90),
}
BACK = {
    # under the module, left: its pins 3 to 11, and J4
    "C5": (5.2, 5.72, 180),
    "C6": (5.0, 7.55, 180),
    "C8": (5.0, 9.13, 180),
    "R11": (5.0, 10.71, 0),
    "R13": (5.0, 12.29, 180),
    "R14": (5.0, 13.87, 180),
    "R12": (5.0, 15.45, 0),
    # under the module, right: EN and IO0, and J3
    "C7": (17.8, 5.6, 0),
    "R10": (17.8, 7.2, 180),
    "R15": (17.8, 8.8, 180),
    # under the module, below the vias of its ground pad (x 9.6 to 13.2, y 10.2 to 14.6): the spark detector
    "D1": (8.4, 19.2, 180),
    "Q1": (8.7, 16.4, 0),
    "C1": (12.5, 19.2, 0),
    "R5": (12.3, 17.3, 0),
    "R6": (12.3, 15.7, 180),
    "U3": (16.2, 16.5, 0),
    "C2": (16.9, 19.3, 0),
    "R7": (17.8, 13.9, 180),
    # high voltage: from the terminal along the left edge
    "R1": (2.65, 35.9, 90),
    "R2": (2.65, 32.1, 90),
    "R3": (5.6, 29.3, 0),
    # USB
    "U4": (14.4, 23.2, 90),
    "R19": (11.0, 23.4, 0),
    "C12": (11.0, 25.0, 180),
    "D3": (13.9, 27.45, 0),
    # supply: from the terminal up to VIN, then the converter under L1
    "F1": (12.7, 35.0, 180),
    "D2": (12.7, 32.5, 180),
    "C11": (12.6, 30.0, 180),
    "C10": (15.83, 31.75, 90),
    "U2": (18.75, 32.55, 180),
    "C9": (21.7, 32.2, 270),
    "C4": (21.95, 35.6, 270),
    "R16": (19.2, 35.15, 180),
    "R17": (19.2, 36.75, 180),
    "R18": (16.2, 35.9, 90),
}
J4_TEXT, J3_TEXT = g.J4_TEXT, g.J3_TEXT
# LED stands higher than its pin: the white triangle of U1 is there
TEXTS = [("F", "SPARK", 2.95, 32.7, 1.0, 0, "c"), ("F", "GND", 7.88, 32.7, 1.0, 0, "c"), ("F", "+12V", 12.96, 32.7, 1.0, 0, "c")]
TEXTS += [("F", t, 2.95, 6.4 + 2.54 * i if i else 4.9, 0.9, 90, "c") for i, t in enumerate(J4_TEXT)]
TEXTS += [("F", t, 20.07, 19.1 - 2.54 * i, 1.0, 90, "c") for i, t in enumerate(J3_TEXT)]
TEXTS += [("B", "PLACEMENT STUDY", 9.0, 42.2, 1.0, 0, "c"), ("B", "NOT FOR ORDER", 9.0, 43.6, 1.0, 0, "c")]


def main():
    g.W, g.H, g.USB, g.PLACE, g.REF_POS = W, H, FRONT["J2"][:2], FRONT | BACK, {}
    g.TRACKS, g.VIAS, g.POURS, g.TEXTS = {}, {}, [], TEXTS
    g.PCB_FILE = os.path.join(HERE, "two-sided.kicad_pcb")
    g.v1.add_rsp_logo = lambda *a, **k: None
    for ext in ("kicad_pro", "kicad_dru"):         # the same rules
        shutil.copy(os.path.join(g.HERE, f"{g.NAME}.{ext}"), os.path.join(HERE, "two-sided." + ext))
    with open(os.path.join(g.HERE, "fp-lib-table"), encoding="utf-8") as f, \
            open(os.path.join(HERE, "fp-lib-table"), "w", encoding="utf-8") as out:
        out.write(f.read().replace("${KIPRJMOD}/", "${KIPRJMOD}/../"))
    g.main()

    board = pcbnew.LoadBoard(g.PCB_FILE)
    rows = []
    for fp in sorted(board.Footprints(), key=lambda f: gen_jlcpcb.v1.natural(f.GetReference())):
        ref, pos = fp.GetReference(), fp.GetPosition()
        if ref in BACK:
            fp.Flip(pos, pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
            fp.SetPosition(pos)
            fp.SetOrientationDegrees(BACK[ref][2])
        if not fp.HasField("LCSC"):
            continue
        rot, add = fp.GetOrientationDegrees(), gen_jlcpcb.v1.ROTATE.get(ref, 0)
        dx, dy = gen_jlcpcb.v1.SHIFT.get(ref, (0, 0))
        assert (dx, dy) == (0, 0) or ref in FRONT and rot == 0, "shift only written for an unturned part on top"
        # On the bottom JLCPCB counts the angle as seen from below, KiCad as seen from above (KiBot's position notes)
        turn = 180 - rot + add if ref in BACK else rot + add
        rows.append([ref, f"{pcbnew.ToMM(pos.x) + dx:.4f}", f"{-pcbnew.ToMM(pos.y) - dy:.4f}",
                     "bottom" if ref in BACK else "top", round(turn) % 360])
    assert pcbnew.SaveBoard(g.PCB_FILE, board, True)
    with open(g.PCB_FILE, encoding="utf-8") as f:
        text = f.read()
    with open(g.PCB_FILE, "w", encoding="utf-8") as f:     # the module's 3D block is one folder up
        f.write(text.replace("${KIPRJMOD}/", "${KIPRJMOD}/../"))
    os.makedirs(os.path.join(HERE, "jlcpcb"), exist_ok=True)
    with open(os.path.join(HERE, "jlcpcb", "cpl.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        w.writerows(rows)
    print(f"{len(rows)} parts, {sum(r[3] == 'bottom' for r in rows)} on the bottom; "
          f"{W} x {H - g.TOP} mm = {W * (H - g.TOP):.0f} mm2, one-sided 28 x 51.7 = {28 * 51.7:.0f} mm2")


if __name__ == "__main__":
    main()
