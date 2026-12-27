#!/usr/bin/env python3
"""Build spark-sensor.kicad_pcb from spark-sensor.net (plan steps 5-6).

Run with the KiCad Python (pcbnew), from any directory:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py

All coordinates are in mm, board-local: origin = top-left corner of the outline,
x to the right (J1 -> J2), y down. The board is saved unfilled; DRC refills it.
"""
import math
import os
import re

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
NET_FILE = os.path.join(HERE, "spark-sensor.net")
PCB_FILE = os.path.join(HERE, "spark-sensor.kicad_pcb")
PARENT_PCB = os.path.join(HERE, "..", "ecu-dev-board.kicad_pcb")
FP_DIR = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"

pcbnew.KIID.SeedGenerator(0x5A4B)  # deterministic UUIDs: same script -> same file

W, H, R_CORNER = 38.0, 22.0, 1.0   # outline
OX, OY = 100.0, 100.0              # where the board sits on the sheet

# ref: (x, y, rotation deg). Rotation is KiCad's (counter-clockwise on screen).
PLACE = {
    "J1": (5.5, 8.46, 270),     # pin 1 SPARK_IN (5.5, 8.46), pin 2 GND (5.5, 13.54), wire entry faces x=0
    "R2": (13.4, 8.46, 0),      # SPARK_IN 12.4 | HV_MID 14.4
    "R1": (17.4, 8.46, 0),      # HV_MID 16.4 | DET_A 18.4
    "D3": (16.75, 11.9, 180),   # K = DET_A (18.4, 11.9), A = GND (15.1, 11.9)
    "D1": (21.8, 9.41, 0),      # 1 DET_A (20.86, 8.46), 2 nc, 3 ENV (22.74, 9.41)
    "Q1": (21.2, 14.6, 0),      # B GND (20.26, 13.65), E DET_A (20.26, 15.55), C OUT_N (22.14, 14.6)
    "TP1": (21.2, 3.0, 0),
    "R3": (25.0, 3.0, 0),       # ENV 24.0 | GND 26.0
    "C1": (25.0375, 5.6, 0),    # ENV 24.0 | GND 26.075
    "D2": (26.0, 9.41, 180),    # 3 ENV (25.06, 9.41), 2 +3V3 (26.94, 8.46), 1 GND (26.94, 10.36)
    "C2": (29.0, 9.4975, 270),  # +3V3 (29.0, 8.46) | GND (29.0, 10.535)
    "R4": (25.0, 12.27, 0),     # ENV 24.0 | OUT 26.0
    "R5": (31.05, 12.0, 270),   # +3V3 (31.05, 11.0) | OUT_N (31.05, 13.0)
    "R6": (17.0, 15.55, 180),   # DET_A 18.0 | GND 16.0
    "J2": (36.1, 7.19, 0),      # 1 +3V3 7.19, 2 GND 9.73, 3 OUT 12.27, 4 OUT_N 14.81
    "H1": (31.0, 3.5, 0),
    "H2": (31.0, 18.5, 0),
}

# reference designator text: ref -> (x, y, angle)
REF_POS = {
    "J1": (9.4, 4.3, 0),
    "R2": (13.4, 7.0, 0),
    "R1": (17.4, 7.0, 0),
    "D3": (16.75, 13.6, 0),
    "D1": (21.8, 6.95, 0),
    "Q1": (21.2, 17.0, 0),
    "TP1": (21.2, 1.05, 0),
    "R3": (25.0, 1.4, 0),
    "C1": (22.3, 5.6, 0),
    "D2": (26.0, 7.1, 0),
    "C2": (28.25, 7.25, 0),
    "R4": (24.5, 13.75, 0),
    "R5": (29.55, 12.2, 90),
    "R6": (18.0, 17.05, 0),
    "J2": (36.1, 4.6, 0),
    "H1": (31.0, 0.9, 0),
    "H2": (31.0, 21.1, 0),
}

W_HV, W_SIG, W_PWR = 0.4, 0.3, 0.5
# net: list of (layer, width, [points]) polylines. A point is "REF.PAD" (pad centre) or (x, y),
# where x or y may also be "REF.PAD" to take that coordinate from the pad.
TRACKS = {
    "SPARK_IN": [("F", W_HV, ["J1.1", "R2.1"])],
    "HV_MID": [("F", W_HV, ["R2.2", "R1.1"])],
    "DET_A": [("F", W_HV, ["R1.2", "D1.1"]),
              ("F", W_HV, ["R1.2", "D3.1", ("R1.2", "Q1.2"), "Q1.2"]),
              ("F", W_HV, [("R1.2", "Q1.2"), "R6.1"])],
    "ENV": [("F", W_SIG, ["D1.3", (24.0, "D1.3"), "D2.3"]),
            ("F", W_SIG, ["TP1.1", "R3.1", (24.0, "C1.1"), (24.0, "D1.3"), "R4.1"])],
    "OUT": [("F", W_SIG, ["R4.2", ("R4.2", 13.6)]),
            ("B", W_SIG, [("R4.2", 13.6), (27.33, "J2.3"), "J2.3"])],
    "OUT_N": [("F", W_SIG, ["Q1.3", ("R5.2", "Q1.3"), (34.9, "Q1.3"), (35.11, "J2.4"), "J2.4"]),  # 45 deg jog to pin centre
              ("F", W_SIG, ["R5.2", ("R5.2", "Q1.3")])],
    "+3V3": [("F", W_PWR, ["D2.2", "C2.1", ("R5.1", "C2.1"), (33.83, "C2.1"), (35.1, "J2.1"), "J2.1"]),
             ("F", W_PWR, [("R5.1", "C2.1"), "R5.1"])],
    "GND": [("F", W_PWR, ["D2.1", (27.8, "D2.1"), (27.975, "C2.2"), "C2.2"]),  # D2 -> C2 (pins 1.9 vs 2.075 pitch)
            ("F", W_PWR, [(27.975, "C2.2"), (27.975, 11.25)]),                # -> via
            ("F", W_PWR, ["Q1.1", ("Q1.1", 12.45)]),                     # Q1 base -> via
            ("F", W_PWR, ["D3.2", ("D3.2", 13.3)]),                      # D3 anode -> via
            ("F", W_PWR, ["R6.2", ("R6.2", 17.05)]),                     # R6 -> via
            ("F", W_PWR, ["R3.2", ("R3.2", 4.3)]),                       # R3 -> via
            ("F", W_PWR, ["C1.2", (27.2, "C1.2")])],                     # C1 -> via
}
VIAS = {
    "OUT": [("R4.2", 13.6)],
    "GND": [(27.975, 11.25), ("Q1.1", 12.45), ("D3.2", 13.3), ("R6.2", 17.05), ("R3.2", 4.3), (27.2, "C1.2"),
            # stitching
            (2.0, 2.2), (9.0, 2.2), (2.0, 19.8), (9.0, 19.8), (13.0, 3.0), (13.0, 19.0),
            (24.5, 19.5), (37.0, 1.5), (37.0, 20.5), (24.5, 16.6)],
}

HOLE_KEEPOUT_D = 7.0
SILK_H, SILK_T = 0.8, 0.15
# free silkscreen text: (text, x, y, height, angle, justify)
TEXTS = [
    ("SPARK", 3.4, 4.2, 1.2, 0, "c"),
    ("GND", 3.4, 17.8, 1.2, 0, "c"),
    ("HV", 15.2, 5.6, 1.0, 0, "c"),
    ("ENV", 18.4, 3.0, SILK_H, 0, "r"),
    ("3V3", 33.95, 7.75, SILK_H, 0, "r"),
    ("GND", 34.5, 9.73, SILK_H, 0, "r"),
    ("OUT", 34.5, 12.27, SILK_H, 0, "r"),
    ("OUT_N", 34.55, 14.25, SILK_H, 0, "r"),
    ("spark-sensor v1.1", 19.0, 19.7, 1.0, 0, "c"),
]
# silkscreen lines: HV area box around R2/R1
SILK_LINES = [[(11.1, 6.35), (19.35, 6.35), (19.35, 10.2), (11.1, 10.2), (11.1, 6.35)]]


PAD_XY = {}  # "REF.PAD" -> board-local (x, y), filled after placement


def pt(p):
    if isinstance(p, str):
        return PAD_XY[p]
    x, y = p
    return (PAD_XY[x][0] if isinstance(x, str) else x, PAD_XY[y][1] if isinstance(y, str) else y)


def mm(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(OX + x), pcbnew.FromMM(OY + y))


def parse_netlist(path):
    text = re.sub(r"\s+", " ", open(path, encoding="utf-8").read())
    comps = {}
    for m in re.finditer(r'\(comp \(ref "([^"]+)"\) \(value "([^"]*)"\) \(footprint "([^"]*)"\)(.*?)\(tstamps "([0-9a-f-]+)"\)', text):
        ref, value, fpid, body, uuid = m.groups()
        fields = dict(re.findall(r'\(field \(name "([^"]+)"\) "([^"]*)"\)', body))
        comps[ref] = dict(value=value, fpid=fpid, uuid=uuid, fields=fields)
    pins = {}
    for chunk in text.split("(net (code ")[1:]:
        name = re.match(r'"\d+"\) \(name "([^"]*)"\)', chunk).group(1)
        for ref, pin in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', chunk):
            pins[(ref, pin)] = name
    return comps, pins


def add_poly_shape(board, layer, pts, width, closed=False, filled=False):
    if closed or filled:
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_POLY)
        s.SetPolyPoints([mm(*p) for p in pts])
        s.SetFilled(filled)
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
    add_poly_shape(board, e, [(r, 0), (W - r, 0)], 0.1)
    add_poly_shape(board, e, [(W, r), (W, H - r)], 0.1)
    add_poly_shape(board, e, [(W - r, H), (r, H)], 0.1)
    add_poly_shape(board, e, [(0, H - r), (0, r)], 0.1)
    k = r * (1 - math.sqrt(0.5))
    for start, mid, end in [((W - r, 0), (W - k, k), (W, r)), ((W, H - r), (W - k, H - k), (W - r, H)),
                            ((r, H), (k, H - k), (0, H - r)), ((0, r), (k, k), (r, 0))]:
        a = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        a.SetArcGeometry(mm(*start), mm(*mid), mm(*end))
        a.SetLayer(e)
        a.SetWidth(pcbnew.FromMM(0.1))
        board.Add(a)


def circle_pts(cx, cy, r, n=48):
    # circumscribed polygon so the real 7 mm circle is fully inside the keepout
    rr = r / math.cos(math.pi / n)
    return [(cx + rr * math.cos(2 * math.pi * i / n), cy + rr * math.sin(2 * math.pi * i / n)) for i in range(n)]


def add_zone(board, net, layer, pts, keepout=False):
    z = pcbnew.ZONE(board)
    if keepout:
        z.SetIsRuleArea(True)
        z.SetLayerSet(pcbnew.LSET.AllCuMask())
        z.SetDoNotAllowTracks(True)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowZoneFills(True)
        # Pads/footprints are not disallowed here: that would flag H1/H2 themselves. The parts
        # keepout is the stock MountingHole_3.2mm_M3 courtyard (6.99 mm circle), which DRC
        # enforces as courtyard overlap against every other footprint.
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
    else:
        z.SetLayer(layer)
        z.SetNet(net)
        z.SetLocalClearance(pcbnew.FromMM(0.3))
        z.SetMinThickness(pcbnew.FromMM(0.25))
        z.SetThermalReliefGap(pcbnew.FromMM(0.3))
        z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.4))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    poly = z.Outline()
    poly.NewOutline()
    for p in pts:
        poly.Append(mm(*p))
    board.Add(z)
    return z


def add_rsp_logo(board, cx=17.5, cy=12.0, scale=0.52):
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
            if '(layer "B.SilkS")' not in pb:
                continue
            pts = [(cx - float(x) * scale, cy - float(y) * scale)
                   for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', pb)]
            add_poly_shape(board, pcbnew.B_SilkS, pts, 0.0, filled=True)
        return
    raise RuntimeError("RSP B.SilkS LOGO footprint not found in " + PARENT_PCB)


def add_text(board, text, x, y, h, angle, just):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(h), pcbnew.FromMM(h)))
    t.SetTextThickness(pcbnew.FromMM(max(SILK_T, 0.15 * h)))
    t.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT,
                       "r": pcbnew.GR_TEXT_H_ALIGN_RIGHT}[just])
    t.SetPosition(mm(x, y))
    t.SetTextAngleDegrees(angle)
    board.Add(t)


def main():
    comps, pins = parse_netlist(NET_FILE)
    assert set(comps) == set(PLACE), (set(comps) ^ set(PLACE))
    if os.path.exists(PCB_FILE):
        os.remove(PCB_FILE)
    # Not NewBoard(): it rewrites spark-sensor.kicad_pro. Net classes and custom rules are read
    # from the project files by kicad-cli / pcbnew when the board is opened.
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
        fp = pcbnew.FootprintLoad(os.path.join(FP_DIR, lib + ".pretty"), name)
        assert fp is not None, c["fpid"]
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile("spark-sensor.kicad_sch")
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
        for name, value in c["fields"].items():
            if name not in ("Footprint", "Datasheet", "Description"):
                fp.SetField(name, value)
                fp.GetField(name).SetVisible(False)
                fp.GetField(name).SetLayer(pcbnew.F_Fab)
        rt = fp.Reference()
        rx, ry, ra = REF_POS[ref]
        rt.SetPosition(mm(rx, ry))
        rt.SetTextAngleDegrees(ra)
        rt.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(SILK_H), pcbnew.FromMM(SILK_H)))
        rt.SetTextThickness(pcbnew.FromMM(SILK_T))
        if ref in ("H1", "H2"):
            rt.SetVisible(False)  # would sit under the screw head / washer

    for net, polylines in TRACKS.items():
        for layer, width, pts in polylines:
            pts = [pt(p) for p in pts]
            for a, b in zip(pts, pts[1:]):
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
            v.SetWidth(pcbnew.FromMM(0.6))
            v.SetDrill(pcbnew.FromMM(0.3))
            v.SetNet(nets[net])
            board.Add(v)

    rect = [(0, 0), (W, 0), (W, H), (0, H)]  # zone outline is clipped by the board edge
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        add_zone(board, nets["GND"], layer, rect)
    for ref in ("H1", "H2"):
        x, y, _ = PLACE[ref]
        add_zone(board, None, None, circle_pts(x, y, HOLE_KEEPOUT_D / 2), keepout=True)

    for args in TEXTS:
        add_text(board, *args)
    for pts in SILK_LINES:
        add_poly_shape(board, pcbnew.F_SilkS, pts, 0.15)
    # pin-1 mark on J2: filled triangle pointing at pin 1, left of the connector outline
    jx, jy, _ = PLACE["J2"]
    add_poly_shape(board, pcbnew.F_SilkS, [(jx - 2.0, jy - 0.45), (jx - 1.55, jy), (jx - 2.0, jy + 0.45)],
                   0.1, filled=True)
    add_rsp_logo(board, cx=17.5, cy=12.0, scale=0.52)

    board.BuildConnectivity()
    assert pcbnew.SaveBoard(PCB_FILE, board, True)  # True: leave spark-sensor.kicad_pro untouched
    print("saved", PCB_FILE)


if __name__ == "__main__":
    main()
