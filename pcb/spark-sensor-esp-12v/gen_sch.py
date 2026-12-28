#!/usr/bin/env python3
"""Generate spark-sensor-esp-12v.kicad_sch (KiCad 9 format, then upgraded by kicad-cli).

Run from anywhere: python3 gen_sch.py
The method, the module, the rows and the spark input are those of ../spark-sensor-esp/gen_sch.py; new are the 12 V
supply and the USB socket. Why each value: README.md. LCSC numbers: parts.md.
"""
import math
import os
import re
import subprocess
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT = "spark-sensor-esp-12v"
OUT = os.path.join(HERE, PROJECT + ".kicad_sch")
STOCK = "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols/"
NS = uuid.UUID("6c1e3f52-9a0b-4d0e-8a57-12f0b1c3d4e5")
ROOT = str(uuid.uuid5(NS, "root"))
LMR = PROJECT + ":LMR51606Y"
USB = "pcb-edge-usb-c:PCBTypeC_14P"
LOCAL = {PROJECT: PROJECT + ".kicad_sym", "pcb-edge-usb-c": "pcb-edge-usb-c/pcb-edge-usb-c.kicad_sym"}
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
LIBS = {}


def load(lib, name):
    """Embed a stock symbol. One that `extends` another gets the drawing and pins of its parent."""
    text = open(os.path.join(HERE, LOCAL[lib]) if lib in LOCAL else STOCK + lib + ".kicad_sym", encoding="utf-8").read()
    b = sexpr_block(text, f'\t(symbol "{name}"\n').strip()
    m = re.search(r'\(extends "([^"]+)"\)', b)
    if m:
        parent = m.group(1)
        pb = sexpr_block(text, f'\t(symbol "{parent}"\n').strip()
        units = [sexpr_block(pb[i:], '(symbol "') for i in
                 (x.start() for x in re.finditer(r'\(symbol "' + re.escape(parent) + r'_\d+_\d+"', pb))]
        props = {}          # the parent's first, then the symbol's own over them
        for src in (pb[:pb.index(f'(symbol "{parent}_')], b):
            for x in re.finditer(r'\(property "([^"]+)"', src):
                props[x.group(1)] = sexpr_block(src[x.start():], '(property "')
        head = re.sub(r'\(property ".*', "", pb, count=1, flags=re.S)      # pin_names, in_bom and so on
        b = (head + "\n".join(list(props.values()) + [u.replace(f'(symbol "{parent}_', f'(symbol "{name}_', 1) for u in units])
             + "\n)").replace(f'(symbol "{parent}"', f'(symbol "{name}"', 1)
    b = b.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    # tokens newer than the v9 (20250114) format
    LIBS[f"{lib}:{name}"] = re.sub(
        r"\((in_pos_files|duplicate_pin_numbers_are_jumpers|show_name|do_not_autoplace)( (yes|no))?\)", "", b)


def make_lmr51606():
    """KiCad has no symbol for the LMR51606. The LMR16006 has the same six pins in the same places."""
    text = open(STOCK + "Regulator_Switching.kicad_sym", encoding="utf-8").read()
    b = sexpr_block(text, '(symbol "LMR16006YQ"\n').replace("LMR16006YQ", "LMR51606Y").replace("~{SHDN}", "EN")
    for key, new in (("Datasheet", "https://www.ti.com/lit/ds/symlink/lmr51606.pdf"),
                     ("Description", "Synchronous buck converter, Vin 4-65V (70V absolute), 600mA, 1.1MHz, SOT-23-6")):
        b, n = re.subn(rf'\(property "{key}" "[^"]*"', f'(property "{key}" "{new}"', b)
        assert n == 1
    with open(os.path.join(HERE, LOCAL[PROJECT]), "w", encoding="utf-8") as f:
        f.write(text[:text.index("\t(symbol ")] + "\t" + b + "\n)\n")


make_lmr51606()
for s in ("Device:R", "Device:C", "Device:LED", "Diode:1N4148WS", "Transistor_BJT:MMBT3904", "Switch:SW_Push",
          "74xGxx:74LVC1G17", "Device:Fuse", "Device:D", "Device:D_Schottky", "Device:D_Zener", "Device:L", LMR, USB, "RF_Module:ESP32-S3-MINI-1",
          "Connector:Screw_Terminal_01x03", "Connector:TestPoint",
          "Connector_Generic:Conn_01x06", "Power_Protection:USBLC6-2SC6", "Mechanical:MountingHole",
          "power:+3V3", "power:+12V", "power:VBUS", "power:GND", "power:PWR_FLAG"):
    load(*s.split(":"))


def lib_pins(lib_id):
    """pin number -> (name, x, y) in library coordinates (y up)."""
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s*\(at ([-\d.]+) ([-\d.]+) [-\d.]+\)(.*?)\(number "(\w+)"', LIBS[lib_id], re.S):
        name = re.search(r'\(name "([^"]*)"', m.group(3)).group(1)
        out[m.group(4)] = (name, float(m.group(1)), float(m.group(2)))
    return out


def names(lib_id):
    return {k: v[0] for k, v in lib_pins(lib_id).items()}


# Pinouts checked against the data sheets of the parts that are ordered.
assert names("Diode:1N4148WS") == {"1": "K", "2": "A"}
assert names("Transistor_BJT:MMBT3904") == {"1": "B", "2": "E", "3": "C"}
assert names(LMR) == {"1": "CB", "2": "GND", "3": "FB", "4": "EN", "5": "VIN", "6": "SW"}
assert names("Device:D") == names("Device:D_Schottky") == names("Device:D_Zener") == {"1": "K", "2": "A"}
assert names("Power_Protection:USBLC6-2SC6") == {"1": "I/O1", "2": "GND", "3": "I/O2", "4": "I/O2", "5": "VBUS", "6": "I/O1"}
assert names("Device:LED") == {"1": "K", "2": "A"}
U1_USED = {"3": "3V3", "4": "IO0", "8": "IO4", "9": "IO5", "10": "IO6", "11": "IO7",
           "23": "USB_D-", "24": "USB_D+", "39": "TXD0", "40": "RXD0", "45": "EN"}
assert U1_USED.items() <= names("RF_Module:ESP32-S3-MINI-1").items()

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
    return 1.12 * len(s)  # rough width of 1.27 mm KiCad text


def place(ref, lib_id, value, x, y, rot=0, mirror=None, fp="", fields="right", lcsc="", dx=2.54, dy=0.0):
    """fields: 'right' | 'left' | 'above' | 'below' | 'hidden' | 'power'."""
    lines = [("Reference", ref), ("Value", value)]
    pitch = 1.905
    props = []
    if fields == "power":
        # follow the library field offset, as eeschema does on placement
        m = re.search(r'\(property "Value" "[^"]*"\s*\(at ([-\d.]+) ([-\d.]+)', LIBS[lib_id])
        vx, vy = xform(float(m.group(1)), float(m.group(2)), x, y, rot, mirror)
        if rot == 90:     # pointing left: value beside it, horizontal
            vx, vy = r2(x - 3.81 - 0.5 * text_w(value)), y
        elif rot == 270 and name_is_gnd(value):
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
    if lcsc:
        props.append(("LCSC", lcsc, x, y, True))
    SYMS.append(dict(ref=ref, lib=lib_id, x=x, y=y, rot=rot, mirror=mirror, props=props))
    for num, (_, px, py) in lib_pins(lib_id).items():
        PINPOS[(ref, num)] = xform(px, py, x, y, rot, mirror)


def name_is_gnd(value):
    return value == "GND"


def power(name, x, y, rot=0):
    pwr_n[0] += 1
    ref = f"#{'FLG' if name == 'PWR_FLAG' else 'PWR'}0{pwr_n[0]:02d}"
    place(ref, f"power:{name}", name, x, y, rot, fields="power")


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


def label_at(name, start, dx, shape="passive"):
    """Horizontal wire of length dx from a pin, label at its end pointing away."""
    x, y = start
    wire(start, (x + dx, y))
    glabel(name, r2(x + dx), y, 0 if dx > 0 else 180, shape)


def label_stub(name, x, y, up=5.08, angle=0, shape="passive"):
    wire((x, y), (x, y - up))
    glabel(name, x, r2(y - up), angle, shape)


def no_connect(pos):
    ITEMS.append(f'(no_connect (at {pos[0]} {pos[1]}) (uuid {q(uid(f"nc{pos}"))}))')


def note(text, x, y, size=1.27):
    ITEMS.append(f'(text {q(text)} (exclude_from_sim no) (at {x} {y} 0) '
                 f'(effects (font (size {size} {size})) (justify left top)) (uuid {q(uid("txt" + text[:20]))}))')


R0805 = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
ROW6 = PROJECT + ":Row_1x06_P2.54mm"


def R(ref, value, lcsc, x, y, rot=0, fp=R0603, **kw):
    place(ref, "Device:R", value, x, y, rot, fp=fp, lcsc=lcsc, fields=kw.pop("fields", "below" if rot else "right"), **kw)


def Cap(ref, value, lcsc, x, y, fp=C0603, **kw):
    place(ref, "Device:C", value, x, y, fp=fp, lcsc=lcsc, **kw)
    power("GND", *P(ref, "2"))


# ---------------------------------------------------------------- 1. USB-C at the board's edge
note("USB-C, the board's own edge: for flashing and service, or as the only supply", 22.86, 20.32, 1.524)
place("J2", USB, "USB-C edge", 45.72, 30.48, fp=PROJECT + ":PCBTypeC_14P_1mm_slots", fields="below", dx=52.07, dy=-11.43)
XB, YV = 53.34, 30.48
for pins, bottom in ((("A4", "A9", "B4", "B9"), 38.1), (("A1", "A12", "B1", "B12"), 76.2)):
    for pin in pins:
        wire(P("J2", pin), (XB, P("J2", pin)[1]))
    wire((XB, P("J2", pins[0])[1]), (XB, bottom))
power("GND", XB, 76.2)
power("PWR_FLAG", 60.96, 76.2)
wire((XB, 76.2), (60.96, 76.2))
for name, a, b in (("USB_DP", "A6", "B6"), ("USB_DM", "A7", "B7")):
    ya, yb = P("J2", a)[1], P("J2", b)[1]
    wire(P("J2", a), (XB, ya), (XB, yb), P("J2", b))
    label_at(name, (XB, yb), 7.62, "bidirectional")
R("R8", "5.1k", "C23186", 71.12, 58.42, 90, fields="above")
R("R9", "5.1k", "C23186", 71.12, 60.96, 90)
wire(P("J2", "A5"), P("R8", "1"))
wire(P("J2", "B5"), P("R9", "1"))
wire(P("R8", "2"), (78.74, 58.42), (78.74, 63.5))
wire(P("R9", "2"), (78.74, 60.96))
power("GND", 78.74, 63.5)
place("U4", "Power_Protection:USBLC6-2SC6", "USBLC6-2SC6", 106.68, 58.42, lcsc="C7519",
      fp="Package_TO_SOT_SMD:SOT-23-6", fields="below", dx=10.16, dy=10.16)
power("VBUS", *P("U4", "5"))
power("GND", *P("U4", "2"))
for name, near, far in (("USB_DM", "1", "6"), ("USB_DP", "3", "4")):
    label_at(name, P("U4", near), -5.08, "bidirectional")
    label_at(name, P("U4", far), 5.08, "bidirectional")
R("R19", "1k", "C21190", 83.82, 34.29)
power("GND", *P("R19", "2"))
Cap("C12", "100n", "C113803", 99.06, 34.29)
place("D3", "Device:D_Schottky", "RB160M-60", 119.38, YV, rot=180, lcsc="C84992", fp="Diode_SMD:D_SOD-123F",
      fields="above", dx=3.81)
wire((XB, YV), P("R19", "1"), P("C12", "1"), P("D3", "2"))
wire(P("D3", "1"), (127.0, YV))
glabel("VIN", 127.0, YV)
power("VBUS", 68.58, YV)
power("PWR_FLAG", 60.96, YV)

# ---------------------------------------------------------------- 1b. supply from the motorcycle
YS = 228.6
note("SUPPLY: 6 to 18 V from the ignition switch, up to 35 V for a short time", 22.86, 205.74, 1.524)
power("+12V", 30.48, YS)
power("PWR_FLAG", 38.1, YS)
place("F1", "Device:Fuse", "1A 63V", 48.26, YS, rot=90, lcsc="C136343", fp="Fuse:Fuse_1206_3216Metric", fields="above", dx=3.81)
wire((30.48, YS), P("F1", "1"))
place("D2", "Device:D", "1N4007W", 66.04, YS, rot=180, lcsc="C18199088", fp="Diode_SMD:D_SOD-123F", fields="above", dx=3.81)
wire(P("F1", "2"), P("D2", "2"))
label_stub("FUSED", 57.15, YS, up=-5.08)
place("D4", "Device:D_Zener", "SMB10J33A", 78.74, YS + 3.81, rot=270, lcsc="C7429895", fp="Diode_SMD:D_SMB")
power("GND", *P("D4", "2"))
Cap("C11", "2.2u 100V", "C577211", 96.52, YS + 3.81, fp=C1206)
Cap("C13", "2.2u 100V", "C577211", 113.03, YS + 3.81, fp=C1206)
Cap("C10", "100n", "C113803", 129.54, YS + 3.81)
place("U2", LMR, "LMR51606Y", 157.48, YS + 5.08, lcsc="C22439294", fp="Package_TO_SOT_SMD:SOT-23-6", fields="above", dx=8.89)
wire(P("D2", "1"), P("D4", "1"), P("C11", "1"), P("C13", "1"), P("C10", "1"), P("U2", "5"))
wire(P("U2", "4"), (P("U2", "4")[0], YS))
power("GND", *P("U2", "2"))
label_stub("VIN", 88.9, YS)
power("PWR_FLAG", 139.7, YS)
YSW = P("U2", "6")[1]
place("C9", "Device:C", "100n", 177.8, YSW - 5.08, fp=C0603, lcsc="C113803")
wire(P("U2", "1"), (173.99, P("U2", "1")[1]), (173.99, P("C9", "1")[1]), P("C9", "1"))
wire((173.99, P("C9", "1")[1]), (173.99, P("C9", "1")[1] - 3.81))
glabel("BOOT", 173.99, r2(P("C9", "1")[1] - 3.81))
wire(P("U2", "6"), (177.8, YSW), P("C9", "2"))
place("L1", "Device:L", "10uH", 193.04, YSW, rot=90, lcsc="C167879", fp="Inductor_SMD:L_Changjiang_FNR4030S", fields="above", dx=2.54)
wire((177.8, YSW), P("L1", "1"))
label_stub("SW", 184.15, YSW, up=-5.08)
R("R16", "100k", "C25803", 203.2, YSW + 3.81)
R("R17", "22k", "C31850", 203.2, YSW + 13.97)
R("R18", "10k", "C25804", 203.2, YSW + 24.13)
wire(P("R16", "2"), P("R17", "1"))
wire(P("R17", "2"), P("R18", "1"))
wire(P("U2", "3"), (173.99, P("U2", "3")[1]), (173.99, YSW + 8.89), (203.2, YSW + 8.89))
glabel("FB", 189.23, r2(YSW + 11.43), 180)
wire((189.23, YSW + 8.89), (189.23, YSW + 11.43))
glabel("FB_LOW", 208.28, r2(YSW + 19.05))
wire((203.2, YSW + 19.05), (208.28, YSW + 19.05))
power("GND", *P("R18", "2"))
Cap("C3", "10u", "C380347", 220.98, YSW + 3.81, fp=C0805)
Cap("C4", "10u", "C380347", 233.68, YSW + 3.81, fp=C0805)
wire(P("L1", "2"), P("R16", "1"), P("C3", "1"), P("C4", "1"), (243.84, YSW))
power("+3V3", 243.84, YSW)
power("PWR_FLAG", 213.36, YSW)
note("D2 blocks a reversed battery and the negative pulses; D4 takes the positive ones, behind D2 so that it never "
     "conducts backwards.\nD3 lets USB feed the same converter. R19 drains what D3 leaks when it is hot, so the bare "
     "contacts stay near 0 V.\n3.3 V = 0.8 V x (1 + 100k / 32k). One ground wire only, at J1: a second one would lead "
     "spark current through the board.", 22.86, 254.0)

# ---------------------------------------------------------------- 2. module
note("ESP32-S3-MINI-1-N8, pins as the road-dyno firmware's defaults", 152.4, 20.32, 1.524)
place("U1", "RF_Module:ESP32-S3-MINI-1", "ESP32-S3-MINI-1-N8", 190.5, 72.39, lcsc="C2913206",
      fp=PROJECT + ":ESP32-S3-MINI-1", fields="below", dx=33.02, dy=17.78)
power("GND", *P("U1", "1"))
wire(P("U1", "3"), (190.5, 29.21), (213.36, 29.21))
power("+3V3", 190.5, 29.21)
Cap("C5", "10u", "C380347", 200.66, 33.02, fp=C0805)
Cap("C6", "100n", "C113803", 213.36, 33.02)
R("R10", "10k", "C25804", 162.56, 41.91)
power("+3V3", *P("R10", "1"))
Cap("C7", "1u", "C29936", 151.13, 50.8)
wire(P("U1", "45"), (162.56, 46.99), (151.13, 46.99), (146.05, 46.99))
wire(P("R10", "2"), (162.56, 46.99))
glabel("EN", 146.05, 46.99, 180)
R("R15", "10k", "C25804", 139.7, 66.04)
power("+3V3", *P("R15", "1"))
label_at("IO0", P("R15", "2"), 5.08)
for pin, net, shape in (("4", "IO0", "passive"), ("8", "SPARK_N", "input"), ("9", "BTN", "input"),
                        ("10", "LED", "output"), ("11", "WHEEL", "input")):
    label_at(net, P("U1", pin), -5.08, shape)
for pin, net, shape in (("39", "TX", "output"), ("40", "RX", "input"),
                        ("23", "USB_DM", "bidirectional"), ("24", "USB_DP", "bidirectional")):
    label_at(net, P("U1", pin), 5.08, shape)
for pin, name in names("RF_Module:ESP32-S3-MINI-1").items():
    if pin not in U1_USED and name != "GND":
        no_connect(P("U1", pin))

# ---------------------------------------------------------------- 3. spark input
YE, YC = 160.02, 144.78      # emitter row, collector row
note("SPARK INPUT: edge at about -58 V at 25 C (simulated); R4 sets it, table in README.md", 22.86, 120.65, 1.524)
place("J1", "Connector:Screw_Terminal_01x03", "BIKE", 30.48, YE + 2.54, mirror="y",
      fp=PROJECT + ":Terminal_1x03_P5.08mm",
      fields="above", dx=6.35, dy=-2.54)
wire(P("J1", "2"), (43.18, P("J1", "2")[1]))
power("GND", 43.18, P("J1", "2")[1])
wire(P("J1", "3"), (38.1, P("J1", "3")[1]), (38.1, 170.18))
power("+12V", 38.1, 170.18, rot=180)
for ref, x in (("R1", 57.15), ("R2", 74.93), ("R3", 92.71)):
    R(ref, "3.0k", "C17661", x, YE, 90, fp=R0805)
wire(P("J1", "1"), P("R1", "1"))
label_stub("SPARK", 43.18, YE, shape="input")
wire(P("R1", "2"), P("R2", "1"))
label_stub("HV1", 66.04, YE)
wire(P("R2", "2"), P("R3", "1"))
label_stub("HV2", 83.82, YE)
R("R4", "150R", "C17471", 105.41, YE + 3.81, fp=R0805)
power("GND", *P("R4", "2"))
place("D1", "Diode:1N4148WS", "1N4148WS", 118.11, YE + 3.81, rot=90, lcsc="C2128", fp="Diode_SMD:D_SOD-323")
power("GND", *P("D1", "1"))
place("Q1", "Transistor_BJT:MMBT3904", "MMBT3904", 132.08, YE - 7.62, lcsc="C20526",
      fp="Package_TO_SOT_SMD:SOT-23", dx=5.08)
wire(P("R3", "2"), P("R4", "1"), P("D1", "2"), (P("Q1", "2")[0], YE), P("Q1", "2"))
label_stub("EMIT", 111.76, YE)
wire(P("Q1", "1"), (124.46, P("Q1", "1")[1]))
power("GND", 124.46, P("Q1", "1")[1], rot=270)
wire(P("Q1", "3"), (P("Q1", "3")[0], YC), (160.02, YC))
label_stub("COL", 140.97, YC)
Cap("C1", "2.2n C0G", "C28260", 148.59, YC + 3.81, fp=C0805)
R("R5", "22k", "C31850", 163.83, YC, 90)
place("U3", "74xGxx:74LVC1G17", "74LVC1G17", 190.5, YC, lcsc="C151394", fp="Package_TO_SOT_SMD:SOT-23-5",
      fields="below", dx=8.89, dy=6.35)
wire(P("R5", "2"), P("U3", "2"))
R("R6", "100k", "C25803", 170.18, YC - 8.89)
wire(P("R6", "2"), (170.18, YC))
power("+3V3", *P("R6", "1"))
label_stub("TRIG", 175.26, YC, up=-5.08)
power("GND", *P("U3", "3"))
wire(P("U3", "5"), (P("U3", "5")[0], 129.54), (200.66, 129.54))
power("+3V3", P("U3", "5")[0], 129.54)
Cap("C2", "100n", "C113803", 200.66, 133.35)
R("R7", "1k", "C21190", 214.63, YC, 90)
wire(P("U3", "4"), P("R7", "1"))
label_stub("SPARK_BUF", 205.74, YC)
place("TP1", "Connector:TestPoint", "SPARK_N", 223.52, YC, fp="TestPoint:TestPoint_Pad_D1.5mm", dy=-4.445)
wire(P("R7", "2"), (228.6, YC))
glabel("SPARK_N", 228.6, YC, 0, "output")

# ---------------------------------------------------------------- 4. button, LED, wheel sensor, rows
note("ROWS, 2.54 mm pitch", 245.11, 20.32, 1.524)
place("J3", "Connector_Generic:Conn_01x06", "FLASH", 269.24, 38.1, fp=ROW6, fields="right", dx=3.81)
place("J4", "Connector_Generic:Conn_01x06", "WIRES", 269.24, 63.5, fp=ROW6, fields="right", dx=3.81)
for ref, order in (("J3", ("+3V3", "GND", "TX", "RX", "IO0", "EN")),
                   ("J4", ("LED_EXT", "GND", "BTN_EXT", "+3V3", "WHEEL_EXT", "GND"))):
    for i, net in enumerate(order, 1):
        x, y = P(ref, str(i))
        if net in ("+3V3", "GND"):
            wire((x, y), (x - 5.08, y))
            power(net, x - 5.08, y, rot=90 if net == "+3V3" else 270)
        else:
            label_at(net, (x, y), -10.16)

note("BUTTON, LED, WHEEL SENSOR", 210.82, 81.28, 1.524)
YB, YL, YW = 96.52, 115.57, 125.73
glabel("BTN_EXT", 222.25, YB, 180)
place("SW1", "Switch:SW_Push", "TS-1088", 226.06, YB + 5.08, rot=90, lcsc="C720477",
      fp="Button_Switch_SMD:SW_SPST_TS-1088-xR020", dx=3.81, dy=1.27)
R("R11", "1k", "C21190", 236.22, YB, 90, fields="above")
wire((222.25, YB), P("SW1", "2"), P("R11", "1"))
power("GND", *P("SW1", "1"))
Cap("C8", "100n", "C113803", 247.65, YB + 3.81)
wire(P("R11", "2"), P("C8", "1"), (256.54, YB))
glabel("BTN", 256.54, YB, 0, "output")
note("The pull-ups of BTN and WHEEL are inside the ESP32-S3", 210.82, 85.09)

glabel("LED", 217.17, YL, 180, "input")
R("R13", "100R", "C22775", 229.87, YL, 90)
place("LED1", "Device:LED", "KT-0805G green", 242.57, YL, rot=180, lcsc="C2297",
      fp="LED_SMD:LED_0805_2012Metric", fields="below", dx=3.81)
wire((217.17, YL), (220.98, YL), P("R13", "1"))
wire(P("R13", "2"), P("LED1", "2"))
label_stub("LED_A", 236.22, YL, up=3.81, angle=180)
wire(P("LED1", "1"), (250.19, YL))
power("GND", 250.19, YL)
R("R14", "100R", "C22775", 229.87, YL + 10.16, 90)
wire((220.98, YL), (220.98, YL + 10.16), P("R14", "1"))
wire(P("R14", "2"), (236.22, YL + 10.16))
glabel("LED_EXT", 236.22, YL + 10.16)
glabel("WHEEL_EXT", 256.54, YW + 10.16, 180)
R("R12", "1k", "C21190", 264.16, YW + 10.16, 90)
wire((256.54, YW + 10.16), P("R12", "1"))
wire(P("R12", "2"), (271.78, YW + 10.16))
glabel("WHEEL", 271.78, YW + 10.16, 0, "output")

for i, x in ((1, 256.54), (2, 269.24)):
    place(f"H{i}", "Mechanical:MountingHole", "M3", x, 152.4, fp="MountingHole:MountingHole_3.2mm_M3", dx=2.54)

note("A spark of about -150 V pulls Q1's emitter below ground (its base is on ground); the collector empties C1.\n"
     "R1 to R3 share the voltage: 133 V each at 400 V. D1 holds the emitter near +0.8 V on a positive pulse.\n"
     "C1 fills again through R5 + R6 in 0.14 to 0.46 ms, so the 1 to 4 edges of one spark become one.\n"
     "U3 makes one clean edge from that slow voltage and drives 0 to 3.3 V. Pin GPIO4 falls at the spark.\n"
     "All of this as on ../spark-sensor-esp.",
     22.86, 180.34)


# ---------------------------------------------------------------- wires
def split_and_junctions():
    """Split wires at every node lying inside a segment; junction where >= 3 ends meet."""
    segs = []
    for pl in WIRES:
        segs += [(pl[i], pl[i + 1]) for i in range(len(pl) - 1) if pl[i] != pl[i + 1]]
    pin_nodes = set(PINPOS.values())       # stacked pins (GND of the module) count once
    nodes = {p for s in segs for p in s} | pin_nodes
    out = set()
    for a, b in segs:
        assert a[0] == b[0] or a[1] == b[1], f"diagonal wire {a} {b}"
        inner = [p for p in nodes if p not in (a, b) and min(a[0], b[0]) <= p[0] <= max(a[0], b[0])
                 and min(a[1], b[1]) <= p[1] <= max(a[1], b[1])]
        pts = sorted([a, b] + inner, key=lambda p: (p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2)
        out |= {tuple(sorted(s)) for s in zip(pts, pts[1:])}
    deg = {}
    for s in out:
        for p in s:
            deg[p] = deg.get(p, 0) + 1
    for p in pin_nodes:
        if p in deg:
            deg[p] += 1
    return sorted(out), sorted(p for p, d in deg.items() if d >= 3)


segs, junctions = split_and_junctions()


# ---------------------------------------------------------------- write
def sym_text(s):
    rot_field = 90 if s["rot"] in (90, 270) else 0
    lib = LIBS[s["lib"]]
    flags = {k: (re.findall(rf"\({k} (yes|no)\)", lib) or ["yes"])[0] for k in ("in_bom", "on_board")}
    if s["ref"] == "TP1":
        flags["in_bom"] = "no"      # only copper, as its footprint says
    out = [f'(symbol (lib_id {q(s["lib"])}) (at {s["x"]} {s["y"]} {s["rot"]})'
           + (f' (mirror {s["mirror"]})' if s["mirror"] else "") + " (unit 1) (exclude_from_sim no)"
           + "".join(f" ({k} {v})" for k, v in flags.items())
           + f' (dnp no) (uuid {q(uid("sym" + s["ref"]))})']
    for k, v, x, y, hide in s["props"]:
        out.append(f'(property {q(k)} {q(v)} (at {x} {y} {rot_field}) '
                   + FONT.format(" (hide yes)" if hide else "") + ")")
    for num in lib_pins(s["lib"]):
        out.append(f'(pin {q(num)} (uuid {q(uid("pin" + s["ref"] + num))}))')
    out.append(f'(instances (project {q(PROJECT)} (path {q("/" + ROOT)} (reference {q(s["ref"])}) (unit 1))))')
    return "\n\t".join(out) + ")"


body = [f'(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid {q(ROOT)})',
        '(paper "A3")',
        f'(title_block (title "{PROJECT}") (rev "1.0") (comment 1 "Spark sensor with its own ESP32-S3, on motorcycle power. Not built or measured yet"))',
        "(lib_symbols\n" + "\n".join(LIBS[k] for k in sorted(LIBS)) + "\n)"]
body += [f"(junction (at {x} {y}) (diameter 0) (color 0 0 0 0) (uuid {q(uid(f'j{x},{y}'))}))" for x, y in junctions]
body += [f"(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) "
         f"(uuid {q(uid(f'w{a}{b}'))}))" for a, b in segs]
body += ITEMS
body += [sym_text(s) for s in SYMS]
body += ['(sheet_instances (path "/" (page "1")))', "(embedded_fonts no))"]
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(body) + "\n")

subprocess.run(["kicad-cli", "sch", "upgrade", OUT], check=True)
print("wrote", os.path.basename(OUT))
