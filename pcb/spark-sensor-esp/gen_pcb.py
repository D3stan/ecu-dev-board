#!/usr/bin/env python3
"""Build spark-sensor-esp.kicad_pcb from spark-sensor-esp.net.

Run with the KiCad Python (pcbnew), from any directory:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py

The method is that of ../spark-sensor/gen_pcb.py. All coordinates are in mm, board-local: x from the
left edge, y down, the antenna edge at y = -0.5 and the spark terminal at y = 48. DRC refills the zones.
"""
import math
import os
import re

import pcbnew

from check_netlist import read

HERE = os.path.dirname(os.path.abspath(__file__))
PCB_FILE = os.path.join(HERE, "spark-sensor-esp.kicad_pcb")
PARENT_PCB = os.path.join(HERE, "..", "ecu-dev-board.kicad_pcb")
FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"

pcbnew.KIID.SeedGenerator(0x5E53)  # deterministic UUIDs: same script -> same file

W, TOP, H, R_CORNER = 25.0, -0.5, 48.0, 1.0   # outline: 25 x 48.5
OX, OY = 100.0, 100.0              # where the board sits on the sheet
ANT = 4.6                          # no copper above this line: antenna zone of the module

# ref: (x, y, rotation deg). Rotation is KiCad's (counter-clockwise on screen).
PLACE = {
    "U1": (11.95, 9.75, 0),       # left pads x = 4.95, right pads x = 18.95, antenna end flush with the board edge
    # left strip: 3.3 V lane at the very edge, one part per row
    "C5": (2.1, 5.5, 0),
    "C6": (2.425, 7.32, 180),
    "C8": (2.425, 9.6, 180),
    "R11": (2.425, 11.1, 0),
    "R14": (2.425, 13.2, 180),
    "R13": (2.425, 15.15, 180),
    "LED1": (2.75, 17.57, 90),
    "R12": (2.425, 20.0, 0),
    # right strip
    "C7": (20.65, 7.3, 270),
    "R10": (20.65, 17.2, 90),
    "R15": (20.65, 13.9, 90),
    "J3": (23.35, 19.1, 180),      # 1 3V3 (19.1), 2 GND, 3 TX, 4 RX, 5 IO0, 6 EN (6.4)
    "J4": (1.85, 22.75, 0),        # 1 LED, 2 GND, 3 WHEEL, 4 3V3, 5 BTN, 6 GND (35.45)
    # power
    "J2": (21.75, 26.3, 90),      # opening to x = 25, sticks out 0.4 mm
    "U4": (14.4, 26.3, 180),      # the USB lines pass from right to left: D+ on 3 and 4 (top), D- on 1 and 6
    "U2": (7.65, 24.65, 90),      # below, from the left: 1 GND, 2 3V3, 3 VBUS; tab 3V3 at the top
    "C3": (10.8, 29.8, 180),
    "C4": (7.3, 29.8, 0),
    "R8": (14.5, 28.78, 180),
    "R9": (15.75, 22.95, 90),
    # spark input
    "J1": (9.96, 43.2, 0),        # 1 SPARK (9.96), 2 GND (15.04), wires enter at y = 48
    "R1": (9.96, 35.6, 90),
    "R2": (7.1, 34.6, 180),
    "R3": (7.1, 32.0, 0),
    "R4": (12.6, 35.5, 270),
    "Q1": (14.5, 31.8, 0),
    "D1": (14.95, 35.1, 90),
    "C1": (17.45, 33.9, 270),
    "R5": (20.05, 32.7, 0),
    "R6": (23.1, 32.7, 180),
    "U3": (21.2, 35.4, 0),
    "C2": (24.0, 35.3, 270),
    "R7": (20.0, 38.2, 180),
    "TP1": (23.2, 38.9, 0),
    "SW1": (3.5, 39.0, 0),
    "H1": (3.45, 44.5, 0),
    "H2": (21.55, 44.5, 0),
}

# reference on the silkscreen: ref -> (x, y, angle). Parts not named here keep theirs on the fab layer only.
REF_POS = {
    "R4": (11.28, 35.5, 90),
}
REF_H = 0.8                       # between R1 and R4 there is no room for 1.0

W_HV, W_SIG, W_PWR = 0.4, 0.25, 0.5
# net: list of (layer, width, [points]) polylines. A point is "REF.PAD" (pad centre) or (x, y),
# where x or y may also be "REF.PAD" to take that coordinate from the pad.
TRACKS = {
    # ---- spark input
    "SPARK": [("F", W_HV, ["J1.1", "R1.1"])],
    "HV1": [("F", W_HV, ["R1.2", "R2.1"])],
    "HV2": [("F", W_HV, ["R2.2", "R3.1"])],
    "EMIT": [("F", W_HV, ["R3.2", (12.2, "R3.2"), (12.95, "Q1.2"), "Q1.2"]),
             ("F", W_HV, [(12.6, 32.4), "R4.1"]),
             ("F", W_HV, ["Q1.2", ("Q1.2", 33.3), (14.31, "D1.2"), "D1.2"])],
    "COL": [("F", W_SIG, ["Q1.3", (16.25, "Q1.3"), "C1.1"]),
            ("F", W_SIG, ["C1.1", (18.975, "C1.1"), "R5.1"])],
    "TRIG": [("F", W_SIG, ["R5.2", "R6.2"]),
             ("F", 0.2, ["R5.2", ("R5.2", 33.05), (20.375, 33.55), (19.2, 33.55), (18.95, 33.8), (18.95, 35.15), (19.2, "U3.2"), "U3.2"])],
    "SPARK_BUF": [("F", W_SIG, ["U3.4", ("U3.4", 37.2), (21.34, "R7.1"), "R7.1"])],
    "SPARK_N": [("F", W_SIG, ["R7.2", (18.4, 37.425)]),
                ("F", W_SIG, ["R7.2", ("R7.2", 39.0), (19.575, 39.4), (22.7, 39.4), "TP1.1"]),
                ("B", W_SIG, [(18.4, 37.425), (16.6, 35.625), (16.6, 27.0), (6.3, 16.7), (6.3, "U1.8")]),
                ("F", W_SIG, [(6.3, "U1.8"), "U1.8"])],
    # ---- power
    "VBUS": [("F", W_PWR, ["J2.A9", (18.3, 23.85)]),
             ("F", 0.3, [(18.3, 23.85), (18.5, 23.85), (19.3, 24.65), (19.3, 27.95), (18.5, 28.75), (18.3, 28.75)]),
             ("F", W_PWR, ["J2.A4", (16.9, "J2.A4"), (15.9, "C3.1"), "C3.1", ("C3.1", 28.9), (10.8, 28.1), ("U2.3", 28.1)]),
             ("F", W_SIG, ["U4.5", (13.8, 26.3), (14.15, 25.95), (14.42, 25.95)]),
             ("B", 0.3, [(14.42, 25.95), (13.8, 25.95), (13.8, "C3.1")])],
    "+3V3": [("F", W_PWR, [(3.6, 21.1), (1.15, 21.1), (0.75, 20.7), (0.75, 5.9), "C5.1"]),
             ("F", 0.4, ["C6.1", ("C6.1", 8.2)]),
             ("F", 0.4, [(0.75, 8.2), (4.6, 8.2), "U1.3"]),
             ("F", W_PWR, [(3.35, 21.1), (3.35, 29.92), (2.9, "J4.4"), "J4.4"]),
             ("B", W_PWR, [(11.0, 20.4), (11.3, 20.7), (21.6, 20.7), "J3.1"]),
             ("F", W_SIG, ["R10.1", (21.725, 19.1), "J3.1"]),
             ("F", W_SIG, ["R10.1", (19.75, 17.125), (19.75, 15.625), "R15.1"]),
             ("B", 0.3, ["J3.1", (24.15, 20.05), (24.15, 31.3)]),
             ("F", 0.3, [(24.15, 31.3), ("R6.1", 31.6), "R6.1", ("R6.1", 34.4), "C2.1"]),
             ("F", 0.3, ["C2.1", (22.4, "C2.1"), "U3.5"])],
    # ---- USB
    "Net-(J2-CC1)": [("F", 0.2, ["J2.A5", (16.9, "J2.A5"), (15.67, "R8.1"), "R8.1"])],
    "Net-(J2-CC2)": [("F", 0.2, ["J2.B5", (16.3, "J2.B5"), (15.75, 24.0), "R9.1"])],
    "USB_DM": [("F", 0.2, ["J2.A7", (18.5, "J2.A7"), (18.75, 26.3), (18.75, 26.8), (18.5, "J2.B7"), "J2.B7"]),
               ("F", 0.2, ["J2.B7", (16.5, "J2.B7"), (16.3, "U4.1"), "U4.1"]),
               ("F", 0.2, ["U4.1", "U4.6", (12.5, "U4.6"), (12.3, 27.05), (12.3, 20.55), (11.95, 20.2), "U1.23"])],
    "USB_DP": [("F", 0.2, ["J2.A6", (16.86, "J2.A6"), (16.67, 26.36), (16.67, 25.74), (16.48, "J2.B6")]),
               ("F", 0.2, ["J2.B6", (16.4, "J2.B6"), (16.2, "U4.3"), "U4.3"]),
               ("F", 0.2, ["U4.3", "U4.4", ("U4.4", 24.5), (12.8, 24.02), "U1.24"])],
    # ---- flashing row
    "TX": [("F", W_SIG, ["U1.39", (19.3, "U1.39"), (19.85, 12.0)]), ("B", W_SIG, [(19.85, 12.0), (21.87, "J3.3"), "J3.3"])],
    "RX": [("F", W_SIG, ["U1.40", (19.85, "U1.40")]), ("B", W_SIG, [(19.85, "U1.40"), (20.73, "J3.4"), "J3.4"])],
    "IO0": [("F", W_SIG, ["U1.4", (17.4, "U1.4")]), ("B", W_SIG, [(17.4, "U1.4"), (23.16, "U1.4"), "J3.5"]),
            ("F", W_SIG, ["R15.2", ("R15.2", 10.0)]), ("B", W_SIG, [("R15.2", 10.0), ("R15.2", "U1.4")])],
    "EN": [("F", W_SIG, ["U1.45", (20.525, "U1.45"), "C7.1"]),
           ("F", W_SIG, ["C7.1", (23.125, "C7.1"), "J3.6"]),
           ("F", W_SIG, [(21.65, "C7.1"), (21.65, 15.375), "R10.2"])],
    # ---- button, LED, wheel sensor
    "BTN": [("F", W_SIG, ["C8.1", "R11.2", (4.1, 11.95), (4.1, "U1.9"), "U1.9"])],
    "BTN_EXT": [("F", W_SIG, ["R11.1", ("R11.1", 12.1)]),
                ("B", W_SIG, [("R11.1", 12.1), (3.55, 14.05), (3.55, 32.2), (2.84, "J4.5"), "J4.5"]),
                ("B", W_SIG, [(3.55, 32.2), (3.55, 36.4), (4.45, 37.3)]),
                ("F", W_SIG, [(4.45, 37.3), (5.725, 38.575), "SW1.2"])],
    "LED": [("F", W_SIG, ["U1.10", ("R14.1", "U1.10"), "R14.1"]), ("F", W_SIG, [("R14.1", "U1.10"), "R13.1"])],
    "LED_EXT": [("F", W_SIG, ["R14.2", ("R14.2", 14.2)]),
                ("B", W_SIG, [("R14.2", 14.2), (0.9, 14.9), (0.9, 21.75), "J4.1"])],
    "LED_A": [("F", W_SIG, ["R13.2", ("R13.2", 15.53), "LED1.2"])],
    "WHEEL": [("F", W_SIG, ["U1.11", (4.1, "U1.11"), (4.1, 19.15), "R12.2"])],
    "WHEEL_EXT": [("F", W_SIG, ["R12.1", ("R12.1", 19.05)]),
                  ("B", W_SIG, [("R12.1", 19.05), (3.1, 20.55), (3.1, 26.63), "J4.3"])],
    # ---- short ground tracks, the zones do the rest
    "GND": [("F", 0.4, ["C5.2", (4.15, 5.5)]),
            ("F", 0.3, ["C6.2", (2.0, 6.95), (2.425, 6.53)]),
            ("F", 0.3, ["LED1.1", (2.3, 18.2), (1.5, 18.2)]),
            ("F", 0.3, ["C8.2", (1.6, 9.2), (1.45, 8.85)]),
            ("F", W_PWR, ["U2.1", ("U2.1", 29.35)]),
            ("F", W_PWR, ["C4.2", "C3.2"]),
            ("F", W_PWR, ["R4.2", (13.5, 37.4)]),
            ("F", 0.3, ["U3.3", (21.1, "U3.3")]),
            ("F", 0.4, ["Q1.1", (14.75, "Q1.1")]),
            ("F", 0.4, ["C1.2", ("C1.2", 35.0), (18.1, 35.6)]),
            ("F", 0.4, ["C2.2", ("C2.2", 37.0)]),
            ("F", 0.4, ["R8.2", (12.75, "R8.2")]),
            ("F", W_SIG, ["U4.2", (15.04, 26.3), (14.69, 26.65), (14.42, 26.65)]),
            ("F", 0.3, ["U1.63", ("U1.63", 20.3)]),
            ("F", 0.4, ["J2.A12", (16.85, 22.2)]),
            ("F", 0.4, ["J2.A12", ("J2.A12", 21.98), (18.62, 21.98)]),
            ("F", 0.4, ["J2.A1", ("J2.A1", 30.62), (18.62, 30.62)])],
}
# net: (x, y) or (x, y, diameter); drill is always 0.3
VIAS = {
    "SPARK_N": [(18.4, 37.425), (6.3, "U1.8")],
    "VBUS": [(14.42, 25.95, 0.5), (13.8, "C3.1", 0.5)],
    "+3V3": [(11.0, 20.4), (24.15, 31.3)],
    "TX": [(19.85, 12.0)],
    "RX": [(19.85, "U1.40")],
    "IO0": [(17.4, "U1.4"), ("R15.2", 10.0)],
    "BTN_EXT": [("R11.1", 12.1), (4.45, 37.3)],
    "LED_EXT": [("R14.2", 14.2, 0.5)],
    "WHEEL_EXT": [("R12.1", 19.05, 0.5)],
    "GND": [(1.5, 18.2, 0.5), (1.45, 8.85, 0.5), ("U2.1", 29.35), (9.05, "C3.2", 0.5), (13.5, 37.4), (21.1, "U3.3"),
            (14.75, "Q1.1"), (18.1, 35.6), ("C2.2", 37.0), (12.75, "R8.2"), (14.42, 26.65, 0.5), ("U1.63", 20.3, 0.5), (16.85, 22.2), (4.15, 5.5, 0.5), (2.425, 6.53, 0.5),
            # under the module, between the nine pads of its ground pad, and around them
            (11.125, 11.475, 0.5), (12.775, 11.475, 0.5), (11.125, 13.125, 0.5), (12.775, 13.125, 0.5),
            (8.4, 10.6), (15.5, 10.6), (8.4, 14.0), (15.5, 14.0), (15.5, 17.0), (9.5, 16.6),
            # along the edge of the antenna zone
            (7.0, 6.6), (9.5, 6.6), (12.0, 6.6), (14.5, 6.6), (17.0, 6.6), (24.15, 5.2),
            # stitching
            (17.0, 12.5), (24.15, 7.67),
            (12.4, 39.5), (12.4, 45.5), (17.0, 39.0), (18.3, 41.0), (6.9, 41.0), (24.15, 40.6),
            (12.5, 30.65), (18.4, 31.9), (7.2, 47.2), (17.9, 47.2)],
}
Z33 = [(3.1, 20.85), (5.9, 20.85), (5.9, 20.05), (12.2, 20.05), (12.2, 29.2), (7.2, 29.2), (7.2, 30.15), (5.9, 30.15),
       (5.9, 29.2), (3.1, 29.2)]   # heat of U2's tab

HOLE_KEEPOUT_D = 7.0
SILK_H, SILK_T = 1.0, 0.15
# free silkscreen text: (layer, text, x, y, height, angle, justify)
TEXTS = [
    ("F", "SPARK", 6.7, 36.65, SILK_H, 0, "c"),
    ("F", "GND", 17.35, 36.75, SILK_H, 0, "c"),
    ("F", "HV", 10.2, 33.2, SILK_H, 0, "c"),
    ("F", "OUT", 20.4, 40.3, SILK_H, 0, "c"),
]
TEXTS += [("F", t, 21.87, y, SILK_H, 90, "c") for t, y in
          (("3V3", 19.1), ("GND", 16.56), ("TX", 14.02), ("RX", 11.48), ("IO0", 8.94), ("EN", 6.4))]
TEXTS += [("F", t, 3.34, y, SILK_H, 90, "c") for t, y in
          (("LED", 22.75), ("GND", 25.29), ("WHL", 27.83), ("3V3", 30.37), ("BTN", 32.91), ("GND", 35.45))]
TEXTS += [("B", t, 21.4, y, SILK_H, 0, "l") for t, y in
          (("3V3", 19.1), ("GND", 16.56), ("TX", 14.02), ("RX", 11.48), ("IO0", 8.94), ("EN", 6.4))]
TEXTS += [("B", t, 3.6, y, SILK_H, 0, "r") for t, y in
          (("LED", 22.75), ("GND", 25.29), ("WHL", 27.83), ("3V3", 30.37), ("BTN", 32.91), ("GND", 35.45))]
TEXTS += [
    ("B", "SPARK", 9.96, 40.7, 1.0, 0, "c"),
    ("B", "GND", 15.04, 40.7, 1.0, 0, "c"),
    ("B", "spark-sensor-esp", 14.6, 33.6, SILK_H, 0, "c"),
    ("B", "v1.0", 14.6, 35.0, SILK_H, 0, "c"),
    ("B", "5 V from USB only,", 12.5, 36.7, SILK_H, 0, "c"),
    ("B", "never the motorcycle", 12.5, 38.1, SILK_H, 0, "c"),
]
SILK_LINES = []

PAD_XY = {}  # "REF.PAD" -> board-local (x, y), filled after placement


def pt(p):
    if isinstance(p, str):
        return PAD_XY[p]
    x, y = p[:2]
    return (PAD_XY[x][0] if isinstance(x, str) else x, PAD_XY[y][1] if isinstance(y, str) else y)


def mm(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))


def add_poly_shape(board, layer, pts, width, filled=False):
    if filled:
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
        s.SetPolyPoints([mm(*p) for p in pts])
        s.SetFilled(True)
        s.SetLayer(layer)
        s.SetWidth(pcbnew.FromMM(width))
        board.Add(s)
        return
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(mm(*a))
        s.SetEnd(mm(*b))
        s.SetLayer(layer)
        s.SetWidth(pcbnew.FromMM(width))
        board.Add(s)


def add_outline(board):
    r, e = R_CORNER, pcbnew.Edge_Cuts
    t = TOP
    for a, b in (((r, t), (W - r, t)), ((W, t + r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, t + r))):
        add_poly_shape(board, e, [a, b], 0.1)
    k = r * (1 - math.sqrt(0.5))
    for start, mid, end in [((W - r, t), (W - k, t + k), (W, t + r)), ((W, H - r), (W - k, H - k), (W - r, H)),
                            ((r, H), (k, H - k), (0, H - r)), ((0, t + r), (k, t + k), (r, t))]:
        a = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        a.SetArcGeometry(mm(*start), mm(*mid), mm(*end))
        a.SetLayer(e)
        a.SetWidth(pcbnew.FromMM(0.1))
        board.Add(a)


def circle_pts(cx, cy, r, n=48):
    # circumscribed polygon so the real 7 mm circle is fully inside the keepout
    rr = r / math.cos(math.pi / n)
    return [(cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]


def add_zone(board, pts, net=None, layer=None, priority=0):
    """A copper zone, or without a net a rule area: no tracks, vias or copper on both layers."""
    z = pcbnew.ZONE(board)
    if net is None:
        z.SetIsRuleArea(True)
        z.SetLayerSet(pcbnew.LSET.AllCuMask())
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(True)
        # pads and footprints: the holes and the module themselves sit in these areas
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
    else:
        z.SetLayer(layer)
        z.SetNet(net)
        z.SetAssignedPriority(priority)
        z.SetLocalClearance(pcbnew.FromMM(0.25))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetThermalReliefGap(pcbnew.FromMM(0.25))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if priority else pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    poly = z.Outline()
    poly.NewOutline()
    for p in pts:
        poly.Append(mm(*p))
    board.Add(z)


def add_rsp_logo(board, cx, cy, scale):
    """Copy the RSP logo polygons from ../ecu-dev-board.kicad_pcb onto B.SilkS."""
    text = open(PARENT_PCB, encoding="utf-8").read()

    def sexpr(t, i):
        d, j, s = 0, i, False
        while True:
            c = t[j]
            if s:
                if c == "\\":
                    j += 1
                elif c == '"':
                    s = False
            elif c == '"':
                s = True
            elif c == "(":
                d += 1
            elif c == ")":
                d -= 1
                if d == 0:
                    return t[i:j + 1]
            j += 1
    for m in re.finditer(r'\(footprint "LOGO"', text):
        block = sexpr(text, m.start())
        if '(layer "B.SilkS")' not in block:
            continue
        for pm in re.finditer(r'\(fp_poly\b', block):
            pb = sexpr(block, pm.start())
            if '(layer "B.SilkS")' in pb:
                add_poly_shape(board, pcbnew.B_SilkS, [(cx - float(x) * scale, cy - float(y) * scale) for x, y in
                                                       re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', pb)], 0.0, filled=True)
        return
    raise RuntimeError("RSP B.SilkS LOGO footprint not found in " + PARENT_PCB)


def add_text(board, side, text, x, y, h, angle, just):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(pcbnew.F_SilkS if side == "F" else pcbnew.B_SilkS)
    t.SetMirrored(side == "B")
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(h * (0.7 if angle else 1)), pcbnew.FromMM(h)))  # rows: 2.54 mm pitch
    t.SetTextThickness(pcbnew.FromMM(max(SILK_T, 0.15 * h)))
    t.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT,
                       "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    t.SetPosition(mm(x, y))
    t.SetTextAngleDegrees(angle)
    board.Add(t)


def main():
    net_pins, comps = read()
    pins = {pin: name for name, ps in net_pins.items() for pin in ps}
    assert set(comps) == set(PLACE), (set(comps) ^ set(PLACE))
    if os.path.exists(PCB_FILE):
        os.remove(PCB_FILE)
    # Not NewBoard(): it rewrites the .kicad_pro. Net classes and custom rules are read from the project
    # files by kicad-cli and pcbnew when the board is opened.
    board = pcbnew.CreateEmptyBoard()

    nets = {}
    for name in sorted(set(pins.values())):
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n

    add_outline(board)

    for ref in sorted(comps):
        c = comps[ref]
        lib, name = c["fpid"].split(":", 1)
        fp = pcbnew.FootprintLoad(os.path.join(HERE if lib == "spark-sensor-esp" else FP_DIR, lib + ".pretty"), name)
        assert fp is not None, c["fpid"]
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile("spark-sensor-esp.kicad_sch")
        board.Add(fp)
        x, y, rot = PLACE[ref]
        fp.SetPosition(mm(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            num = pad.GetNumber()
            if num:
                pad.SetNet(nets[pins[(ref, num)]])
                pos = pad.GetPosition()
                PAD_XY[f"{ref}.{num}"] = (round(pcbnew.ToMM(pos.x) - OX, 4), round(pcbnew.ToMM(pos.y) - OY, 4))
        if c["lcsc"]:
            fp.SetField("LCSC", c["lcsc"])
            fp.GetField("LCSC").SetVisible(False)
            fp.GetField("LCSC").SetLayer(pcbnew.F_Fab)
        rt = fp.Reference()
        rt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(REF_H), pcbnew.FromMM(REF_H)))
        rt.SetTextThickness(pcbnew.FromMM(SILK_T))
        if ref in REF_POS:
            rx, ry, ra = REF_POS[ref]
            rt.SetPosition(mm(rx, ry))
            rt.SetTextAngleDegrees(ra)
        else:
            rt.SetVisible(False)

    for net, polylines in TRACKS.items():
        for layer, width, pts in polylines:
            pts = [pt(p) for p in pts]
            for a, b in zip(pts, pts[1:]):
                if a == b:
                    continue
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(mm(*a))
                t.SetEnd(mm(*b))
                t.SetWidth(pcbnew.FromMM(width))
                t.SetLayer(pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu)
                t.SetNet(nets[net])
                board.Add(t)
    for net, pts in VIAS.items():
        for p in pts:
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(mm(*pt(p)))
            v.SetWidth(pcbnew.FromMM(p[2] if len(p) > 2 else 0.6))
            v.SetDrill(pcbnew.FromMM(0.3))
            v.SetNet(nets[net])
            board.Add(v)

    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):       # clipped by the board edge
        add_zone(board, [(0, ANT), (W, ANT), (W, H), (0, H)], nets["GND"], layer)
    add_zone(board, Z33, nets["+3V3"], pcbnew.F_Cu, priority=1)
    add_zone(board, [(0, TOP), (W, TOP), (W, ANT), (0, ANT)])
    for ref in ("H1", "H2"):
        x, y, _ = PLACE[ref]
        add_zone(board, circle_pts(x, y, HOLE_KEEPOUT_D / 2))

    for args in TEXTS:
        add_text(board, *args)
    for pts in SILK_LINES:
        add_poly_shape(board, pcbnew.F_SilkS, pts, 0.15)
    add_rsp_logo(board, cx=12.9, cy=26.0, scale=0.37)

    board.BuildConnectivity()
    assert pcbnew.SaveBoard(PCB_FILE, board, True)  # True: leave the .kicad_pro untouched
    print("saved", os.path.basename(PCB_FILE))


if __name__ == "__main__":
    main()
