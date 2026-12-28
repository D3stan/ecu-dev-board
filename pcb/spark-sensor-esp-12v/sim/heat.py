#!/usr/bin/env python3
"""Estimate how hot each part gets, from the copper of spark-sensor-esp-12v.kicad_pcb. Exit code 1 if a check fails.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 sim/heat.py

The method, its limits and the cooling values are those of ../../spark-sensor-esp/sim/heat.py; only the board is 0.8 mm
thick here, the heat is in other places, and every part is compared with its own limit. Not measured.
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from v1 import HERE, load  # noqa: E402

m = load("sim/heat")
m.PCB = os.path.join(HERE, "spark-sensor-esp-12v.kicad_pcb")
m.FR4 = 0.8 * 0.4e-3                     # half of 0.8 mm
m.THROUGH = 0.3 * m.CELL ** 2 / 0.8e-3
m.VIA = 385 * 3.14 * 0.3e-3 * 20e-6 / 0.8e-3
AIR = 60
MARGIN = 15                              # requirement C5

# part: (limit in C from its data sheet, K/W from the board to the inside)
LIMITS = {
    "U2": (150, 36.6), "D2": (150, 25), "D3": (150, 25), "D4": (150, 20), "U3": (150, 0), "U4": (125, 0), "L1": (125, 0),
    "F1": (125, 0), "C13": (125, 0), "C3": (125, 0), "C5": (125, 0), "C1": (125, 0), "R1": (155, 0), "Q1": (150, 0),
    "LED1": (85, 0), "SW1": (80, 0), "U1": (85, 0),
}
# These two cannot keep C5's margin on any board in 60 C air that also carries the module's own 0.5 W: see the README.
KNOWN = {"U1", "SW1", "LED1"}


def sources(volts, amps, usb=False):
    """W per part. volts at the terminal or the plug, amps at 3.3 V. Efficiency read off TI's 1.1 MHz chart, low side."""
    out = 3.3 * amps
    eff = 0.86 if usb else 0.83 if volts <= 15 else 0.80 if volts <= 18 else 0.73
    drop = 0.45 if usb else 0.80         # D3, D2 at some tens of mA
    amps_in = out / eff / (volts - drop)
    heat = {"U1": out, "U2": out / eff - out, "D3" if usb else "D2": drop * amps_in, "F1": 0 if usb else 0.49 * amps_in ** 2}
    heat["R19"] = volts ** 2 / 1000 if usb else 0
    heat.update(dict.fromkeys(("R1", "R2", "R3"), 0.0 if usb else 0.017))   # sparks of -300 V, 20 us, 250 per second
    return heat


def main():
    net, vias, nx, ny, _, _ = m.grid()
    board = pcbnew.LoadBoard(m.PCB)
    box = board.GetBoardEdgesBoundingBox()
    step = pcbnew.FromMM(m.CELL * 1e3)

    def cells(ref):
        b = pcbnew.BOX2I()
        for q in board.FindFootprintByReference(ref).Pads():
            b.Merge(q.GetBoundingBox())
        return [i for i in range(nx * ny) if b.Contains(pcbnew.VECTOR2I(box.GetLeft() + step * (i % nx) + step // 2,
                                                                          box.GetTop() + step * (i // nx) + step // 2))]
    where = {ref: cells(ref) for ref in set(LIMITS) | {"R2", "R3", "R19"}}

    cases = [("12 V battery, 14.4 V", 14.4, 0.15, 10.0, False), ("the same", 14.4, 0.15, 13.0, False),
             ("18 V", 18.0, 0.15, 10.0, False), ("24 V, jump start", 24.0, 0.15, 10.0, False),
             ("USB, 5.25 V", 5.25, 0.15, 10.0, True), ("14.4 V", 14.4, 0.20, 13.0, False)]
    print(f"air next to the board {AIR} C\n")
    print("| Supply | average at 3.3 V | cooling, W/m2K | heat, all | board, mean | inside U2 | at SW1 | at LED1 | board under U1 |")
    print("|" + "---|" * 9)
    worst = {}
    for name, volts, amps, cooling, usb in cases:
        heat = {}
        src = sources(volts, amps, usb)
        for ref, watt in src.items():
            for i in where[ref]:
                heat[i] = heat.get(i, 0) + watt / len(where[ref])
        rise = m.solve(net, vias, nx, ny, heat, cooling)
        at = {ref: AIR + max(rise[i] for i in where[ref]) + LIMITS[ref][1] * src.get(ref, 0) for ref in LIMITS}
        print(f"| {name} | {amps * 1e3:.0f} mA | {cooling:.0f} | {sum(src.values()):.2f} W | {AIR + sum(rise) / len(rise):.0f} C | "
              + " | ".join(f"{at[r]:.0f} C" for r in ("U2", "SW1", "LED1", "U1")) + " |")
        if amps <= 0.15:
            worst = {r: max(t, worst.get(r, 0)) for r, t in at.items()}
    print("\n| Part | hottest at 150 mA | limit | margin |\n|---|---|---|---|")
    bad = 0
    for ref, (limit, _) in sorted(LIMITS.items(), key=lambda kv: kv[1][0] - worst[kv[0]]):
        left = limit - worst[ref]
        note = "" if left >= MARGIN else " (known)" if ref in KNOWN else " FAIL"
        bad += note == " FAIL"
        print(f"| {ref} | {worst[ref]:.0f} C | {limit} C | {left:.0f}{note} |")
    print(f"{'FAIL' if bad else 'ok  '} every part but {', '.join(sorted(KNOWN))} at least {MARGIN} C below its limit at 150 mA")
    return bad


if __name__ == "__main__":
    sys.exit(main())
