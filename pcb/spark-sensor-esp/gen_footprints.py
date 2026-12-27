#!/usr/bin/env python3
"""Make spark-sensor-esp.pretty from KiCad's own footprints, and plain 3D blocks for two missing models.

The copper, mask and paste of every pad stay as KiCad draws them; what changes:
  ESP32-S3-MINI-1  KiCad's ESP32-S2-MINI-1, whose outline is 20.0 mm long. The S3 module is 20.5 mm
                   (datasheet v1.7, figure 10-1), the extra 0.5 mm is at the antenna.
  Row_1x06         a pin header without header: no outline and no 3D body, the labels take that place
  USB_C, Terminal  silkscreen that would hang over the board edge is gone
The stock footprints are CC-BY-SA 4.0 with KiCad's exception for use in a design.
"""
import os
import re
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/footprints"
LIB = os.path.join(HERE, "spark-sensor-esp.pretty")
MODELS = os.path.join(HERE, "spark-sensor-esp.3dshapes")

# new name: (stock library, stock name, y range the silkscreen may use, 3D block or None to keep the model)
MAKE = {
    "ESP32-S3-MINI-1": ("RF_Module", "ESP32-S2-MINI-1", (-5.0, 11.0), "ESP32-S3-MINI-1"),
    "Row_1x06_P2.54mm": ("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical", (0, 0), ""),
    "USB_C_TYPE-C-31-M-12": ("Connector_USB", "USB_C_Receptacle_HRO_TYPE-C-31-M-12", (-6.0, 3.2), "TYPE-C-31-M-12"),
    "Terminal_1x02_P5.08mm": ("TerminalBlock_Phoenix", "TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
                              (-6.0, 4.75), None),
}
# blocks: x0, y0, z0, x1, y1, z1, colour. Model axes: y up, so the board edge of the USB socket is at y = -3.65
BLOCKS = {
    "ESP32-S3-MINI-1": [(-7.7, -10.25, 0, 7.7, 10.25, 0.8, (0.1, 0.1, 0.12)),
                        (-7.0, -9.75, 0.8, 7.0, 3.8, 2.4, (0.75, 0.75, 0.77))],
    "TYPE-C-31-M-12": [(-4.47, -3.65, 0, 4.47, 3.65, 3.26, (0.75, 0.75, 0.77))],
}


def step_file(name, blocks):
    """The smallest STEP (AP214) file KiCad reads: closed boxes with a colour each."""
    out = []

    def e(text):
        out.append(f"#{len(out) + 1}={text};")
        return f"#{len(out)}"

    def xyz(kind, v):
        return e(f"{kind}('',({','.join(f'{float(c):.4f}' for c in v)}))")

    def axes(p, z, x):
        return e(f"AXIS2_PLACEMENT_3D('',{xyz('CARTESIAN_POINT', p)},{xyz('DIRECTION', z)},{xyz('DIRECTION', x)})")

    app = e("APPLICATION_CONTEXT('automotive design')")
    e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,{app})")
    prod = e(f"PRODUCT('{name}','{name}','',({e(f'''PRODUCT_CONTEXT('',{app},'mechanical')''')}))")
    form = e(f"PRODUCT_DEFINITION_FORMATION('','',{prod})")
    pdef = e(f"PRODUCT_DEFINITION('','',{form},{e(f'''PRODUCT_DEFINITION_CONTEXT('part definition',{app},'design')''')})")
    shape = e(f"PRODUCT_DEFINITION_SHAPE('','',{pdef})")
    mm = e("(LENGTH_UNIT()NAMED_UNIT(*)SI_UNIT(.MILLI.,.METRE.))")
    rad = e("(NAMED_UNIT(*)PLANE_ANGLE_UNIT()SI_UNIT($,.RADIAN.))")
    sr = e("(NAMED_UNIT(*)SI_UNIT($,.STERADIAN.)SOLID_ANGLE_UNIT())")
    tol = e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-06),{mm},'distance_accuracy_value','')")
    ctx = e(f"(GEOMETRIC_REPRESENTATION_CONTEXT(3)GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT(({tol}))"
            f"GLOBAL_UNIT_ASSIGNED_CONTEXT(({mm},{rad},{sr}))REPRESENTATION_CONTEXT('',''))")
    solids, styled = [axes((0, 0, 0), (0, 0, 1), (1, 0, 0))], []
    for x0, y0, z0, x1, y1, z1, rgb in blocks:
        corner = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        vertex = [e(f"VERTEX_POINT('',{xyz('CARTESIAN_POINT', c)})") for c in corner]
        edges = {}

        def edge(a, b):
            if (a, b) in edges:
                return edges[a, b], ".T."
            if (b, a) in edges:
                return edges[b, a], ".F."
            d = [q - p for p, q in zip(corner[a], corner[b])]
            n = sum(abs(c) for c in d)                      # the edges run along the axes
            vec = e(f"VECTOR('',{xyz('DIRECTION', [c / n for c in d])},1.)")
            line = e(f"LINE('',{xyz('CARTESIAN_POINT', corner[a])},{vec})")
            edges[a, b] = e(f"EDGE_CURVE('',{vertex[a]},{vertex[b]},{line},.T.)")
            return edges[a, b], ".T."

        faces = []
        for ring, normal, xdir in (((0, 3, 2, 1), (0, 0, -1), (1, 0, 0)), ((4, 5, 6, 7), (0, 0, 1), (1, 0, 0)),
                                   ((0, 1, 5, 4), (0, -1, 0), (1, 0, 0)), ((1, 2, 6, 5), (1, 0, 0), (0, 1, 0)),
                                   ((2, 3, 7, 6), (0, 1, 0), (1, 0, 0)), ((3, 0, 4, 7), (-1, 0, 0), (0, 1, 0))):
            sides = []
            for a, b in zip(ring, ring[1:] + ring[:1]):
                curve, way = edge(a, b)
                sides.append(e(f"ORIENTED_EDGE('',*,*,{curve},{way})"))
            loop = e(f"EDGE_LOOP('',({','.join(sides)}))")
            faces.append(e(f"ADVANCED_FACE('',({e(f'''FACE_OUTER_BOUND('',{loop},.T.)''')}),"
                           f"{e(f'''PLANE('',{axes(corner[ring[0]], normal, xdir)})''')},.T.)"))
        solid = e(f"MANIFOLD_SOLID_BREP('',{e(f'''CLOSED_SHELL('',({','.join(faces)}))''')})")
        solids.append(solid)
        colour = e(f"COLOUR_RGB('',{rgb[0]},{rgb[1]},{rgb[2]})")
        fill = e(f"FILL_AREA_STYLE('',({e(f'''FILL_AREA_STYLE_COLOUR('',{colour})''')}))")
        side = e(f"SURFACE_SIDE_STYLE('',({e(f'SURFACE_STYLE_FILL_AREA({fill})')}))")
        style = e(f"PRESENTATION_STYLE_ASSIGNMENT(({e(f'SURFACE_STYLE_USAGE(.BOTH.,{side})')}))")
        styled.append(e(f"STYLED_ITEM('',({style}),{solid})"))
    rep = e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('',({','.join(solids)}),{ctx})")
    e(f"SHAPE_DEFINITION_REPRESENTATION({shape},{rep})")
    e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',({','.join(styled)}),{ctx})")
    return ("ISO-10303-21;\nHEADER;\nFILE_DESCRIPTION((''),'2;1');\n"
            f"FILE_NAME('{name}','2026-12-28T00:00:00',(''),(''),'','gen_footprints.py','');\n"
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));\nENDSEC;\nDATA;\n"
            + "\n".join(out) + "\nENDSEC;\nEND-ISO-10303-21;\n")


def main():
    for d in (LIB, MODELS):
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
    for name, blocks in BLOCKS.items():
        with open(os.path.join(MODELS, name + ".step"), "w", encoding="ascii") as f:
            f.write(step_file(name, blocks))
    for new, (lib, old, (lo, hi), model) in MAKE.items():
        with open(os.path.join(STOCK, lib + ".pretty", old + ".kicad_mod"), encoding="utf-8") as f:
            text = f.read().replace(f'(footprint "{old}"', f'(footprint "{new}"', 1)

        def trim(m):
            ys = [float(y) for y in re.findall(r"\((?:start|end|mid|center|xy) \S+ (\S+?)\)", m.group())]
            if '(layer "F.SilkS")' in m.group() and not (lo <= min(ys) and max(ys) <= hi):
                return ""
            if new == "ESP32-S3-MINI-1" and '(layer "F.Fab")' in m.group():
                return re.sub(r" -9\.75\)", " -10.25)", m.group())
            return m.group()

        text = re.sub(r"^\t\((?:fp_line|fp_poly|fp_circle|fp_arc|fp_rect)\n.*?^\t\)\n", trim, text, flags=re.S | re.M)
        if model is not None:
            text, n = re.subn(r'^\t\(model "[^"]*"(.*?^\t\)\n)',
                              (lambda m: f'\t(model "${{KIPRJMOD}}/spark-sensor-esp.3dshapes/{model}.step"' + m.group(1))
                              if model else "", text, flags=re.S | re.M)
            assert n == 1, new
        with open(os.path.join(LIB, new + ".kicad_mod"), "w", encoding="utf-8") as f:
            f.write(text)
    print("wrote", len(MAKE), "footprints and", len(BLOCKS), "3D blocks")


if __name__ == "__main__":
    main()
