"""Build "spark-sensor + S3 MINI enclosure" in Autodesk Fusion, fully parametric.

Run it inside Fusion (Utilities > Scripts and Add-Ins) with an EMPTY design open, or on this design
again: it clears the timeline and builds everything anew. It refuses any other document.
Put board.step (kicad-cli pcb export step --user-origin 100x122mm) next to it for the spark-sensor
board. The sizes are the user parameters in P: change them in Fusion (Modify > Change Parameters),
the model follows. Only the engraved letters keep their size.

Axes: x along the box (spark wire end = 0), y across, z up; origin = lower outer corner of the box.
S3 MINI coordinates (s3_*_u, s3_*_v): u along the board from the antenna edge, v across from the
RST edge, as in the maker's drawing dim_s3_mini_v1.0.0.pdf.
"""
import math
import os

import adsk.core
import adsk.fusion

NAME = "spark-sensor + S3 MINI enclosure"
HERE = globals().get("OUT_DIR") or os.path.dirname(os.path.abspath(globals().get("__file__", ".")))

P = [  # name, value or expression in mm, comment
    # printing
    ("layer", "0.2", "layer height: all heights are whole layers"),
    ("wall_min", "1.6", "thinnest wall: skin outside the lip, floor, tongue"),
    ("lip_t", "1.6", "lip on the base"),
    ("lip_gap", "0.25", "gap between lip and lid"),
    ("lip_h", "3", "height of the lip: room for the catch"),
    ("wall", "wall_min + lip_gap + lip_t", "side wall"),
    ("floor_t", "wall_min", "floor"),
    ("roof_t", "2", "roof of the lid"),
    ("clr", "0.3", "board to wall"),
    ("clamp_gap", "0.4", "lid pads to S3 MINI, filled with foam tape; fits boards from 1.0 to 1.6 mm"),
    ("r_out", "4.5", "outer corner radius, as the first box"),
    ("ch_top", "0.8", "chamfer on the lid; more would thin the roof over the USB opening"),
    ("ch_seam", "0.5", "groove at the seam"),
    ("ch_floor", "0.4", "chamfer under the base"),
    # spark-sensor board
    ("pcb_l", "38", "spark-sensor length"),
    ("pcb_w", "22", "spark-sensor width"),
    ("pcb_t", "1.6", "spark-sensor thickness"),
    ("hole_x", "31", "M3 holes, from the J1 edge"),
    ("hole_y1", "3.5", "M3 hole H2"),
    ("hole_y2", "18.5", "M3 hole H1"),
    ("j1_x", "5.3", "J1 screws, from the J1 edge"),
    ("j1_y", "11", "between the two J1 screws"),
    ("j1_pitch", "5.08", "J1 pitch"),
    ("j1_h", "13.8", "J1 height above the board"),
    ("j1_wire_z", "3.85", "J1 wire axis above the board"),
    # S3 MINI: from the maker's drawing
    ("s3_l", "34.3", "S3 MINI length (drawing)"),
    ("s3_w", "25.4", "S3 MINI width (drawing)"),
    ("s3_t", "1.2", "S3 MINI board thickness (ESTIMATE, measure)"),
    ("s3_btn_u", "30.64", "both buttons, from the antenna edge (drawing)"),
    ("s3_btn_out", "1.3", "0 button beyond the board edge (photos: 1.2 to 1.6, measure)"),
    ("s3_btn_z", "1", "button axis above the board (ESTIMATE, measure)"),
    ("s3_led_u", "32.39", "RGB LED (drawing)"),
    ("s3_led_v", "19.6", "RGB LED (drawing)"),
    ("s3_hole_u", "3.31", "2 mm holes (drawing)"),
    ("s3_hole_v", "2.5", "2 mm holes (drawing)"),
    ("s3_hole_pitch", "20.4", "2 mm holes (drawing)"),
    ("s3_pin_u", "7.7", "first pin (drawing)"),
    ("s3_usb_h", "3.26", "USB-C socket height (HRO TYPE-C-31-M-12, measure)"),
    ("usb_axis", "s3_usb_h / 2", "USB-C axis above the board"),
    # cables
    ("plug_w", "12.5", "USB-C plug body"),
    ("plug_h", "7", "USB-C plug body"),
    ("plug_clr", "0.4", "around the plug body"),
    ("dupont_l", "14", "Dupont housing"),
    ("hdr_h", "2.54", "header plastic"),
    # box
    ("gap_boards", "7", "between the two boards: wires, distance to the antenna"),
    ("box_h", "28.6", "outer height"),
    ("z_split", "14.6", "seam, top of the base"),
    ("seam_gap", "0.2", "seam stays open this much: the lid posts must touch the sensor board first and clamp it"),
    ("z_seam", "z_split + seam_gap", "seam, lower edge of the lid"),
    ("strap_w", "5.6", "cable tie tunnel: ties up to 4.8 mm"),
    ("strap_h", "2", "cable tie tunnel"),
    ("strap1_x", "x_pcb + 12 mm", "first tunnel"),
    ("strap2_x", "x_s3 + 27 mm + wall_min", "second tunnel: between the pins and the rounded corner"),
    ("box_l", "x_s3 + s3_l + clr + wall", "outer length"),
    ("box_w", "s3_w + 2 * (clr + wall)", "outer width"),
    ("x_pcb", "wall + clr", "spark-sensor"),
    ("y_pcb", "(box_w - pcb_w) / 2", "spark-sensor"),
    ("z_pcb", "strap_top + 0.2 mm", "spark-sensor, underside"),
    ("strap_top", "floor_t + strap_h + wall_min", "top of the tunnel blocks"),
    ("x_s3", "x_pcb + pcb_l + gap_boards", "S3 MINI"),
    ("y_s3", "wall + clr", "S3 MINI"),
    ("usb_top", "box_h - wall_min", "USB opening, top"),
    ("usb_bot", "usb_top - plug_h - 2 * plug_clr", "USB opening, bottom"),
    ("z_s3", "floor(((usb_top + usb_bot) / 2 - usb_axis - s3_t) / layer + 0.01) * layer", "S3 MINI, underside: plug in the middle of its opening, down to a whole layer"),
    ("z_s3top", "z_s3 + s3_t", "S3 MINI, top side"),
    ("z_usb", "z_s3top + usb_axis", "USB-C axis"),
    # screws, as the first box: M3 from below, through the board, into the lid posts
    ("cbore_d", "6.2", "screw head"),
    ("cbore_h", "3.2", "screw head"),
    ("bridge", "0.2", "one layer to print over, the screw goes through it"),
    ("m3_d", "3.5", "M3 through"),
    ("post_d", "6.4", "lid post"),
    ("pilot_d", "2.6", "M3 cuts its own thread"),
    ("pilot_h", "10", "pilot depth"),
    # 0 button: a tongue of the base wall
    ("tongue_w", "6", "tongue"),
    ("tongue_u", "27.6", "tongue, from the antenna edge: clear of the pins, or the wall behind it gets thin"),
    ("tongue_t", "wall_min", "tongue"),
    ("tongue_z0", "strap_top + 0.4 mm", "tongue root"),
    ("tongue_z1", "25.8", "tongue top"),
    ("tongue_slit", "0.6", "slits beside and above"),
    ("tongue_room", "0.8", "free space behind"),
    ("btn_gap", "0.3", "tongue to button at rest"),
    ("pip_h", "wall + clr - tongue_t - s3_btn_out - btn_gap", "pip on the tongue"),
    ("pad_h", "1.5", "raised pad to feel with gloves; flush with the wall = end of travel"),
    # catch at the USB end: two spring fingers in the end wall of the lid, beside the USB opening
    ("snap_w", "4.8", "finger, width"),
    ("snap_slit", "0.6", "slit beside the finger"),
    ("snap_d", "0.5", "ridge of the finger behind the lip = how far it bends to open"),
    ("snap_play", "0.2", "ridge to groove"),
    # small parts
    ("led_d", "4.4", "LED window"),
    ("led_skin", "0.6", "LED window: plastic left; 0.01 = open hole to fill"),
    ("rst_d", "2", "hole for a pin, reset"),
    ("peg_d", "1.8", "pegs in the 2 mm holes of the S3 MINI"),
    ("peg_h", "1", "pegs"),
    ("j1_hole", "j1_pitch - wall_min", "J1: lid holes and wire openings"),
    ("anc_ri", "3.7", "cable anchor: ring slot, inner radius"),
    ("anc_w", "1.6", "cable anchor: slot, for mini ties 2.5 x 1.1 mm"),
    ("anc_h", "2.8", "cable anchor: slot height"),
    ("anc_off", "1.9", "cable anchor: ring centre outside the box"),
    ("anc_z", "2.2", "cable anchor"),
    ("ledge_tie", "3.8", "ledge under the USB plug: tunnel for a tie up to 3.6 mm"),
    ("ledge_h", "2", "ledge: height of the tunnel"),
    ("ledge_l", "0.6 mm + ledge_tie + 1.8 mm", "ledge, beyond the end wall"),
    ("text_d", "0.4", "engraving"),
]

app = adsk.core.Application.get()
FO = adsk.fusion.FeatureOperations
NEW, JOIN, CUT = FO.NewBodyFeatureOperation, FO.JoinFeatureOperation, FO.CutFeatureOperation
VI = adsk.core.ValueInput
P3 = adsk.core.Point3D.create
design = None


def val(expr):
    return design.unitsManager.evaluateExpression(expr, "mm")  # cm


class Part:
    """One component with one body. Every sketch point is dimensioned from the origin."""

    def __init__(self, name):
        self.occ = design.rootComponent.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        self.comp = self.occ.component
        self.comp.name = name
        self.body = None

    def sketch(self, plane, name):
        c = self.comp
        s = c.sketches.add({"XY": c.xYConstructionPlane, "XZ": c.xZConstructionPlane, "YZ": c.yZConstructionPlane}[plane])
        s.name = name
        s.isComputeDeferred = True
        self.s, self.plane, self.fixed = s, plane, {}
        return s

    def at(self, u, v):
        """Model coordinates in the sketch plane -> sketch point."""
        a, b = val(u), val(v)
        return self.s.modelToSketchSpace({"XY": P3(a, b, 0), "XZ": P3(a, 0, b), "YZ": P3(0, a, b)}[self.plane])

    def fix(self, pt, u, v, which="uv"):
        """Tie a sketch point to the origin with two parametric dimensions."""
        s = self.s
        o = s.originPoint
        h = adsk.fusion.DimensionOrientations
        axis = s.modelToSketchSpace({"XY": P3(1, 0, 0), "XZ": P3(1, 0, 0), "YZ": P3(0, 1, 0)}[self.plane])
        u_is_x = abs(axis.x) > 0.5
        for key, expr in (("u", u), ("v", v)):
            if key not in which:
                continue
            horizontal = (key == "u") == u_is_x
            x = val(expr)
            twin = o if abs(x) < 1e-6 else self.fixed.get((key, expr))
            if twin:  # same expression as an earlier point: align, a second dimension would over-constrain
                (s.geometricConstraints.addVerticalPoints if horizontal else s.geometricConstraints.addHorizontalPoints)(twin, pt)
                continue
            self.fixed[(key, expr)] = pt
            d = s.sketchDimensions.addDistanceDimension(
                o, pt, h.HorizontalDimensionOrientation if horizontal else h.VerticalDimensionOrientation,
                P3(pt.geometry.x / 2 + 0.1, pt.geometry.y / 2 + 0.1, 0))
            d.parameter.expression = expr if x > 0 else "-1 * (" + expr + ")"

    def lines(self, pts):
        L = self.s.sketchCurves.sketchLines
        out = [L.addByTwoPoints(self.at(*pts[0]), self.at(*pts[1]))]
        for p in pts[2:]:
            out.append(L.addByTwoPoints(out[-1].endSketchPoint, self.at(*p)))
        out.append(L.addByTwoPoints(out[-1].endSketchPoint, out[0].startSketchPoint))
        return out

    def rect(self, u0, u1, v0, v1):
        a, b, c, d = self.lines([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        g = self.s.geometricConstraints
        for i, ln in enumerate((a, b, c, d)):
            flat = abs(ln.startSketchPoint.geometry.y - ln.endSketchPoint.geometry.y) < 1e-7
            (g.addHorizontal if flat else g.addVertical)(ln)
        self.fix(a.startSketchPoint, u0, v0)
        self.fix(c.startSketchPoint, u1, v1)

    def circle(self, u, v, d):
        c = self.s.sketchCurves.sketchCircles.addByCenterRadius(self.at(u, v), val(d) / 2)
        self.fix(c.centerSketchPoint, u, v)
        dim = self.s.sketchDimensions.addDiameterDimension(c, P3(c.geometry.center.x + val(d), c.geometry.center.y, 0))
        dim.parameter.expression = d

    def extrude(self, name, a0, a1, op, profiles=None):
        s = self.s
        s.isComputeDeferred = False
        col = adsk.core.ObjectCollection.create()
        for p in profiles or list(s.profiles):
            col.add(p)
        assert col.count, "no closed profile: " + name
        n = s.xDirection.crossProduct(s.yDirection)
        flip = (n.x + n.y + n.z) < 0
        e = self.comp.features.extrudeFeatures
        i = e.createInput(col, op)
        i.startExtent = adsk.fusion.OffsetStartDefinition.create(VI.createByString(("-1 * (%s)" if flip else "%s") % a0))
        i.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByString("(%s) - (%s)" % (a1, a0))),
                           adsk.fusion.ExtentDirections.NegativeExtentDirection if flip
                           else adsk.fusion.ExtentDirections.PositiveExtentDirection)
        if op != NEW:
            i.participantBodies = [self.body]
        f = e.add(i)
        f.name = name
        s.isVisible = False
        if op == NEW:
            self.body = f.bodies.item(0)
        return f

    # shapes: every argument is an expression in mm
    def box(self, name, x0, x1, y0, y1, z0, z1, op=JOIN):
        self.sketch("XY", name)
        self.rect(x0, x1, y0, y1)
        return self.extrude(name, z0, z1, op)

    def cyl(self, name, pts, d, z0, z1, op=JOIN):
        self.sketch("XY", name)
        for x, y in pts:
            self.circle(x, y, d)
        return self.extrude(name, z0, z1, op)

    def prism(self, name, plane, pts, a0, a1, op=JOIN):
        self.sketch(plane, name)
        for ln, (u, v) in zip(self.lines(pts), pts):
            self.fix(ln.startSketchPoint, u, v)
        return self.extrude(name, a0, a1, op)

    def ring_cut(self, name, x, y, z0):
        self.sketch("XY", name)
        self.circle(x, y, "2 * anc_ri")
        self.circle(x, y, "2 * (anc_ri + anc_w)")
        self.s.isComputeDeferred = False
        ring = [p for p in self.s.profiles if p.profileLoops.count == 2]
        return self.extrude(name, z0, z0 + " + anc_h", CUT, ring)

    def corners(self, name, inset, r, z0, z1):
        """Round the four vertical edges of a rectangle that lies `inset` inside the box."""
        i, l, w, a, b = val(inset), val("box_l"), val("box_w"), val(z0), val(z1)
        col = adsk.core.ObjectCollection.create()
        for e in self.body.edges:
            p, q = e.startVertex.geometry if e.startVertex else None, e.endVertex.geometry if e.endVertex else None
            if not p or not q or abs(p.x - q.x) + abs(p.y - q.y) > 1e-5 or abs(p.z - q.z) < 1e-5:
                continue
            if min(abs(p.x - i), abs(p.x - l + i)) < 1e-5 and min(abs(p.y - i), abs(p.y - w + i)) < 1e-5 \
                    and min(p.z, q.z) > a - 1e-5 and max(p.z, q.z) < b + 1e-5:
                col.add(e)
        assert col.count == 4, (name, col.count)
        f = self.comp.features.filletFeatures
        inp = f.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(col, VI.createByString(r), False)
        f.add(inp).name = name

    def rim_chamfer(self, name, z, size, inset="0 mm"):
        """Chamfer all edges at height z, except those nearer than `inset` to the outside."""
        i = val(inset) - 1e-5
        col = adsk.core.ObjectCollection.create()
        for e in self.body.edges:
            bb = e.boundingBox
            if abs(bb.minPoint.z - val(z)) < 1e-5 and abs(bb.maxPoint.z - val(z)) < 1e-5 \
                    and min(bb.minPoint.x, bb.minPoint.y, val("box_l") - bb.maxPoint.x, val("box_w") - bb.maxPoint.y) > i:
                col.add(e)
        c = self.comp.features.chamferFeatures
        inp = c.createInput2()
        inp.chamferEdgeSets.addEqualDistanceChamferEdgeSet(col, VI.createByString(size), False)
        c.add(inp).name = name

    def fillet_at(self, name, x, y, z, r):
        """Fillet the edge whose middle is nearest to a point."""
        t = P3(val(x), val(y), val(z))

        def mid(e):
            _, a, b = e.evaluator.getParameterExtents()
            return e.evaluator.getPointAtParameter((a + b) / 2)[1]
        e = min(self.body.edges, key=lambda e: mid(e).distanceTo(t))
        assert mid(e).distanceTo(t) < 0.05, (name, mid(e).distanceTo(t))
        col = adsk.core.ObjectCollection.create()
        col.add(e)
        f = self.comp.features.filletFeatures
        inp = f.createInput()
        inp.edgeSetInputs.addConstantRadiusEdgeSet(col, VI.createByString(r), False)
        f.add(inp).name = name

    def text(self, name, items, z0, z1, island=2.0):
        """Engrave text: (string, centre x, centre y, height, rotation in degrees), each along a dimensioned line.
        Islands inside the letters under `island` mm2 are removed."""
        s = self.sketch("XY", name)
        for t, x, y, h, rot in items:
            half = "%f mm" % (len(t) * h * 0.55 + 2)
            up = h * 0.36  # the line is the foot of the letters
            if rot == 0:
                a, b = ("%s - %s" % (x, half), "%s - %f mm" % (y, up)), ("%s + %s" % (x, half), "%s - %f mm" % (y, up))
            else:  # reads from the USB end side, upwards
                a, b = ("%s + %f mm" % (x, up), "%s - %s" % (y, half)), ("%s + %f mm" % (x, up), "%s + %s" % (y, half))
            ln = s.sketchCurves.sketchLines.addByTwoPoints(self.at(*a), self.at(*b))
            ln.isConstruction = True
            self.fix(ln.startSketchPoint, *a)
            self.fix(ln.endSketchPoint, *b)
            i = s.sketchTexts.createInput2(t, h / 10)
            i.fontName = "Arial Black"
            i.setAsAlongPath(ln, True, adsk.core.HorizontalAlignments.CenterHorizontalAlignment, 0)
            s.sketchTexts.add(i)
        s.isComputeDeferred = False
        self.extrude(name, z0, z1, CUT, list(s.sketchTexts))
        # the inside of A, R, P, D, B would be a crumb of plastic alone on the print bed: cut it away
        col = adsk.core.ObjectCollection.create()
        for f in self.body.faces:
            bb = f.boundingBox
            if abs(bb.minPoint.z - val("box_h")) < 1e-5 and f.area < island / 100:
                col.add(f)
        e = self.comp.features.extrudeFeatures
        i = e.createInput(col, CUT)
        i.setOneSideExtent(adsk.fusion.DistanceExtentDefinition.create(VI.createByString("text_d")),
                           adsk.fusion.ExtentDirections.NegativeExtentDirection)
        i.participantBodies = [self.body]
        e.add(i).name = name + ", crumbs"
        print(name, "crumbs cut away:", col.count, ["%.2f mm2" % (100 * f.area) for f in self.body.faces
              if abs(f.boundingBox.minPoint.z - val("box_h")) < 1e-5 and f.area < 0.1], "left")


def build_base():
    b = Part("Base")
    b.box("base block", "0 mm", "box_l", "0 mm", "box_w", "0 mm", "z_split", NEW)
    b.body.name = "Base"
    b.corners("outer corners", "0 mm", "r_out", "0 mm", "z_split")
    b.rim_chamfer("floor chamfer", "0 mm", "ch_floor")
    b.rim_chamfer("seam chamfer", "z_split", "ch_seam")
    i = "wall_min + lip_gap"
    b.box("lip", i, "box_l - (%s)" % i, i, "box_w - (%s)" % i, "z_split", "z_split + lip_h")
    b.corners("lip corners", i, "r_out - (%s)" % i, "z_split", "z_split + lip_h")
    b.box("inside", "wall", "box_l - wall", "wall", "box_w - wall", "floor_t", "z_split + lip_h", CUT)
    b.corners("inside corners", "wall", "r_out - wall", "floor_t", "z_split + lip_h")

    side = ("wall - 0.5 mm", "box_w - wall + 0.5 mm")
    foot = "floor_t - 0.2 mm"
    b.box("shelf under J1", "wall - 0.5 mm", "x_pcb + 3 mm", *side, foot, "z_pcb")
    b.box("tie tunnel block 1", "strap1_x - wall_min", "strap1_x + strap_w + wall_min", *side, foot, "strap_top")
    b.box("tie tunnel block 2", "strap2_x - wall_min", "box_l - wall + 0.5 mm", *side, foot, "strap_top")

    # S3 MINI: four columns under the corners, free of the pin rows; a fence on the antenna side
    v0, v1 = "y_s3", "y_s3 + s3_w"
    lip_top = "z_split + lip_h"
    b.box("S3 column RST antenna", "x_s3 - 1.85 mm", "x_s3 + 5.9 mm", v0, v0 + " + 5 mm", foot, "z_s3")
    b.box("S3 column 0 antenna", "x_s3 - 1.85 mm", "x_s3 + 5.9 mm", v1 + " - 5 mm", v1, foot, "z_s3")
    b.box("S3 column RST usb", "x_s3 + 27.4 mm", "x_s3 + s3_l - 0.5 mm", v0, v0 + " + 7 mm", foot, "z_s3")
    b.box("S3 column 0 usb", "x_s3 + 27.4 mm", "x_s3 + s3_l - 0.5 mm", v1 + " - 7 mm", v1, foot, "z_s3")
    for n, y0, y1 in (("RST", v0 + " - 0.1 mm", v0 + " + 3.7 mm"), ("0", v1 + " - 1.8 mm", v1 + " + 0.1 mm")):
        b.box("relief under button " + n, "x_s3 + 29 mm", "x_s3 + s3_l - 0.4 mm", y0, y1, "z_s3 - 0.8 mm", "z_s3 + 0.1 mm", CUT)
    for n, x0, x1 in (("antenna", "x_s3 - 1.85 mm", "x_s3 + 5.9 mm"), ("usb", "x_s3 + 27 mm", "box_l - wall + 0.5 mm")):
        b.box("column to RST wall " + n, x0, x1, "wall - 0.5 mm", v0 + " + 1 mm", foot, lip_top)
        b.box("column to 0 wall " + n, x0, x1, v1 + " - 1 mm", "box_w - wall + 0.5 mm", foot, lip_top)
    b.box("column to end wall RST", "x_s3 + s3_l - 1 mm", "box_l - wall + 0.5 mm", "wall - 0.5 mm", v0 + " + 7 mm", foot, lip_top)
    b.box("column to end wall 0", "x_s3 + s3_l - 1 mm", "box_l - wall + 0.5 mm", v1 + " - 7 mm", "box_w - wall + 0.5 mm", foot, lip_top)
    b.box("S3 fence RST", "x_s3 - 0.25 mm - wall_min", "x_s3 - 0.25 mm", v0, v0 + " + 8 mm", foot, "z_s3top")
    b.box("S3 fence 0", "x_s3 - 0.25 mm - wall_min", "x_s3 - 0.25 mm", v1 + " - 8 mm", v1, foot, "z_s3top")
    b.cyl("S3 pegs", [("x_s3 + s3_hole_u", "y_s3 + s3_hole_v"), ("x_s3 + s3_hole_u", "y_s3 + s3_hole_v + s3_hole_pitch")],
          "peg_d", "z_s3 - 0.5 mm", "z_s3 + peg_h")

    # screws
    m3 = [("x_pcb + hole_x", "y_pcb + hole_y1"), ("x_pcb + hole_x", "y_pcb + hole_y2")]
    b.cyl("screw bosses", m3, "cbore_d + 2 * wall_min", foot, "z_pcb - 0.6 mm")
    b.cyl("screw bosses top", m3, "7 mm", "z_pcb - 1 mm", "z_pcb")
    b.cyl("screw heads", m3, "cbore_d", "0 mm", "cbore_h", CUT)
    b.cyl("screw holes", m3, "m3_d", "cbore_h + bridge", "z_pcb", CUT)

    # tunnels for cable ties, anchors for the two cables, wires of J1
    for n, x in (("1", "strap1_x"), ("2", "strap2_x")):
        b.box("tie tunnel " + n, x, x + " + strap_w", "-1 mm", "box_w + 1 mm", "floor_t", "floor_t + strap_h", CUT)
    b.ring_cut("spark wire anchor", "-1 * anc_off", "y_pcb + j1_y", "anc_z")
    zw = "(z_pcb + pcb_t + j1_wire_z %s j1_hole / 2) / layer"
    for n, s in (("GND", "-"), ("SPARK", "+")):
        y = "y_pcb + j1_y %s j1_pitch / 2" % s
        b.box("wire opening " + n, "-1 mm", "wall + 0.1 mm", y + " - j1_hole / 2", y + " + j1_hole / 2",
              "floor(%s) * layer" % zw % "-", "ceil(%s) * layer" % zw % "+", CUT)

    # 0 button: a tongue of the side wall, free on three sides, printed upright
    x0, x1 = "x_s3 + tongue_u", "x_s3 + tongue_u + tongue_w"
    yi = "box_w - tongue_t"
    b.box("tongue room", x0 + " - tongue_slit", x1 + " + tongue_slit", yi + " - tongue_room", "box_w + 1 mm", "tongue_z0", lip_top, CUT)
    b.box("tongue", x0, x1, yi, "box_w", "tongue_z0 - 0.5 mm", "tongue_z1")
    b.fillet_at("tongue root", "%s + tongue_w / 2" % x0, yi, "tongue_z0", "tongue_room - 0.1 mm")
    zc = "z_s3top + s3_btn_z"
    b.prism("tongue pip", "YZ", [(yi + " + 0.5 mm", zc + " - 1.6 mm"), (yi, zc + " - 1.6 mm"), (yi + " - pip_h", zc + " - 1.6 mm + pip_h"),
                                 (yi + " - pip_h", zc + " + 1.6 mm - pip_h"), (yi, zc + " + 1.6 mm"), (yi + " + 0.5 mm", zc + " + 1.6 mm")],
            "x_s3 + s3_btn_u - 1.25 mm", "x_s3 + s3_btn_u + 1.25 mm")
    b.prism("tongue pad", "YZ", [("box_w - 0.5 mm", "tongue_z1 - 7.6 mm"), ("box_w", "tongue_z1 - 7.6 mm"),
                                 ("box_w + pad_h", "tongue_z1 - 7.6 mm + pad_h"), ("box_w + pad_h", "tongue_z1 - 0.4 mm - pad_h"),
                                 ("box_w", "tongue_z1 - 0.4 mm"), ("box_w - 0.5 mm", "tongue_z1 - 0.4 mm")],
            x0 + " + 0.5 mm", x1 + " - 0.5 mm")

    # closes the USB notch of the lid from below, so that the lid prints without a wide bridge
    y0, y1 = "box_w / 2 - plug_w / 2 - plug_clr", "box_w / 2 + plug_w / 2 + plug_clr"  # USB opening
    t0, t1 = y0 + " + lip_gap", y1 + " - lip_gap"
    b.box("USB tab", "box_l - wall", "box_l", t0, t1, "z_split - ch_seam", "usb_bot")

    # ledge under the USB plug: a cable tie goes through it and around the plug
    low = "usb_bot - ledge_h - 2 * wall_min"
    b.prism("USB ledge", "XZ", [("box_l - 0.5 mm", "usb_bot"), ("box_l + ledge_l", "usb_bot"), ("box_l + ledge_l", low),
                                ("box_l", low + " - ledge_l"), ("box_l - 0.5 mm", low + " - ledge_l")], t0, t1)
    b.box("USB ledge tie", "box_l + 0.6 mm", "box_l + 0.6 mm + ledge_tie", t0 + " - 1 mm", t1 + " + 1 mm",
          "usb_bot - wall_min - ledge_h", "usb_bot - wall_min", CUT)
    for n, y in (("RST", t0), ("0", t1)):
        b.fillet_at("USB ledge corner " + n, "box_l + ledge_l", y, "(usb_bot + %s) / 2" % low, "1 mm")

    # behind the two fingers of the lid: a fence that stops the S3 MINI, and a groove in the lip for their ridges
    face = "box_l - wall_min - lip_gap"
    d = "snap_d + snap_play"
    zg = "z_seam + lip_gap + 2 * snap_d + 0.2 mm + snap_play"  # roof of the groove at the face of the lip, 45 degrees
    for n, a0, a1, g0, g1 in (("RST", y0 + " - snap_w - snap_slit - 0.1 mm", y0, y0 + " - snap_w - 0.4 mm", y0 + " + 0.2 mm"),
                              ("0", y1, y1 + " + snap_w + snap_slit + 0.1 mm", y1 + " - 0.2 mm", y1 + " + snap_w + 0.4 mm")):
        b.box("S3 fence usb " + n, "box_l - wall", face, a0, a1, lip_top, "z_s3top")
        b.prism("catch groove " + n, "XZ", [(face + " + 0.1 mm", "z_split"), (face + " + 0.1 mm", zg + " + 0.1 mm"),
                                            (face + " - (%s)" % d, "%s - (%s)" % (zg, d)), (face + " - (%s)" % d, "z_split")], g0, g1, CUT)
    return b


def build_lid():
    l = Part("Lid")
    l.box("lid block", "0 mm", "box_l", "0 mm", "box_w", "z_seam", "box_h", NEW)
    l.body.name = "Lid"
    l.corners("outer corners", "0 mm", "r_out", "z_seam", "box_h")
    l.rim_chamfer("top chamfer", "box_h", "ch_top")
    l.rim_chamfer("seam chamfer", "z_seam", "ch_seam")
    i = "wall_min"
    l.box("room for the lip", i, "box_l - " + i, i, "box_w - " + i, "z_seam", "z_split + lip_h + 0.2 mm", CUT)
    l.corners("lip room corners", i, "r_out - " + i, "z_seam", "z_split + lip_h + 0.2 mm")
    top = "z_split + lip_h + 0.2 mm"
    l.box("inside", "wall", "box_l - wall", "wall", "box_w - wall", top, "box_h - roof_t", CUT)
    l.corners("inside corners", "wall", "r_out - wall", top, "box_h - roof_t")
    l.rim_chamfer("lead-in for the S3 MINI", top, "0.8 mm", "wall")

    roof = "box_h - roof_t + 0.5 mm"
    m3 = [("x_pcb + hole_x", "y_pcb + hole_y1"), ("x_pcb + hole_x", "y_pcb + hole_y2")]
    l.cyl("posts", m3, "post_d", "z_pcb + pcb_t", roof)
    l.cyl("screw pilots", m3, "pilot_d", "z_pcb + pcb_t", "z_pcb + pcb_t + pilot_h", CUT)

    # guide for the screwdriver: also keeps J1 down and fingers away
    j = [("x_pcb + j1_x", "y_pcb + j1_y - j1_pitch / 2"), ("x_pcb + j1_x", "y_pcb + j1_y + j1_pitch / 2")]
    r = "(j1_hole / 2 + wall_min)"
    l.box("J1 guide", "x_pcb + j1_x - " + r, "x_pcb + j1_x + " + r, "y_pcb + j1_y - j1_pitch / 2 - " + r,
          "y_pcb + j1_y + j1_pitch / 2 + " + r, "z_pcb + pcb_t + j1_h + 0.4 mm", roof)
    l.cyl("J1 screw holes", j, "j1_hole", "z_pcb + pcb_t + j1_h", "box_h + 1 mm", CUT)

    # pads that hold the S3 MINI down, beside the antenna and between the parts
    z = "z_s3top + clamp_gap"
    a, b_ = "y_s3", "y_s3 + s3_w"
    l.box("pad RST antenna", "x_s3 + 0.6 mm", "x_s3 + 5.6 mm", a + " - 0.8 mm", a + " + 4.6 mm", z, roof)
    l.box("pad 0 antenna", "x_s3 + 0.6 mm", "x_s3 + 5.6 mm", b_ + " - 4.6 mm", b_ + " + 0.8 mm", z, roof)
    l.box("pad RST usb", "x_s3 + 29.5 mm", "x_s3 + 33.5 mm", a + " + 5.3 mm", a + " + 7.4 mm", z, roof)
    l.box("pad 0 usb", "x_s3 + 27.4 mm", "x_s3 + 30 mm", a + " + 17.9 mm", a + " + 21.6 mm", z, roof)

    y0, y1 = "box_w / 2 - plug_w / 2 - plug_clr", "box_w / 2 + plug_w / 2 + plug_clr"
    l.box("USB notch", "box_l - wall - clr - 0.5 mm", "box_l + 1 mm", y0, y1, "z_split - 1 mm", "usb_top", CUT)

    # catch: a finger on each side of the USB notch, thin from the roof down, with a ridge that sits under the lip
    skin, zr = "box_l - wall_min", "box_h - roof_t"
    h = "lip_gap + snap_d"
    for n, s, y in (("RST", "-", y0), ("0", "+", y1)):
        def out(e, s=s, y=y):
            return "%s %s (%s)" % (y, s, e)
        pair = lambda a, b, s=s: (a, b) if s == "-" else (b, a)
        l.box("catch room " + n, "box_l - wall - 0.1 mm", skin, *pair(out("snap_w + snap_slit + 0.4 mm"), y), "z_split - 1 mm", zr, CUT)
        l.box("catch slit " + n, skin + " - 0.1 mm", "box_l + 1 mm", *pair(out("snap_w + snap_slit"), out("snap_w")), "z_split - 1 mm", zr, CUT)
        l.prism("catch ridge " + n, "XZ", [(skin + " + 0.4 mm", "z_seam"), (skin, "z_seam"), (skin + " - (%s)" % h, "z_seam + " + h),
                                           (skin + " - (%s)" % h, "z_seam + %s + 0.2 mm" % h), (skin, "z_seam + 2 * (%s) + 0.2 mm" % h),
                                           (skin + " + 0.4 mm", "z_seam + 2 * (%s) + 0.2 mm" % h)], *pair(out("snap_w"), out("0 mm")))
        l.fillet_at("catch root " + n, skin, out("snap_w / 2"), zr, "0.8 mm")
    l.box("tongue notch", "x_s3 + tongue_u - tongue_slit", "x_s3 + tongue_u + tongue_w + tongue_slit", "box_w - wall - 0.1 mm",
          "box_w + 1 mm", "z_split - 1 mm", "tongue_z1 + tongue_slit", CUT)
    l.sketch("XZ", "reset pin hole")
    l.circle("x_s3 + s3_btn_u", "z_s3top + s3_btn_z", "rst_d")
    l.extrude("reset pin hole", "0 mm", "wall + 0.1 mm", CUT)
    l.cyl("LED window", [("x_s3 + s3_led_u", "y_s3 + s3_led_v")], "led_d", "box_h - roof_t - 0.1 mm", "box_h - led_skin", CUT)

    z0, z1 = "box_h - text_d", "box_h + 0.1 mm"
    l.text("labels", [("SPARK", "x_pcb + j1_x + 3 mm", "y_pcb + j1_y + 7.4 mm", 3.0, 0),
                      ("GND", "x_pcb + j1_x + 1 mm", "y_pcb + j1_y - 7.4 mm", 3.0, 0),
                      ("USB", "x_s3 + s3_l - 3.2 mm", "box_w / 2", 3.0, 90),
                      ("0", "x_s3 + tongue_u + tongue_w / 2", "box_w - 4.2 mm", 5.0, 0),
                      ("RST", "x_s3 + s3_btn_u - 1.5 mm", "3.6 mm", 3.0, 0)], z0, z1)
    bx, by = "x_pcb + 15 mm", "y_pcb + j1_y"
    bolt = [(1.5, 4.2), (-2.1, -0.6), (-0.2, -0.6), (-1.5, -4.2), (2.1, 0.6), (0.2, 0.6)]
    l.prism("150 V sign", "XY", [("%s + %f mm" % (bx, x), "%s + %f mm" % (by, y)) for x, y in bolt], z0, z1, CUT)
    return l


def ref_s3():
    s = Part("S3 MINI (reference, not printed)")
    u, v = "x_s3 + %s mm", "y_s3 + %s mm"
    s.prism("board", "XY", [("x_s3", "y_s3"), (u % 26.59, "y_s3"), (u % 27.49, v % 1.91), ("x_s3 + s3_l", v % 1.91),
                            ("x_s3 + s3_l", "y_s3 + s3_w"), ("x_s3", "y_s3 + s3_w")], "z_s3", "z_s3top", NEW)
    s.body.name = "S3 MINI board"
    for n, x, y, r in (("r4 a", "x_s3", "y_s3", "4 mm"), ("r4 b", "x_s3", "y_s3 + s3_w", "4 mm"),
                       ("r1 a", "x_s3 + s3_l", v % 1.91, "1 mm"), ("r1 b", "x_s3 + s3_l", "y_s3 + s3_w", "1 mm")):
        s.fillet_at(n, x, y, "z_s3 + s3_t / 2", r)
    s.cyl("2 mm holes", [("x_s3 + s3_hole_u", "y_s3 + s3_hole_v"), ("x_s3 + s3_hole_u", "y_s3 + s3_hole_v + s3_hole_pitch")],
          "2 mm", "z_s3 - 1 mm", "z_s3top + 1 mm", CUT)

    def part(name, u0, u1, v0, v1, z0, z1):
        s.box(name, u % u0, u % u1, v % v0, v % v1, z0, z1, NEW)
        s.body.name = name
        return s.body
    part("USB-C socket", 26.87, 34.22, 8.23, 17.17, "z_s3top", "z_s3top + s3_usb_h")
    s.box("socket mouth", u % 27.6, u % 35, v % 8.5, v % 16.9, "z_s3top + usb_axis - 1.3 mm", "z_s3top + usb_axis + 1.3 mm", CUT)
    for n, a, b, c, d in (("RST", 1.91, 4.2, 0.5, 1.91), ("0", 23.1, 25.4, 25.4, None)):
        part("button %s" % n, 28.29, 32.99, a, b, "z_s3top", "z_s3top + 2 mm")
        s.box("actuator " + n, u % 29.64, u % 31.64, v % c, v % d if d else "y_s3 + s3_w + s3_btn_out",
              "z_s3top + s3_btn_z - 0.6 mm", "z_s3top + s3_btn_z + 0.6 mm")
    part("RGB LED", 31.4, 33.4, 18.7, 20.5, "z_s3top", "z_s3top + 0.85 mm")
    part("ESP32-S3", 11, 18, 7.1, 14.1, "z_s3top", "z_s3top + 0.9 mm")
    part("antenna", 0.4, 4.9, 5, 19.5, "z_s3top", "z_s3top + 0.05 mm")
    for n, a in (("RST side", 0.0), ("0 side", 20.32)):  # two rows of eight pins on each side
        part("pins " + n, 6.43, 26.75, a, a + 5.08, "z_s3 - hdr_h", "z_s3")
        f = s.box("pin " + n, u % 7.38, u % 8.02, v % (a + 0.95), v % (a + 1.59), "z_s3 - hdr_h - 6 mm", "z_s3top + 1.5 mm")
        col = adsk.core.ObjectCollection.create()
        col.add(f)
        pf = s.comp.features.rectangularPatternFeatures
        i = pf.createInput(col, s.comp.xConstructionAxis, VI.createByReal(8), VI.createByString("2.54 mm"),
                           adsk.fusion.PatternDistanceType.SpacingPatternDistanceType)
        i.setDirectionTwo(s.comp.yConstructionAxis, VI.createByReal(2), VI.createByString("2.54 mm"))
        pf.add(i).name = "pins " + n
    return s


def ref_cables():
    c = Part("Cables and screws (reference, not printed)")

    def new(name):
        c.body.name = name
    yc = "y_s3 + s3_w / 2"
    c.box("USB plug", "x_s3 + s3_l + 0.1 mm", "x_s3 + s3_l + 22 mm", yc + " - plug_w / 2", yc + " + plug_w / 2",
          "z_usb - plug_h / 2", "z_usb + plug_h / 2", NEW)
    c.box("USB plug metal", "x_s3 + s3_l - 6.4 mm", "x_s3 + s3_l + 0.2 mm", yc + " - 4.12 mm", yc + " + 4.12 mm",
          "z_usb - 1.2 mm", "z_usb + 1.2 mm")
    new("USB-C plug")
    c.box("Dupont J2", "x_pcb + 34.83 mm", "x_pcb + 37.37 mm", "y_pcb + 5.92 mm", "y_pcb + 16.08 mm",
          "z_pcb + pcb_t + hdr_h", "z_pcb + pcb_t + hdr_h + dupont_l", NEW)
    new("Dupont on J2")
    for n, a in (("RST side", 0.0), ("0 side", 20.32)):
        c.box("Dupont S3 " + n, "x_s3 + 6.43 mm", "x_s3 + 26.75 mm", "y_s3 + %f mm" % a, "y_s3 + %f mm" % (a + 5.08),
              "z_s3 - hdr_h - dupont_l", "z_s3 - hdr_h", NEW)
        new("Dupont on S3 MINI, " + n)
    for n, y in (("H2", "hole_y1"), ("H1", "hole_y2")):
        p = [("x_pcb + hole_x", "y_pcb + " + y)]
        c.cyl("M3x12 head " + n, p, "5.5 mm", "cbore_h - 3 mm", "cbore_h", NEW)
        c.cyl("M3x12 " + n, p, "3 mm", "cbore_h", "cbore_h + 12 mm")
        new("M3x12 " + n)
    for n, s in (("GND", "-"), ("SPARK", "+")):
        c.sketch("YZ", "wire " + n)
        c.circle("y_pcb + j1_y %s j1_pitch / 2" % s, "z_pcb + pcb_t + j1_wire_z", "2.4 mm")
        c.extrude("wire " + n, "-14 mm", "x_pcb + 4 mm", NEW)
        new("wire " + n)
    return c


def ref_board(step):
    """The KiCad board: its bodies copied into one component and moved by the parameters.
    (A joint on the imported occurrence moves only the parent frame and leaves the parts behind.)"""
    root = design.rootComponent
    opt = app.importManager.createSTEPImportOptions(step)
    opt.isViewFit = False
    app.importManager.importToTarget(opt, root)
    src = root.occurrences.item(root.occurrences.count - 1)

    def bodies(o):
        out = list(o.bRepBodies)
        for c in o.childOccurrences:
            out += bodies(c)
        return out
    r = Part("spark-sensor (reference, not printed)")
    col = adsk.core.ObjectCollection.create()
    for b in bodies(src):
        f = r.comp.features.copyPasteBodies.add(b)
        c = f.bodies.item(0)
        c.name = b.parentComponent.name
        col.add(c)
    mv = r.comp.features.moveFeatures
    i = mv.createInput2(col)
    i.defineAsTranslateXYZ(*[VI.createByString(e) for e in ("x_pcb", "y_pcb", "z_pcb")], True)
    mv.add(i).name = "spark-sensor on its shelf"
    root.features.removeFeatures.add(src)
    return r


def colour(part_bodies):
    lib = app.materialLibraries.itemByName("Fusion Appearance Library")
    src = lib.appearances.itemByName("Plastic - Matte (Black)") if lib else None
    if not src:
        return
    for name, rgb, bodies in part_bodies:
        ap = design.appearances.itemByName(name) or design.appearances.addByCopy(src, name)
        col = [p for p in ap.appearanceProperties if p.objectType.endswith("ColorProperty")]
        if col:
            col[0].value = adsk.core.Color.create(*rgb, 255)
        for b in bodies:
            b.appearance = ap


def run(context):
    global design
    doc = app.activeDocument
    design = adsk.fusion.Design.cast(doc.products.itemByProductType("DesignProductType"))
    empty = design and design.timeline.count == 0 and design.rootComponent.occurrences.count == 0 and not doc.isSaved
    mine = design and design.attributes.itemByName("enclosure-s3-mini", "owner")
    assert empty or (mine and (NAME in doc.name or not doc.isSaved)), "open an empty design first; this one is " + doc.name
    design.attributes.add("enclosure-s3-mini", "owner", NAME)
    if design.designIntent == adsk.fusion.DesignIntentTypes.PartDesignIntentType:
        design.designIntent = adsk.fusion.DesignIntentTypes.HybridDesignIntentType  # several components in one file
    if design.timeline.count:
        design.timeline.moveToBeginning()
        design.timeline.deleteAllAfterMarker()
    ups = design.userParameters
    for p in list(ups):  # a run on the same design: no old formula may stay in the way of a new one
        p.expression = "1 mm"
    for p in list(ups):
        if p.name not in [q[0] for q in P]:
            p.deleteMe()  # left over from an older version of this script
    for n, e, c in P:
        if not ups.itemByName(n):
            ups.add(n, VI.createByString("1 mm"), "mm", c)
    for n, e, c in P:
        ups.itemByName(n).expression = e + " mm" if e.replace(".", "").isdigit() else e
        ups.itemByName(n).comment = c

    base = build_base()
    lid = build_lid()
    s3 = ref_s3()
    cab = ref_cables()
    step = os.path.join(HERE, "board.step")
    if os.path.exists(step):
        ref_board(step)
    colour([("box base", (150, 154, 162), [base.body]), ("box lid", (92, 98, 110), [lid.body]),
            ("ref board violet", (92, 48, 140), [s3.comp.bRepBodies.itemByName("S3 MINI board")]),
            ("ref metal", (190, 192, 196), [b for b in s3.comp.bRepBodies if "socket" in b.name or "button" in b.name] +
             [b for b in cab.comp.bRepBodies if "M3" in b.name]),
            ("ref gold", (214, 170, 60), [b for b in s3.comp.bRepBodies if "antenna" in b.name]),
            ("ref cable", (30, 90, 170), [b for b in cab.comp.bRepBodies if "M3" not in b.name and "SPARK" not in b.name]),
            ("ref spark wire", (190, 40, 30), [b for b in cab.comp.bRepBodies if "SPARK" in b.name])])
    bad = [(t.name, t.errorOrWarningMessage) for t in (design.timeline.item(i) for i in range(design.timeline.count))
           if not t.isGroup and t.healthState != adsk.fusion.FeatureHealthStates.HealthyFeatureHealthState]
    print("timeline", design.timeline.count, "features, not healthy:", bad)
    print("box %.2f x %.2f x %.2f mm" % tuple(10 * val(n) for n in ("box_l", "box_w", "box_h")))
    for p in (base, lid):
        print(p.comp.name, p.comp.bRepBodies.count, "body,", "%.1f cm3" % p.body.volume)
