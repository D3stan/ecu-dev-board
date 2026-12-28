"""Export the open "spark-sensor + S3 MINI enclosure" from Fusion: .f3d, STEP, STL (print orientation), renders.

Run it inside Fusion after fusion_build.py. It changes nothing in the design: the lid is moved only
for the pictures and put back. Never publish the .f3d: Fusion leaves pieces of its memory in it, see README.
"""
import math
import os
import struct

import adsk.core
import adsk.fusion

HERE = globals().get("OUT_DIR") or os.path.dirname(os.path.abspath(globals().get("__file__", ".")))
STEM = "spark-s3-mini-enclosure"
ALL = ("Base", "Lid", "S3", "Cables", "spark-sensor")
BOARDS = ("Base", "S3", "Cables", "spark-sensor")
# name, shown, view from, width of the picture in mm, centre, lid ("" closed, "up", "print"), section (axis, mm); it opens the + side
VIEWS = [
    ("render-assembled-spark-end", ("Base", "Lid"), (-1, -1.3, 1.1), 76, (43, 16, 14), "", None),
    ("render-assembled-usb-end", ("Base", "Lid"), (1.2, 1.1, 0.9), 76, (43, 16, 14), "", None),
    ("render-underside", ("Base", "Lid"), (-0.8, -1, -1.2), 76, (43, 16, 14), "", None),
    ("render-open", ALL, (-0.9, -1.3, 0.75), 100, (46, 16, 30), "up", None),
    ("render-boards-in-base", BOARDS, (-0.45, -0.9, 1.5), 76, (46, 16, 12), "", None),
    ("render-print-orientation", ("Base", "Lid"), (0.9, -1.0, 1.3), 100, (43, 36, 6), "print", None),
    ("render-section-long", ALL, (0, 1, 0), 62, (43.4, 16, 14), "", ("y", 16.0)),
    ("render-section-button", ALL, (1, 0, 0), 34, (43, 16.5, 14), "", ("x", 79.4)),
    ("render-section-catch", ("Base", "Lid"), (0, 1, 0), 30, (82, 16, 17), "", ("y", 7.4)),
    ("render-catch-and-ledge", ("Base", "Lid"), (1.3, -0.9, 0.5), 92, (64, 16, 28), "up", None),
]


def flip_stl(path, width, height):
    """Turn the lid over: roof on the print bed."""
    d = bytearray(open(path, "rb").read())
    n = struct.unpack_from("<I", d, 80)[0]
    for i in range(n):
        o = 84 + 50 * i
        v = list(struct.unpack_from("<12f", d, o))
        v[1], v[2] = -v[1], -v[2]
        for k in (3, 6, 9):
            v[k + 1], v[k + 2] = width - v[k + 1], height - v[k + 2]
        struct.pack_into("<12f", d, o, *v)
    open(path, "wb").write(d)


def run(context):
    app = adsk.core.Application.get()
    d = adsk.fusion.Design.cast(app.activeProduct)
    assert d and d.attributes.itemByName("enclosure-s3-mini", "owner"), "not the enclosure design"
    root = d.rootComponent
    occ = {o.component.name.split(" ")[0]: o for o in root.occurrences}
    val = {p.name: p.value for p in d.userParameters}
    for o in occ.values():
        o.isLightBulbOn = True

    em = d.exportManager
    em.execute(em.createFusionArchiveExportOptions(os.path.join(HERE, STEM + ".f3d"), root))
    em.execute(em.createSTEPExportOptions(os.path.join(HERE, STEM + "-assembly.step"), root))
    for part in ("Base", "Lid"):
        path = os.path.join(HERE, STEM + "-" + part.lower() + ".stl")
        o = em.createSTLExportOptions(occ[part].component.bRepBodies.item(0), path)
        o.meshRefinement = adsk.fusion.MeshRefinementSettings.MeshRefinementHigh
        o.isBinaryFormat = True
        o.sendToPrintUtility = False
        em.execute(o)
    flip_stl(path, 10 * val["box_w"], 10 * val["box_h"])

    vp = app.activeViewport
    style, vp.visualStyle = vp.visualStyle, adsk.core.VisualStyles.ShadedWithVisibleEdgesOnlyVisualStyle
    d.analyses.isLightBulbOn = True
    app.userInterface.terminateActiveCommand()
    for o in occ.values():  # drops the highlight of whatever is under the mouse pointer
        app.userInterface.activeSelections.add(o)
        adsk.doEvents()
        app.userInterface.activeSelections.clear()
        adsk.doEvents()
    for name, shown, eye, width, centre, lid, cut in VIEWS:
        for k, o in occ.items():
            o.isLightBulbOn = k in shown
        m = adsk.core.Matrix3D.create()
        if lid == "up":
            m.translation = adsk.core.Vector3D.create(0, 0, 3.2)
        elif lid == "print":
            m.setToRotation(math.pi, adsk.core.Vector3D.create(1, 0, 0), adsk.core.Point3D.create(0, 0, 0))
            m.translation = adsk.core.Vector3D.create(0, 2 * val["box_w"] + 0.8, val["box_h"])
        if lid:
            occ["Lid"].transform2 = m
        sec = None
        if cut:
            pl = {"x": root.yZConstructionPlane, "y": root.xZConstructionPlane}[cut[0]]
            i = d.analyses.sectionAnalyses.createInput(pl, cut[1] / 10)
            sec = d.analyses.sectionAnalyses.add(i)
        c = vp.camera
        c.isSmoothTransition = False
        c.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        n = math.sqrt(sum(v * v for v in eye))
        t = [v / 10 for v in centre]
        c.target = adsk.core.Point3D.create(*t)
        c.eye = adsk.core.Point3D.create(*[a + 50 * b / n for a, b in zip(t, eye)])
        c.upVector = adsk.core.Vector3D.create(0, 0, 1)
        c.viewExtents = width / 10
        vp.camera = c
        vp.refresh()
        adsk.doEvents()
        o = adsk.core.SaveImageFileOptions.create(os.path.join(HERE, name + ".png"))
        o.width, o.height, o.isAntiAliased, o.isBackgroundTransparent = 1600, 1000, True, False
        vp.saveAsImageFileWithOptions(o)
        if sec:
            sec.deleteMe()
        if lid:
            d.snapshots.revertPendingSnapshot()
    for o in occ.values():
        o.isLightBulbOn = True
    vp.visualStyle = style
    vp.goHome()
    print("exported to the folder of this script")
