#!/usr/bin/env python3
"""Estimate how hot U2 gets, from the copper of spark-sensor-esp.kicad_pcb. Exit code 1 if above its limit.

    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 sim/heat.py

The board as two sheets of 0.5 mm cells, joined through the glass fibre and the vias. Not measured.
Left out: tracks, pads and parts that also carry heat (the result is a little too hot), the warmth of the air
in the box itself, and neighbours like a power bank (too cold). H is the assumption that matters most.
"""
import os
import sys

import pcbnew

PCB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "spark-sensor-esp.kicad_pcb")
CELL = 0.5e-3
CU = 385 * 35e-6                         # W/K between two cells of the same copper
FR4 = 0.8 * 0.8e-3                       # the same for half the thickness of FR4, along the board
THROUGH = 0.3 * CELL ** 2 / 1.6e-3       # one cell to the other side
VIA = 385 * 3.14 * 0.3e-3 * 20e-6 / 1.6e-3
# W/m2K per side, textbook values: radiation at 90 C against walls at 60 C 8.6, plus still air: 4.8 through a 6 mm gap,
# 1.4 through a 20 mm gap. The check uses the low one.
COOLING = (10.0, 13.0)
JB = 33.4                                # K/W, junction to board, TLV761 data sheet
LIMIT = 125
AIR = 60


def grid():
    """Copper net of each cell on both sides, vias per cell, and the size in cells."""
    board = pcbnew.LoadBoard(PCB)
    box = board.GetBoardEdgesBoundingBox()
    x0, y0 = box.GetLeft(), box.GetTop()
    step = pcbnew.FromMM(CELL * 1e3)
    nx, ny = box.GetWidth() // step, box.GetHeight() // step
    fills = [(z.GetNetname(), layer, z.GetFilledPolysList(layer)) for z in board.Zones() if not z.GetIsRuleArea()
             for layer in z.GetLayerSet().CuStack()]
    net = [[None] * (nx * ny), [None] * (nx * ny)]
    for i in range(nx * ny):
        p = pcbnew.VECTOR2I(x0 + step * (i % nx) + step // 2, y0 + step * (i // nx) + step // 2)
        for name, layer, poly in fills:
            if poly.Contains(p):
                net[layer == pcbnew.B_Cu][i] = name
    vias = [0] * (nx * ny)
    for t in board.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            p = t.GetPosition()
            vias[(p.y - y0) // step * nx + (p.x - x0) // step] += 1

    def cells(ref, pad=None):
        f = board.FindFootprintByReference(ref)
        # one pad, or the area of all pads: the footprint's own box would add the antenna and its keep-out
        pads = [q for q in f.Pads() if pad in (None, q.GetNumber())]
        b = pcbnew.BOX2I()
        for q in ([max(pads, key=lambda q: q.GetEffectivePolygon(pcbnew.F_Cu).Area())] if pad else pads):
            b.Merge(q.GetBoundingBox())
        return [i for i in range(nx * ny) if b.Contains(pcbnew.VECTOR2I(x0 + step * (i % nx) + step // 2,
                                                                          y0 + step * (i // nx) + step // 2))]
    return net, vias, nx, ny, cells("U2", "2"), cells("U1")


def solve(net, vias, nx, ny, heat, cooling):
    """Temperature rise of every cell, by conjugate gradients. heat: cell -> W, cells of the back come after the front."""
    n = nx * ny
    links = []
    for side in (0, 1):
        for i in range(n):
            for j, there in ((i + 1, i % nx < nx - 1), (i + nx, i + nx < n)):
                if there:
                    same = net[side][i] and net[side][i] == net[side][j]
                    links.append((side * n + i, side * n + j, FR4 + (CU if same else 0)))
    links += [(i, n + i, THROUGH + VIA * vias[i]) for i in range(n)]
    air = cooling * CELL ** 2
    diag = [air] * (2 * n)
    for a, b, g in links:
        diag[a] += g
        diag[b] += g

    def times(v):
        out = [d * x for d, x in zip(diag, v)]
        for a, b, g in links:
            out[a] -= g * v[b]
            out[b] -= g * v[a]
        return out
    x = [0.0] * (2 * n)
    r = [heat.get(i, 0.0) for i in range(2 * n)]
    total = sum(r)
    z = [a / d for a, d in zip(r, diag)]
    p, rz = z[:], sum(a * b for a, b in zip(r, z))
    for _ in range(2000):
        q = times(p)
        k = rz / sum(a * b for a, b in zip(p, q))
        x = [a + k * b for a, b in zip(x, p)]
        r = [a - k * b for a, b in zip(r, q)]
        z = [a / d for a, d in zip(r, diag)]
        rz, old = sum(a * b for a, b in zip(r, z)), rz
        if rz < 1e-12:
            break
        p = [a + rz / old * b for a, b in zip(z, p)]
    assert abs(sum(x) * air - total) < 0.01 * total, "heat in and heat out differ"
    return x


def main():
    net, vias, nx, ny, tab, module = grid()
    area = sum(c == "+3V3" for c in net[0]) * (CELL * 1e3) ** 2
    print(f"copper of U2's tab {area:.0f} mm2, air next to the board {AIR} C, 5.25 V from USB")
    print("| Average current | cooling, W/m2K | U2 | module | board, mean | at U2's tab | inside U2 |\n|" + "---|" * 7)
    worst = 0
    for amps, cooling in ((0.10, COOLING[0]), (0.15, COOLING[0]), (0.15, COOLING[1]), (0.20, COOLING[1])):
        u2, u1 = amps * (5.25 - 3.3), amps * 3.3
        heat = dict.fromkeys(tab, u2 / len(tab))
        for i in module:
            heat[i] = heat.get(i, 0) + u1 / len(module)
        rise = solve(net, vias, nx, ny, heat, cooling)
        at_tab = AIR + sum(rise[i] for i in tab) / len(tab)
        inside = at_tab + JB * u2
        print(f"| {amps * 1e3:.0f} mA | {cooling:.0f} | {u2:.2f} W | {u1:.2f} W | {AIR + sum(rise) / len(rise):.0f} C "
              f"| {at_tab:.0f} C | {inside:.0f} C |")
        if amps <= 0.15:
            worst = max(worst, inside)
    print(f"{'ok  ' if worst < LIMIT else 'FAIL'} U2 at 150 mA: {worst:.0f} C, limit {LIMIT} C")
    return worst >= LIMIT


if __name__ == "__main__":
    sys.exit(main())
