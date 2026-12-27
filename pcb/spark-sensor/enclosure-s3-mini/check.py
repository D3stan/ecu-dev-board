"""Check the exported enclosure by numbers. Needs no Fusion:

    uv run --with build123d python check.py

Reads the STEP (box + both boards + cables + screws, assembled) and the two STL files.
Every line is PASS or FAIL; the exit code is the number of failures.
"""
import collections
import os
import re
import struct
import sys

import numpy as np
from build123d import Axis, Box, Cylinder, Pos, import_step

HERE = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
STEM = os.path.join(HERE, "spark-s3-mini-enclosure")
fails = 0


def say(ok, what, got="", want=""):
    global fails
    fails += not ok
    print("%-4s  %-62s %-22s %s" % ("PASS" if ok else "FAIL", what, got, want and "(want %s)" % want))


def at_least(what, got, want):
    say(got >= want - 1e-3, what, "%.2f mm" % got, ">= %.2f" % want)


def between(what, got, lo, hi):
    say(lo - 1e-3 <= got <= hi + 1e-3, what, "%.2f mm" % got, "%.2f to %.2f" % (lo, hi))


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def rod(p, axis, d, a, b):
    """Cylinder along an axis from a to b; p = the two other coordinates, in x, y, z order."""
    rot = {"x": (0, 90, 0), "y": (90, 0, 0), "z": (0, 0, 0)}[axis]
    m = (a + b) / 2
    c = {"x": (m, *p), "y": (p[0], m, p[1]), "z": (*p, m)}[axis]
    return Pos(*c) * Cylinder(d / 2, b - a, rotation=rot)


def common(a, b):
    c = a & b
    if c is None:
        return 0.0
    return sum(s.volume for s in (c if isinstance(c, (list, tuple)) else [c]))


def thin_walls(tri, n=6000):
    """Thickness at n random points of the surface, straight in, where the far side is parallel."""
    tri = np.array(tri)
    e1, e2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    nor = np.cross(e1, e2)
    area = np.linalg.norm(nor, axis=1)
    keep = area > 1e-9
    tri, e1, e2, nor, area = tri[keep], e1[keep], e2[keep], nor[keep] / area[keep, None], area[keep]
    rnd = np.random.default_rng(1)
    f = rnd.choice(len(tri), n, p=area / area.sum())
    u, v = rnd.random(n), rnd.random(n)
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    p = tri[f, 0] + u[:, None] * e1[f] + v[:, None] * e2[f]
    out = []
    for o, d in zip(p, -nor[f]):  # ray against all triangles
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        ok = np.abs(det) > 1e-12
        inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
        s = o - tri[:, 0]
        a = (s * h).sum(1) * inv
        q = np.cross(s, e1)
        b = (q @ d) * inv
        t = (e2 * q).sum(1) * inv
        hit = ok & (a >= 0) & (b >= 0) & (a + b <= 1) & (t > 1e-3)
        if hit.any():
            k = np.flatnonzero(hit)[t[hit].argmin()]
            if nor[k] @ d > 0.95:
                out.append((t[k], *o))
    return out


def material(solid, p, d):
    """Lengths of solid material along a ray from p in direction d."""
    lo, hi = -5.0, 120.0
    end = {"x": (hi, 0.02, 0.02), "y": (0.02, hi, 0.02), "z": (0.02, 0.02, hi)}[d]
    c = [p[i] + (end[i] / 2 if end[i] == hi else 0) for i in range(3)]
    probe = Pos(*c) * Box(*end)
    cut = solid & probe
    parts = cut.solids() if cut is not None and hasattr(cut, "solids") else []
    k = "xyz".index(d)
    out = []
    for s in parts:
        b = s.bounding_box()
        out.append((round(tuple(b.min)[k], 2), round(tuple(b.max)[k], 2)))
    return sorted(out)


text = open(STEM + "-assembly.step").read().replace("\n", "")
names = re.findall(r"MANIFOLD_SOLID_BREP\s*\(\s*'([^']*)'", text)
tree = import_step(STEM + "-assembly.step")
solids = [s for c in tree.children for s in c.solids()]
assert len(names) == len(solids), (len(names), len(solids))
P = dict(zip(names, solids))
B = {n: s.bounding_box() for n, s in P.items()}
base, lid = P.pop("Base"), P.pop("Lid")
box = B["Base"].add(B["Lid"])
s3, usb, socket, led, ant = (B[k] for k in ("S3 MINI board", "USB-C plug", "USB-C socket", "RGB LED", "antenna"))
pcb, j1 = B["spark-sensor_PCB"], next(b for n, b in B.items() if n.startswith("TerminalBlock"))
wires = {k: B["wire " + k] for k in ("SPARK", "GND")}
W = B["Lid"].max.Y

print("Size")
say(True, "outer size, without the raised button pad", "%.1f x %.1f x %.1f" % (B["Lid"].size.X, W, B["Lid"].max.Z))
between("E2 height, 'about 28 mm'", B["Lid"].max.Z, 0, 28.6)

print("Collisions (volume in common, mm3)")
say(common(base, lid) < 0.01, "base / lid", "%.3f" % common(base, lid), "0")
SCREWS = {n for n in P if n.startswith("M3")}
worst = 0
for n, s in P.items():
    for part, solid in (("base", base), ("lid", lid)):
        v = common(solid, s)
        if n in SCREWS:  # cuts its thread in the pilot hole, and pierces the 0.2 mm layer
            continue
        worst = max(worst, v)
        if v > 1e-3:
            say(False, "%s / %s" % (part, n), "%.3f" % v, "0")
say(worst < 1e-3, "base and lid against %d bodies of boards, plug, Duponts, wires" % (len(P) - len(SCREWS)), "%.3f" % worst, "0")
pairs = [("USB-C plug", n) for n in P if n.startswith("button") or n == "RGB LED"] + \
        [(d, n) for d in P if d.startswith("Dupont") for n in P if n in SCREWS or n.startswith("S3 MINI")]
say(all(common(P[a], P[b]) < 1e-3 for a, b in pairs), "plug and Duponts against parts and screws", "", "0")

LOOSE = ("M3", "USB-C plug", "wire")
v = max(common(Pos(0, 0, h) * lid, s) for h in (0.3, 1, 2.5, 5, 9, 14) for s in [base] + [s for n, s in P.items() if not n.startswith(LOOSE)])
say(v < 0.01, "lid goes straight on: raised 0.3 to 14 mm, against base and boards", "%.3f" % v, "0")
v = max(common(base, Pos(0, 0, h) * s) for h in (0.3, 1, 2.5, 5, 9, 14) for n, s in P.items() if not n.startswith(LOOSE))
say(v < 0.01, "boards go straight in: raised 0.3 to 14 mm, against the base", "%.3f" % v, "0")

print("Clearances")
at_least("base / lid at the lip, sideways", material(lid, (0, 8, 16.0), "x")[-1][0] - material(base, (0, 8, 16.0), "x")[-1][1], 0.2)
at_least("spark-sensor board edge to base", min(pcb.min.X - 3.45, base.distance_to(P["wire GND"])), 0.2)
at_least("S3 MINI board to lid", lid.distance_to(P["S3 MINI board"]), 0.25)
at_least("USB plug body to box", min(base.distance_to(P["USB-C plug"]), lid.distance_to(P["USB-C plug"])), 0.3)
at_least("USB socket to lid", lid.distance_to(P["USB-C socket"]), 0.3)
at_least("0 button at rest to tongue", base.distance_to(P["button 0"]), 0.25)
at_least("RST button to box", min(base.distance_to(P["button RST"]), lid.distance_to(P["button RST"])), 0.5)
at_least("J1 to lid (guide block)", lid.distance_to(P[next(n for n in P if n.startswith("TerminalBlock"))]), 0.25)
for n in P:
    if n.startswith("Dupont"):
        at_least(n + " to box", min(base.distance_to(P[n]), lid.distance_to(P[n])), 0.25)
low = min(b.min.Z for n, b in B.items() if n.startswith("Dupont on S3"))
at_least("room for the wires under the S3 MINI Duponts", low - 1.6, 2.0)
at_least("room for the wires over the J2 Dupont", 26.5 - B["Dupont on J2"].max.Z, 2.5)

print("Held in place")
seat = Pos(0, 0, -0.05) * P["S3 MINI board"]
say(common(base, seat) / 0.05 > 60, "S3 MINI rests on the base, area", "%.0f mm2" % (common(base, seat) / 0.05), "> 60")
for n, d in (("-x", (-1, 0)), ("+x", (1, 0)), ("-y", (0, -1)), ("+y", (0, 1))):
    m = Pos(0.5 * d[0], 0.5 * d[1], 0) * P["S3 MINI board"]
    say(common(base, m) + common(lid, m) > 0.01, "S3 MINI cannot move 0.5 mm in " + n, "stopped")
corners = [(s3.min.X + 1.6, s3.min.Y + 0.6), (s3.min.X + 1.6, s3.max.Y - 0.6), (s3.min.X + 31.5, s3.min.Y + 6.3), (s3.min.X + 28.7, s3.max.Y - 5.6)]
gaps = []
for x, y in corners:
    above = [m for m in material(lid, (x, y, -1), "z") if m[0] > s3.max.Z]
    gaps.append(above[0][0] - s3.max.Z)
between("lid pads to S3 MINI, largest of 4 (foam tape goes here)", max(gaps), 0.2, 0.45)
seat = Pos(0, 0, -0.05) * P["spark-sensor_PCB"]
say(common(base, seat) / 0.05 > 60, "spark-sensor rests on the base, area", "%.0f mm2" % (common(base, seat) / 0.05), "> 60")
between("lid posts to spark-sensor top (KiCad draws the board 1.51 thick)", lid.distance_to(P["spark-sensor_PCB"]), 0, 0.15)

print("Walls and skins (thickness along a line)")
walls = {
    "floor": (material(base, (47, W / 2, -5), "z")[0], 1.6),
    "roof": (material(lid, (47, W / 2, -5), "z")[-1], 1.6),
    "roof over the USB plug": (material(lid, (box.max.X - 4.2, W / 2, -5), "z")[-1], 1.5),
    "side wall of base, below the lip": (material(base, (44, -5, 10), "y")[0], 1.6),
    "side wall of lid, above the lip": (material(lid, (44, -5, 20), "y")[0], 1.6),
    "lip": (material(base, (44, -5, 16), "y")[0], 1.6),
    "lid skin outside the lip": (material(lid, (44, -5, 16), "y")[0], 1.6),
    "button tongue": (material(base, (box.max.X - 9.0, W / 2, 12), "y")[-1], 1.6),
    "between the two J1 holes in the lid": ([m for m in material(lid, (pcb.min.X + 5.3, -5, 27.0), "y") if m[0] > 13][0], 1.6),
    "floor under the tie tunnel": (material(base, (pcb.min.X + 15, W / 2, -5), "z")[0], 1.6),
    "over the tie tunnel": (material(base, (pcb.min.X + 15, W / 2, -5), "z")[1], 1.6),
}
for n, ((a, b), want) in walls.items():
    at_least(n, b - a, want)
skin = material(lid, ((led.min.X + led.max.X) / 2, (led.min.Y + led.max.Y) / 2, -5), "z")[-1]
between("LED window skin", skin[1] - skin[0], 0.4, 0.8)

print("Openings against the part behind (a straight rod must pass)")
top = box.max.Z + 1
for k, w in wires.items():
    y, z = (w.min.Y + w.max.Y) / 2, (w.min.Z + w.max.Z) / 2
    free = max((d for d in (2.4, 2.8, 3.0, 3.2, 3.4) if common(lid, rod((pcb.min.X + 5.3, y), "z", d, j1.max.Z, top)) < 1e-4), default=0)
    at_least("screwdriver onto J1 %s, blade width" % k, free, 3.0)
    free = max((d for d in (2.0, 2.4, 2.8, 3.2, 3.4) if common(base, rod((y, z), "x", d, -1, j1.min.X)) < 1e-4), default=0)
    at_least("wire into J1 %s, diameter" % k, free, 2.8)
btn = B["button RST"]
free = max((d for d in (1.0, 1.4, 1.8, 1.95) if common(lid, rod(((btn.min.X + btn.max.X) / 2, s3.max.Z + 1), "y", d, -1, btn.min.Y)) < 1e-4), default=0)
at_least("pin onto RST, diameter", free, 1.8)
at_least("LED window over the LED, on each side", 2.2 - max(led.size.X, led.size.Y) / 2, 1.0)
say(socket.max.X - usb.min.X > 6, "USB plug seated in the socket", "%.2f mm" % (socket.max.X - usb.min.X), "> 6")
say(common(block(s3.max.X + 0.1, s3.max.X + 30, usb.min.Y - 0.3, usb.max.Y + 0.3, usb.min.Z - 0.3, usb.max.Z + 0.3), lid + base) < 1e-3,
    "USB plug body, 13.1 x 7.6 mm, slides in up to the socket", "", "free")

print("0 button")
b0 = B["button 0"]
pad = max(s.bounding_box().max.Y for s in base.solids())
between("tongue travel until the button clicks (gap + 0.3 mm)", base.distance_to(P["button 0"]) + 0.3, 0.4, pad - W)
tip = Pos(0, 0.02, 0) * (P["button 0"])
hit = Pos(0, -(base.distance_to(P["button 0"]) + 0.05), 0) * base & P["button 0"]
hb = hit.bounding_box()
at_least("pip covers the button tip, height in contact", hb.size.Z, 1.0)

print("Room for the hand-fitted parts")
d3 = B["D_SOD-123"]
r47 = block(d3.min.X - 3, d3.max.X + 3, d3.min.Y - 0.5, d3.max.Y + 0.5, d3.max.Z + 0.1, d3.max.Z + 4)
hits = [n for n in P if n not in SCREWS and common(P[n], r47) > 1e-3]
say(not hits and common(lid, r47) + common(base, r47) < 1e-3, "47 ohm axial resistor over D3, 9.8 x 2.6 x 3.9 mm", "free" if not hits else str(hits))
r1k = block(pcb.max.X + 0.2, s3.min.X - 2.1, 5, W - 5, 8, 14)
hits = [n for n in P if common(P[n], r1k) > 1e-3]
say(not hits and common(lid, r1k) + common(base, r1k) < 1e-3, "1 kohm in the wire, between the boards, %.1f x %.1f x 6 mm" % (r1k.bounding_box().size.X, W - 10),
    "free" if not hits else str(hits))

print("Distances")
at_least("antenna to the nearest metal of the box (M3 screws)", min(P["antenna"].distance_to(P[n]) for n in SCREWS), 10)
at_least("150 V (J1) to the S3 MINI", min(s.distance_to(P[next(n for n in P if n.startswith("TerminalBlock"))]) for n, s in P.items() if n.startswith("S3 MINI") or n.startswith("pins")), 25)
for n in sorted(SCREWS):
    b = B[n]
    x, y = (b.min.X + b.max.X) / 2, (b.min.Y + b.max.Y) / 2
    post = [m for m in material(lid, (x + 1.45, y, -5), "z")][0]
    between(n + " bites into the lid post", b.max.Z - post[0], 6, 10)
    pilot = [m for m in material(lid, (x, y, -5), "z")][0]
    at_least(n + " tip to the end of its hole", pilot[0] - b.max.Z, 0.5)

print("STL files")
for part in ("base", "lid"):
    d = open(STEM + "-%s.stl" % part, "rb").read()
    n = struct.unpack_from("<I", d, 80)[0]
    tri = [[tuple(struct.unpack_from("<3f", d, 84 + 50 * i + 12 + 12 * k)) for k in range(3)] for i in range(n)]
    edges = collections.Counter()
    vol = flat = over = 0.0
    zmin = min(v[2] for t in tri for v in t)
    worst_z = collections.Counter()
    for a, b, c in tri:
        for e in ((a, b), (b, c), (c, a)):
            edges[e] += 1
        u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
        x = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
        vol += sum(a[i] * x[i] for i in range(3)) / 6
        area = sum(k * k for k in x) ** 0.5 / 2
        if area and x[2] / (2 * area) < -0.72:  # faces down, more than 45 degrees over
            z = (a[2] + b[2] + c[2]) / 3
            if z < zmin + 0.01:
                flat += area
            else:
                over += area
                worst_z[round(z, 1)] += area
    open_edges = sum(1 for (a, b), k in edges.items() if k != 1 or edges[(b, a)] != 1)
    say(open_edges == 0, "%s: watertight, %d triangles, open edges" % (part, n), "%d" % open_edges, "0")
    say(abs(zmin) < 1e-3 and flat > 1500, "%s: lies flat on z = 0, area on the bed" % part, "%.0f mm2" % flat, "> 1500")
    solid = base if part == "base" else lid
    say(abs(vol - solid.volume) < 0.005 * solid.volume, "%s: same volume as the STEP" % part, "%.2f cm3" % (vol / 1000))
    led_x, led_y = (led.min.X + led.max.X) / 2, W - (led.min.Y + led.max.Y) / 2  # in print orientation
    skip = (lambda x, y, z: z < 3.5 and any((x - (B[k].min.X + B[k].max.X) / 2) ** 2 + (y - (B[k].min.Y + B[k].max.Y) / 2) ** 2 < 3.2 ** 2 for k in SCREWS)) \
        if part == "base" else (lambda x, y, z: z < 0.45 or (x - led_x) ** 2 + (y - led_y) ** 2 < 2.3 ** 2)
    thick = [w for w in thin_walls(tri) if not skip(*w[1:])]
    t = min(thick)  # (thickness, x, y, z)
    say(t[0] > 1.55, "%s: thinnest of %d random places (LED, letters, screw layer aside)" % (part, len(thick)), "%.2f mm" % t[0], "1.6, less 0.05 for the facets")
    print("      %s: bridges and ceilings by height (mm: mm2): %s" % (part, ", ".join("%.1f: %.0f" % (z, a) for z, a in sorted(worst_z.items()) if a > 1)))

print("\n%s" % ("ALL PASS" if not fails else "%d FAILED" % fails))
sys.exit(fails)
