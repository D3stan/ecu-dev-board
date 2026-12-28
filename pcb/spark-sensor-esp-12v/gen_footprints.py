#!/usr/bin/env python3
"""Make spark-sensor-esp-12v.pretty with the method of ../spark-sensor-esp/gen_footprints.py.

The module and the pad rows are the same; the terminal has three ways, and the USB socket is the board's own edge: the
footprint in pcb-edge-usb-c/, with the outline below instead of its author's.
"""
import math
import os
import re
import uuid

from v1 import HERE, load

NAME = "spark-sensor-esp-12v"

# USB edge, mm. JLCPCB mills an outline to +-0.2 mm and a slot no narrower than 1.0 mm. A plug (GCT USB4151 drawing) has an
# opening of 6.83 +-0.025 and a shell of 8.25 +-0.03 mm: 6.60 + 0.2 still goes in, 8.60 - 0.2 still lets the shell pass.
# The author has 6.69, 8.40 and 0.855 mm.
TONGUE, WALLS, CUTTER = 6.60, 8.60, 0.5         # width, wall to wall, radius of the milling cutter
ROOT, OUTER, NOTCH = 3.0, 4.6, 3.0919           # half widths: root between the slot ends, end of the slot, latch notch
FILLET = 0.15                                   # outer corners, as the author has them


def usb_outline():
    """The upper half of the edge as (x, y) points and arcs (centre, radius), y > 0. Origin and x axis are the author's."""
    t, w, r, f = TONGUE / 2, WALLS / 2, CUTTER, FILLET

    def blend(centre_y, edge_y, side):
        """From a cut of radius r around (0, centre_y) over a corner f to a straight edge: dx of f's centre, touching point."""
        cy = edge_y + side * f
        dx = math.sqrt((r + f) ** 2 - (cy - centre_y) ** 2)
        return dx, (dx * r / (r + f), centre_y + (cy - centre_y) * r / (r + f))
    inner, outer = ROOT + r, OUTER - r                      # y of the cutter in the two corners of the slot's end
    a, pa = blend(inner, t, -1)
    b, pb = blend(outer, w, +1)
    n, pn = blend(NOTCH + r, t, -1)
    n0, n1 = 1.5917, 3.3082                                 # the notch opens and closes where the author's does
    lead = math.atan2(0.2516, 0.6289)                       # slope of the tip, the author's; its end stays too
    tip = (4.3, 2.9434)
    cx = tip[0] - (t - f - tip[1]) / math.tan(lead)
    s, c = math.sin(lead), math.cos(lead)
    flare = math.atan2(0.3946, 0.7898)                      # the mouth, ends at the board's edge as the author's
    mx = 6.2 - (4.7 - w - 1 + math.cos(flare)) / math.tan(flare) - math.sin(flare)
    return [
        ("line", (0, inner), (0, outer)),
        ("arc", (0, inner), (r, inner), (r + pa[0], pa[1])),
        ("arc", (r + pa[0], pa[1]), (r + a, t - f), (r + a, t)),
        ("line", (r + a, t), (n0, t)),
        ("arc", (n0, t), (n0, t - f), (n0 + n - pn[0], pn[1])),
        ("arc", (n0 + n - pn[0], pn[1]), (n0 + n, NOTCH + r), (n0 + n, NOTCH)),
        ("line", (n0 + n, NOTCH), (n1 - n, NOTCH)),
        ("arc", (n1 - n, NOTCH), (n1 - n, NOTCH + r), (n1 - n + pn[0], pn[1])),
        ("arc", (n1 - n + pn[0], pn[1]), (n1, t - f), (n1, t)),
        ("line", (n1, t), (cx, t)),
        ("arc", (cx, t), (cx, t - f), (cx + f * s, t - f + f * c)),
        ("line", (cx + f * s, t - f + f * c), (tip[0] + f * s, tip[1] + f * c)),
        ("arc", (tip[0] + f * s, tip[1] + f * c), tip, (tip[0] + f, tip[1])),
        ("arc", (0, outer), (r, outer), (r + pb[0], pb[1])),
        ("arc", (r + pb[0], pb[1]), (r + b, w + f), (r + b, w)),
        ("line", (r + b, w), (mx, w)),
        ("arc", (mx, w), (mx, w + 1), (mx + math.sin(flare), w + 1 - math.cos(flare))),
        ("line", (mx + math.sin(flare), w + 1 - math.cos(flare)), (6.2, 4.7)),
    ], tip


def usb_footprint():
    """The author's footprint with this outline. Everything else in the file is copied."""
    with open(os.path.join(HERE, "pcb-edge-usb-c", "pcb-edge-usb-c.pretty", "PCBTypeC_14P.kicad_mod"), encoding="utf-8") as f:
        text = f.read()
    text, n = re.subn(r'^\t\(fp_(?:line|arc)\n(?:(?!^\t\)\n).)*?\(layer "Edge\.Cuts"\).*?^\t\)\n', "", text, flags=re.S | re.M)
    assert n == 37 and "Edge.Cuts" not in text, n
    half, tip = usb_outline()
    shapes = [("line", (tip[0] + FILLET, -tip[1]), (tip[0] + FILLET, tip[1]))]
    for kind, *p in half:
        shapes += [(kind, *p), (kind, *((x, -y) for x, y in p))]
    out = ""
    for kind, a, *mid, b in shapes:
        points = [("start", a), ("end", b)]
        if mid:                                             # the middle of the shorter arc around the centre
            (cx, cy), radius = mid[0], math.dist(mid[0], a)
            assert abs(math.dist(mid[0], b) - radius) < 1e-6, (kind, a, mid, b)
            mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
            k = radius / math.hypot(mx, my)
            points.insert(1, ("mid", (cx + mx * k, cy + my * k)))
        at = "".join(f"\t\t({name} {x:.6f} {y:.6f})\n" for name, (x, y) in points)
        out += (f"\t(fp_{kind}\n{at}\t\t(stroke\n\t\t\t(width 0.05)\n\t\t\t(type default)\n\t\t)\n"
                f'\t\t(layer "Edge.Cuts")\n\t\t(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, NAME + at)}")\n\t)\n')
    name = "PCBTypeC_14P_1mm_slots"
    text = text.replace('(footprint "PCBTypeC_14P"', f'(footprint "{name}"', 1).replace("\t(pad ", out + "\t(pad ", 1)
    with open(os.path.join(HERE, NAME + ".pretty", name + ".kicad_mod"), "w", encoding="utf-8") as f:
        f.write(text)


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
    usb_footprint()


if __name__ == "__main__":
    main()
