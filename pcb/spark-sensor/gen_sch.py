#!/usr/bin/env python3
"""Generate spark-sensor.kicad_sch (KiCad 9 format, then upgraded by kicad-cli).

Run from anywhere: python3 gen_sch.py
Circuit: section 2 of pcb/spark-sensor-plan.md. Default build = variant B.
"""
import math
import os
import re
import subprocess
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "spark-sensor.kicad_sch")
SENSOR = os.path.join(HERE, "..", "Sensor.kicad_sch")
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
KICAD_CLI = "/opt/homebrew/bin/kicad-cli"
PROJECT = "spark-sensor"
NS = uuid.UUID("6f1c7d0e-5a8b-4c3e-9d2f-1b7a0c4e8f21")
ROOT = str(uuid.uuid5(NS, "root"))
FONT = "(effects (font (size 1.27 1.27)){})"


def uid(name):
    """Deterministic UUIDs so reruns keep symbol paths stable for the PCB."""
    return str(uuid.uuid5(NS, name))


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def sexpr_block(text, head):
    """Return the balanced s-expression starting at `head` in text."""
    i = text.index(head)
    depth, j, in_str = 0, i, False
    while True:
        c = text[j]
        if in_str:
            if c == "\\":
                j += 1
            elif c == '"':
                in_str = False
        elif c == '"':
            in_str = True
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return text[i:j + 1]
        j += 1


# ---------------------------------------------------------------- symbols
sensor = open(SENSOR, encoding="utf-8").read()
LIBS = {}
for name in ["Device:R", "Device:C", "Diode:BAT54S", "Diode:1N4148W",
             "Connector:TestPoint", "power:+3V3", "power:GND"]:
    LIBS[name] = sexpr_block(sensor, f'(symbol "{name}"')
for lib, name in [("Connector_Generic", "Conn_01x04"), ("Connector", "Screw_Terminal_01x02"),
                  ("power", "PWR_FLAG"), ("Mechanical", "MountingHole"),
                  ("Transistor_BJT", "Q_NPN_BEC")]:
    text = open(STOCK + lib + ".kicad_sym", encoding="utf-8").read()
    b = sexpr_block(text, f'\t(symbol "{name}"\n').strip()
    assert "(extends" not in b, name
    b = b.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    # tokens newer than the v9 (20250114) format
    b = re.sub(r"\((in_pos_files|duplicate_pin_numbers_are_jumpers|show_name|do_not_autoplace)( (yes|no))?\)", "", b)
    LIBS[f"{lib}:{name}"] = b


def lib_pins(lib_id):
    """pin number -> (name, x, y) in library coordinates (y up)."""
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) [-\d.]+\)(.*?)\(number "(\w+)"', LIBS[lib_id], re.S):
        name = re.search(r'\(name "([^"]*)"', m.group(3)).group(1)
        out[m.group(4)] = (name, float(m.group(1)), float(m.group(2)))
    return out


# The plan relies on these pinouts.
assert lib_pins("Diode:1N4148W")["1"][0] == "K", "1N4148W pin 1 must be K"
assert {k: v[0] for k, v in lib_pins("Diode:BAT54S").items()} == {"1": "A", "2": "K", "3": "COM"}
assert {k: v[0] for k, v in lib_pins("Transistor_BJT:Q_NPN_BEC").items()} == {"1": "B", "2": "E", "3": "C"}

# ---------------------------------------------------------------- placement
SYMS = []    # placed symbols
PINPOS = {}  # (ref, pin) -> (x, y)
ITEMS = []   # labels, texts, no-connects
WIRES = []   # polylines
pwr_n = [0]


def r2(v):
    return round(v, 4)


def xform(px, py, x, y, rot, mirror):
    sx, sy = px, -py
    if mirror == "x":
        sy = -sy
    elif mirror == "y":
        sx = -sx
    c, s = round(math.cos(math.radians(rot))), round(math.sin(math.radians(rot)))
    return r2(x + sx * c + sy * s), r2(y - sx * s + sy * c)


def text_w(s):
    return 0.95 * len(s)  # rough width of 1.27 mm KiCad text


def place(ref, lib_id, value, x, y, rot=0, mirror=None, fp="", fields="right", extra=None, dx=2.54, dy=0.0):
    """fields: 'right' | 'left' | 'above' | 'below' | 'hidden' | 'power'."""
    lines = [("Reference", ref), ("Value", value)] + ([("Fit", extra)] if extra else [])
    pitch = 1.905
    props = []
    if fields == "power":
        # follow the library field offset, as eeschema does on placement
        m = re.search(r'\(property "Value" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)', LIBS[lib_id])
        vx, vy = xform(float(m.group(1)), float(m.group(2)), x, y, rot, mirror)
        if rot in (90, 270):  # power symbol pointing left: value to its left, horizontal
            vx, vy = r2(x - 3.81 - 0.5 * text_w(value)), y
        props.append(("Reference", ref, x, y, True))
        props.append(("Value", value, vx, vy, False))
    elif fields == "hidden":
        props += [(k, v, x, y, True) for k, v in lines]
    else:
        n = len(lines)
        w = max(text_w(v) for _, v in lines)
        if fields == "right":
            ax, ay0 = x + dx + w / 2, y - pitch * (n - 1) / 2 + dy
        elif fields == "left":
            ax, ay0 = x - dx - w / 2, y - pitch * (n - 1) / 2 + dy
        elif fields == "below":
            ax, ay0 = x + dy, y + dx
        else:  # above
            ax, ay0 = x + dy, y - dx - pitch * (n - 1)
        for i, (k, v) in enumerate(lines):
            props.append((k, v, r2(ax), r2(ay0 + i * pitch), False))
    props += [("Footprint", fp, x, y, True), ("Datasheet", "", x, y, True), ("Description", "", x, y, True)]
    SYMS.append(dict(ref=ref, lib=lib_id, x=x, y=y, rot=rot, mirror=mirror, props=props))
    for num, (_, px, py) in lib_pins(lib_id).items():
        PINPOS[(ref, num)] = xform(px, py, x, y, rot, mirror)


def power(name, x, y, rot=0):
    pwr_n[0] += 1
    ref = f"#{'FLG' if name == 'PWR_FLAG' else 'PWR'}0{pwr_n[0]:02d}"
    place(ref, f"power:{name}", name, x, y, rot, fields="power")
    return (x, y)


def P(ref, pin):
    return PINPOS[(ref, pin)]


def wire(*pts):
    WIRES.append([(r2(a), r2(b)) for a, b in pts])


def glabel(name, x, y, angle=0, shape="passive"):
    just = "right" if angle == 180 else "left"
    ITEMS.append(
        f'(global_label {q(name)} (shape {shape}) (at {x} {y} {angle}) (fields_autoplaced yes) '
        f'{FONT.format(f" (justify {just})")} (uuid {q(uid("gl" + name + str(x) + str(y)))}) '
        f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x} {y} 0) {FONT.format(" (justify left) (hide yes)")}))')


def label_stub(name, x, y, up=5.08, angle=0, shape="passive"):
    """Short vertical stub from a wire node, label at its end, text horizontal."""
    wire((x, y), (x, y - up))
    glabel(name, x, r2(y - up), angle, shape)


def note(text, x, y, size=1.27):
    ITEMS.append(f'(text {q(text)} (exclude_from_sim no) (at {x} {y} 0) '
                 f'(effects (font (size {size} {size})) (justify left top)) (uuid {q(uid("txt" + text[:20]))}))')


R0805 = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
C0805 = "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"
SOT23 = "Package_TO_SOT_SMD:SOT-23"

Y0 = 71.12   # HV row: J1 -> R2 -> R1 -> D1
Y1 = 76.2    # ENV row: D1 pin 3 -> R4 -> J2 pin 3
LBL = 5.08   # label stub height

# J1, input
place("J1", "Connector:Screw_Terminal_01x02", "Screw_Terminal_01x02", 30.48, Y0, mirror="y",
      fp="TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal",
      fields="above", dx=3.81, dy=-2.54)
wire(P("J1", "2"), (38.1, P("J1", "2")[1]), (38.1, 78.74))
power("GND", 38.1, 78.74)

# R2, R1 (variant B values)
place("R2", "Device:R", "2.2k", 60.96, Y0, rot=90, fp=R0805, fields="below")
place("R1", "Device:R", "2.2k", 88.9, Y0, rot=90, fp=R0805, fields="below")
wire(P("J1", "1"), (43.18, Y0), P("R2", "1"))
label_stub("SPARK_IN", 43.18, Y0, shape="input")
wire(P("R2", "2"), (71.12, Y0), P("R1", "1"))
label_stub("HV_MID", 71.12, Y0)

# DET_A node: D3 reverse-polarity diode, D1 detector
place("D3", "Diode:1N4148W", "1N4148W", 101.6, Y0 + 3.81, rot=270, fp="Diode_SMD:D_SOD-123",
      fields="right", extra="fit in variant B only", dy=5.08)
place("D1", "Diode:BAT54S", "BAT54S", 119.38, Y0, fp=SOT23, fields="above", dx=3.81)
wire(P("R1", "2"), (97.79, Y0), P("D3", "1"), P("D1", "1"))
label_stub("DET_A", 97.79, Y0, angle=180)
power("GND", *P("D3", "2"))
ITEMS.append(f'(no_connect (at {P("D1", "2")[0]} {P("D1", "2")[1]}) (uuid {q(uid("nc_d1_2"))}))')

# ENV node: C1, R3, clamp D2 (+C2), TP1, then R4 to OUT
place("C1", "Device:C", "10n", 134.62, Y1 + 3.81, fp=C0805)
place("R3", "Device:R", "470k", 147.32, Y1 + 3.81, fp=R0805)
place("D2", "Diode:BAT54S", "BAT54S", 162.56, 91.44, mirror="x", fp=SOT23, fields="below", dx=3.81)
place("C2", "Device:C", "10u", 180.34, 91.44 + 3.81, fp=C0805)
place("TP1", "Connector:TestPoint", "TestPoint", 175.26, Y1,
      fp="Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical", dy=-4.445)
place("R4", "Device:R", "10k", 193.04, Y1, rot=90, fp=R0805, fields="below")
wire(P("D1", "3"), (139.7, Y1), P("C1", "1"), P("R3", "1"), (162.56, Y1), P("TP1", "1"), P("R4", "1"))
label_stub("ENV", 139.7, Y1 + 0, up=LBL + Y1 - Y0)
wire((162.56, Y1), P("D2", "3"))
for ref in ("C1", "R3", "C2"):
    power("GND", *P(ref, "2"))
wire(P("D2", "1"), (P("D2", "1")[0], 93.98))
power("GND", P("D2", "1")[0], 93.98)
wire(P("D2", "2"), P("C2", "1"))
power("+3V3", *P("D2", "2"))

# J2, output header
place("J2", "Connector_Generic:Conn_01x04", "Conn_01x04", 233.68, Y1 - 2.54,
      fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical", fields="right", dx=3.81)
wire(P("R4", "2"), (203.2, Y1), P("J2", "3"))
label_stub("OUT", 203.2, Y1, up=LBL + Y1 - Y0, shape="output")
wire(P("J2", "1"), (220.98, P("J2", "1")[1]))
power("+3V3", 220.98, P("J2", "1")[1], rot=90)
wire(P("J2", "2"), (223.52, P("J2", "2")[1]))
power("GND", 223.52, P("J2", "2")[1], rot=270)
wire(P("J2", "4"), (218.44, P("J2", "4")[1]))
glabel("OUT_N", 218.44, P("J2", "4")[1], 180, "output")

# Q1/R5: variant C common-base detector
place("Q1", "Transistor_BJT:Q_NPN_BEC", "MMBT3904", 101.6, 114.3, fp=SOT23, dx=5.08,
      extra="fit in variant C only")
place("R5", "Device:R", "10k", 104.14, 100.33, fp=R0805, extra="fit in variant C only")
wire(P("Q1", "1"), (91.44, P("Q1", "1")[1]), (91.44, 116.84))
power("GND", 91.44, 116.84)
# R6 sets how deep SPARK must go before Q1 turns on (about -60 V with 47R)
place("R6", "Device:R", "47R", 113.03, 124.46, rot=90, fp=R0805, fields="below", extra="fit in variant C only")
wire(P("Q1", "2"), (104.14, 124.46), P("R6", "1"))
glabel("DET_A", 104.14, 124.46, 180)
wire(P("R6", "2"), (121.92, 124.46))
power("GND", 121.92, 124.46)
wire(P("Q1", "3"), (104.14, 106.68), P("R5", "2"))
wire((104.14, 106.68), (96.52, 106.68))
glabel("OUT_N", 96.52, 106.68, 180, "output")
power("+3V3", *P("R5", "1"))

# Power flags: the supply only enters through J2 (passive pins)
power("+3V3", 215.9, 114.3)
wire((215.9, 114.3), (215.9, 121.92))
power("PWR_FLAG", 215.9, 121.92, rot=180)
power("PWR_FLAG", 231.14, 114.3)
wire((231.14, 114.3), (231.14, 121.92))
power("GND", 231.14, 121.92)

# Mounting holes
place("H1", "Mechanical:MountingHole", "MountingHole", 177.8, 116.84,
      fp="MountingHole:MountingHole_3.2mm_M3", fields="below", dx=3.81)
place("H2", "Mechanical:MountingHole", "MountingHole", 195.58, 116.84,
      fp="MountingHole:MountingHole_3.2mm_M3", fields="below", dx=3.81)

note("Spark sensor: envelope detector for a wire tap on a CDI ignition primary.\n"
     "Measured signal: one spike of about 150 V that returns to 0 V in about 20 us\n"
     "(CDI primary pulse). Board output: ENV through R4 (OUT), or OUT_N in variant C.\n"
     "\n"
     "Fitting (one PCB, the fitted parts set the variant). Values shown are variant B.\n"
     "A  tested copy:    R2 = 0R,    R1 = 4.7k,  D3 not fitted,  Q1, R5 and R6 not fitted\n"
     "B  protected:      R2 = 2.2k,  R1 = 2.2k,  D3 fitted,       Q1, R5 and R6 not fitted  (default)\n"
     "C  common ground:  R2 = 2.2k,  R1 = 2.2k,  D3 not fitted,  Q1, R5 and R6 = 47R fitted, OUT unused\n"
     "All other parts are fitted in every variant. A and B expect a positive pulse on\n"
     "SPARK_IN relative to board GND (ESP32 supply floating from the motorcycle).\n"
     "C is for an ESP32 sharing ground with the motorcycle: negative pulse, active-low OUT_N.",
     25.4, 137.16)
note("Variant C detector (common base)", 55.88, 99.06, 1.524)

# ---------------------------------------------------------------- wires
def split_and_junctions():
    """Split wires at every node lying inside a segment; junction where >= 3 ends meet."""
    segs = []
    for pl in WIRES:
        segs += [(pl[i], pl[i + 1]) for i in range(len(pl) - 1) if pl[i] != pl[i + 1]]
    nodes = {p for s in segs for p in s} | set(PINPOS.values())
    out = []
    for a, b in segs:
        assert a[0] == b[0] or a[1] == b[1], f"diagonal wire {a} {b}"
        inner = [p for p in nodes if p not in (a, b) and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                 and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])]
        pts = sorted([a, b] + inner, key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)
        out += list(zip(pts, pts[1:]))
    deg = {}
    for s in out:
        for p in s:
            deg[p] = deg.get(p, 0) + 1
    for p in PINPOS.values():
        if p in deg:
            deg[p] += 1
    return out, sorted(p for p, d in deg.items() if d >= 3)


segs, junctions = split_and_junctions()

# ---------------------------------------------------------------- write
def sym_text(s):
    rot_field = 90 if s["rot"] in (90, 270) else 0
    lib = LIBS[s["lib"]]
    flags = {k: re.search(rf"\({k} (yes|no)\)", lib) for k in ("in_bom", "on_board")}
    out = [f'(symbol (lib_id {q(s["lib"])}) (at {s["x"]} {s["y"]} {s["rot"]})'
           + (f' (mirror {s["mirror"]})' if s["mirror"] else "") + " (unit 1) (exclude_from_sim no)"
           + "".join(f" ({k} {m.group(1) if m else 'yes'})" for k, m in flags.items())
           + f' (dnp no) (uuid {q(uid("sym" + s["ref"]))})']
    for k, v, x, y, hide in s["props"]:
        out.append(f'(property {q(k)} {q(v)} (at {x} {y} {rot_field}) '
                   + FONT.format(" (hide yes)" if hide else "") + ")")
    for num in lib_pins(s["lib"]):
        out.append(f'(pin {q(num)} (uuid {q(uid("pin" + s["ref"] + num))}))')
    out.append(f'(instances (project {q(PROJECT)} (path {q("/" + ROOT)} (reference {q(s["ref"])}) (unit 1))))')
    return "\n\t".join(out) + ")"


body = [f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid {q(ROOT)})',
        '(paper "A4")',
        '(title_block (title "spark-sensor") (rev "1.1") (comment 1 "Spark detection envelope circuit, from Sensor.kicad_sch ENVELOPE path"))',
        "(lib_symbols\n" + "\n".join(LIBS[k] for k in sorted(LIBS)) + "\n)"]
body += [f"(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {q(uid(f'j{x},{y}'))}))" for x, y in junctions]
body += [f"(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) "
         f"(uuid {q(uid(f'w{a}{b}'))}))" for a, b in segs]
body += ITEMS
body += [sym_text(s) for s in SYMS]
body += ['(sheet_instances (path "/" (page "1")))', "(embedded_fonts no))"]
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(body) + "\n")

subprocess.run([KICAD_CLI, "sch", "upgrade", OUT], check=True)
print("wrote", OUT)
