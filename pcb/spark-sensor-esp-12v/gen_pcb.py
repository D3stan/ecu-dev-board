#!/usr/bin/env python3
"""Build spark-sensor-esp-12v.kicad_pcb from spark-sensor-esp-12v.net.

Run with the KiCad Python (pcbnew), from any directory:
  /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py

The method and the helpers are those of ../spark-sensor-esp/gen_pcb.py. All coordinates are in mm, board-local: x from
the left edge, y down, the antenna edge at y = -0.5, the terminal at y = 51.2, the USB edge at x = 28.
"""
import math
import os

import pcbnew

from check_netlist import read
from v1 import HERE, load

v1 = load("gen_pcb")
mm, pt, PAD_XY, OX, OY = v1.mm, v1.pt, v1.PAD_XY, v1.OX, v1.OY

NAME = "spark-sensor-esp-12v"
PCB_FILE = os.path.join(HERE, NAME + ".kicad_pcb")
LIBS = {NAME: os.path.join(HERE, NAME + ".pretty"),
        "pcb-edge-usb-c": os.path.join(HERE, "pcb-edge-usb-c", "pcb-edge-usb-c.pretty")}

pcbnew.KIID.SeedGenerator(0x12E5)  # deterministic UUIDs: same script -> same file

W, TOP, H, R_CORNER = 28.0, -0.5, 51.2, 1.0   # outline: 28 x 51.7
THICKNESS = 0.8                    # the board's edge is the USB socket
ANT = v1.ANT                       # no copper above this line: antenna zone of the module
USB = (21.8, 26.0)                 # origin of the socket: 6.2 mm from the edge
USB_HALF = 4.7                     # the footprint brings its own outline this far above and below its middle

# ref: (x, y, rotation deg). Rotation is KiCad's (counter-clockwise on screen).
PLACE = {
    "U1": (14.95, 9.75, 0),       # left pads x = 7.95, right pads x = 21.95, antenna end flush with the board edge
    # left strip, from the top
    "J4": (1.5, 6.4, 0),          # 1 LED, 2 GND, 3 BTN, 4 3V3, 5 WHL, 6 GND (19.1)
    "C5": (5.07, 5.6, 180),
    "C6": (5.4, 7.4, 180),
    "C8": (5.4, 9.45, 180),
    "R11": (5.4, 11.03, 0),
    "R14": (5.4, 12.6, 180),
    "R13": (5.4, 14.18, 180),
    "LED1": (5.2, 16.0, 180),
    "R12": (5.4, 17.8, 0),
    # right strip, as on ../spark-sensor-esp
    "C7": (23.65, 7.3, 270),
    "R10": (23.65, 17.2, 90),
    "R15": (23.65, 13.9, 90),
    "J3": (26.35, 19.1, 180),     # 1 3V3 (19.1), 2 GND, 3 TX, 4 RX, 5 IO0, 6 EN (6.4)
    # USB
    "J2": (*USB, 0),
    "U4": (16.25, 22.45, 90),      # below, from the left: 1 D-, 2 GND, 3 D+; above: 6 D-, 5 VBUS, 4 D+
    "R19": (19.6, 21.3, 0),
    "R9": (19.6, 22.95, 180),
    "C12": (17.6, 27.5, 180),
    "D3": (17.36, 29.6, 0),
    "R8": (20.4, 29.7, 270),
    # supply: terminal, fuse, D2, then the node VIN with D4 below and the converter above
    "J1": (2.8, 46.4, 0),         # 1 SPARK (2.8), 2 GND (7.88), 3 +12V (12.96), wires enter at y = 51.2
    "F1": (12.4, 38.2, 0),
    "D2": (18.0, 39.24, 180),
    "D4": (18.35, 44.85, 270),
    "C13": (18.35, 49.8, 0),
    "C10": (21.1, 39.6, 270),
    "C11": (23.1, 40.5, 270),
    "U2": (19.6, 35.9, 270),      # above, from the left: 3 FB, 2 GND, 1 CB; below: 4 EN, 5 VIN, 6 SW
    "C9": (22.15, 35.0, 270),
    "L1": (25.3, 35.5, 0),
    "C3": (26.05, 38.95, 180),
    "C4": (26.05, 41.0, 180),
    "R16": (16.9, 33.9, 270),
    "R17": (16.15, 36.3, 180),
    "R18": (13.1, 35.9, 180),
    # spark input: the high voltage stays in the column at the left edge
    "R1": (2.65, 37.5, 90),
    "R2": (2.65, 33.7, 90),
    "R3": (2.65, 29.9, 90),
    "R4": (6.2, 28.9, 0),
    "D1": (6.15, 30.9, 180),
    "Q1": (6.3, 33.9, 270),
    "C1": (9.7, 33.4, 270),
    "R5": (9.35, 30.6, 0),
    "R6": (12.6, 28.4, 180),
    "U3": (13.0, 31.0, 0),
    "C2": (14.4, 26.85, 0),
    "R7": (12.3, 33.9, 180),
    "TP1": (11.3, 26.3, 0),
    "SW1": (10.6, 22.75, 180),
    "H1": (3.6, 24.45, 0),
    "H2": (24.4, 47.6, 0),
}
REF_POS = {"R4": (6.2, 27.3, 0)}       # the part to change when the trigger level must move
REF_H = 0.8

W_HV, W_SIG, W_PWR = 0.4, 0.25, 0.5
# net: list of (layer, width, [points]) polylines. A point is "REF.PAD" (pad centre) or (x, y),
# where x or y may also be "REF.PAD" to take that coordinate from the pad.
TRACKS = {
    # ---- spark input
    "SPARK": [("F", W_HV, ["J1.1", "R1.1"])],
    "HV1": [("F", W_HV, ["R1.2", "R2.1"])],
    "HV2": [("F", W_HV, ["R2.2", "R3.1"])],
    "EMIT": [("F", W_HV, ["R3.2", "R4.1", ("D1.2", "R4.1"), "D1.2", (5.35, 31.5), "Q1.2"])],
    "COL": [("F", W_SIG, ["Q1.3", (7.7, "Q1.3"), (8.5, 34.04), (8.5, 32.9), (8.95, "C1.1"), "C1.1"]),
            ("F", W_SIG, ["C1.1", ("R5.1", 31.28), "R5.1"])],
    "TRIG": [("F", W_SIG, ["R5.2", (10.57, "U3.2"), "U3.2"]),
             ("F", W_SIG, ["R5.2", ("R5.2", 30.01), "R6.2"])],
    "SPARK_BUF": [("F", W_SIG, ["U3.4", (14.14, 32.88), "R7.1"])],
    "SPARK_N": [("F", W_SIG, ["R7.2", (11.48, 35.0)]),
                ("B", W_SIG, [(11.48, 35.0), (12.8, 33.68), (12.8, 24.9), (9.1, 21.2), (9.1, "U1.8")]),
                ("F", W_SIG, [(12.8, 25.55), (12.05, 26.3), "TP1.1"]),
                ("F", W_SIG, [(9.1, "U1.8"), "U1.8"])],
    # ---- 12 V
    "+12V": [("F", 1.5, ["J1.3", ("J1.3", 41.2), (11.2, 39.6)]), ("F", 1.2, [(11.2, 39.6), "F1.1"])],
    "FUSED": [("F", 1.0, ["F1.2", (14.6, "F1.2"), (15.64, "D2.2"), "D2.2"])],
    "VIN": [("F", W_PWR, ["D3.1", ("D3.1", 30.75)]),
            ("B", W_PWR, [("D3.1", 30.75), (16.6, 31.15), (16.6, 42.2)]),
            ("F", 0.8, [(16.55, 42.2), (16.55, 49.4)])],
    "SW": [("F", 0.9, ["U2.6", (20.65, 36.98), (23.8, 36.98)]), ("F", 0.8, ["C9.2", ("C9.2", 36.9)])],
    "BOOT": [("F", 0.3, ["U2.1", (21.6, "U2.1"), "C9.1"])],
    "FB": [("F", W_SIG, ["U2.3", "R16.2", ("R17.1", "R17.1")])],
    "FB_LOW": [("F", W_SIG, ["R17.2", (14.93, 35.9), "R18.1"])],
    # ---- 3.3 V: from the coil along y = 32, under the USB lines on the back, to the module and the rows
    "+3V3": [("F", 1.0, [(26.8, 34.0), (26.8, 33.2), (25.6, 32.0), (15.6, 32.0)]),
             ("F", W_SIG, ["R16.1", ("R16.1", 32.0)]),
             ("B", 0.6, [(15.6, 32.6), (15.6, 32.0), (14.3, 30.7), (14.3, 21.1), (13.7, 20.5), (10.85, 20.5), (10.25, 19.9), (10.25, 9.0),
                         (9.3, "U1.3")]),
             ("B", 0.6, [(14.3, 21.1), (14.9, 20.5), (24.95, 20.5), "J3.1"]),
             ("F", 0.4, [(9.3, "U1.3"), "U1.3"]),
             ("F", 0.4, ["U1.3", (6.6, "U1.3"), "C6.1"]), ("F", W_PWR, ["C6.1", "C5.1"]),
             ("F", 0.4, ["C6.1", (5.5, 8.25)]),
             ("B", 0.4, [(5.5, 8.25), (5.5, 13.0), (4.48, "J4.4"), "J4.4"]),
             ("F", 0.3, [(14.3, 28.4), "R6.1", ("C2.1", 28.1), "C2.1"]),
             ("F", 0.3, [(14.3, 28.4), ("U3.5", 28.8), "U3.5"]),
             ("F", W_SIG, ["R10.1", (24.725, 19.1), "J3.1"]),
             ("F", W_SIG, ["R10.1", (22.75, 17.125), (22.75, 15.625), "R15.1"])],
    # ---- USB. Both faces of the tongue carry each line; D+ joins at x = 21.1, D- at x = 20.2. No via and no bend
    # right of x = 21.8: the silkscreen there keeps the ground springs of the plug off straight tracks
    "VBUS": [("F", 0.25, ["J2.A9", (21.75, "J2.A9"), (21.5, 24.5)]),
             ("B", 0.25, ["J2.B4", (21.75, "J2.B4"), (21.5, 24.5)]),
             ("F", 0.4, [(21.5, 24.5), (21.4, 24.6), (19.4, 24.6), (19.0, 25.0), (19.0, 28.0), "D3.2"]),
             ("F", 0.25, ["J2.A4", (21.75, "J2.A4"), (21.5, 27.5)]),
             ("B", 0.25, ["J2.B9", (21.75, "J2.B9"), (21.5, 27.5)]),
             ("F", 0.4, [(21.5, 27.5), "C12.1"]),
             ("F", 0.3, [(19.0, 25.0), (17.95, 23.95), (17.95, 21.9), (18.55, "R19.1"), "R19.1"]),
             ("B", 0.3, [(18.1, 21.9), (17.6, 22.4), (16.25, 22.4)]), ("F", 0.3, [(16.25, 22.4), "U4.5"])],
    "Net-(J2-CC1)": [("F", 0.2, ["J2.A5", (21.6, "J2.A5"), (21.5, 26.85), (19.75, 26.85)]),
                     ("B", 0.2, [(19.75, 26.85), (19.75, 28.05), (20.0, 28.3)]),
                     ("F", 0.2, [(20.0, 28.3), "R8.1"])],
    "Net-(J2-CC2)": [("B", 0.2, ["J2.B5", (21.3, "J2.B5"), (20.6, 24.55), (20.6, 23.95)]),
                     ("F", 0.2, [(20.6, 23.95), (20.6, 23.5), "R9.1"])],
    "USB_DP": [("F", 0.2, ["J2.A6", (21.35, "J2.A6"), (21.1, 26.0)]),
               ("B", 0.2, ["J2.B6", (21.35, "J2.B6"), (21.1, 26.0), (20.5, 25.4), (18.6, 25.4), (18.2, 25.3)]),
               ("F", 0.2, [(18.2, 25.3), (17.2, 24.3), "U4.3", "U4.4", (17.2, 20.9), (16.6, 20.3), (16.1, 20.3),
                           (15.8, 20.0), "U1.24"])],
    "USB_DM": [("F", 0.2, ["J2.A7", (21.75, "J2.A7"), (21.45, 25.45), (20.75, 25.45), (20.2, 26.0)]),
               ("B", 0.2, ["J2.B7", (21.75, "J2.B7"), (21.45, 26.55), (20.75, 26.55), (20.2, 26.0), (18.6, 26.0), (18.2, 26.05)]),
               ("F", 0.2, [(18.2, 26.05), (16.95, 26.05), (15.3, 24.4), "U4.1", "U4.6", (14.95, 20.9), "U1.23"])],
    # ---- flashing row
    "TX": [("F", W_SIG, ["U1.39", (22.3, "U1.39"), (22.85, 12.0)]), ("B", W_SIG, [(22.85, 12.0), (24.87, "J3.3"), "J3.3"])],
    "RX": [("F", W_SIG, ["U1.40", (22.85, "U1.40")]), ("B", W_SIG, [(22.85, "U1.40"), (23.73, "J3.4"), "J3.4"])],
    "IO0": [("F", W_SIG, ["U1.4", (20.4, "U1.4")]), ("B", W_SIG, [(20.4, "U1.4"), (26.16, "U1.4"), "J3.5"]),
            ("F", W_SIG, ["R15.2", ("R15.2", 10.0)]), ("B", W_SIG, [("R15.2", 10.0), ("R15.2", "U1.4")])],
    "EN": [("F", W_SIG, ["U1.45", (23.525, "U1.45"), "C7.1"]),
           ("F", W_SIG, ["C7.1", (26.125, "C7.1"), "J3.6"]),
           ("F", W_SIG, [(24.65, "C7.1"), (24.65, 15.375), "R10.2"])],
    # ---- button, LED, wheel sensor
    "BTN": [("F", W_SIG, ["U1.9", (7.1, "U1.9"), (7.1, "R11.2"), "R11.2"]),
            ("F", W_SIG, [(7.1, "R11.2"), (7.1, "C8.1"), "C8.1"])],
    "BTN_EXT": [("F", W_SIG, ["R11.1", (4.2, "R11.1"), (3.75, "J4.3"), "J4.3"]),
                ("F", W_SIG, [(3.05, "J4.3"), (3.05, 19.6), (3.65, 20.2), (7.6, 20.2), (8.37, 20.97), "SW1.2"])],
    "LED": [("F", W_SIG, ["U1.10", (6.4, "U1.10"), "R13.1"]), ("F", W_SIG, ["R13.1", "R14.1"])],
    "LED_EXT": [("F", W_SIG, ["R14.2", (3.8, "R14.2")]),
                ("B", W_SIG, [(3.8, "R14.2"), (3.2, 12.0), (3.2, 8.1), "J4.1"])],
    "LED_A": [("F", W_SIG, ["R13.2", (4.26, 14.5), "LED1.2"])],
    "WHEEL": [("F", W_SIG, ["U1.11", (7.1, "U1.11"), (7.1, 16.92), "R12.2"])],
    "WHEEL_EXT": [("F", W_SIG, ["R12.1", (3.8, "R12.1")]), ("B", W_SIG, [(3.8, "R12.1"), (2.56, "J4.5"), "J4.5"])],
    # ---- short ground tracks, the zones do the rest
    "GND": [("F", 0.4, ["C10.2", ("C10.2", 41.6)]), ("F", 0.3, ["U4.2", (16.25, 24.45)]),
            ("F", 0.3, ["U1.63", (6.9, "U1.63")]), ("F", 0.4, ["LED1.1", (5.2, "LED1.1")]),
            ("F", 0.25, [(21.73, 28.4), (21.35, 28.4)]), ("F", 0.25, [(21.73, 23.6), (21.35, 23.6)]),
            ("B", 0.25, [(21.73, 28.4), (21.35, 28.4)]), ("B", 0.25, [(21.73, 23.6), (21.35, 23.6)])],
}
# net: (x, y) or (x, y, diameter); drill is always 0.3
VIAS = {
    "SPARK_N": [(11.48, 35.0, 0.5), (12.8, 25.55, 0.5), (9.1, "U1.8")],
    "VIN": [("D3.1", 30.75), (16.6, 41.4), (16.6, 42.2)],
    "+3V3": [(15.6, 31.85, 0.5), (15.6, 32.6, 0.5), (9.3, "U1.3"), (5.5, 8.25, 0.5), (14.3, 28.4)],
    "VBUS": [(21.5, 24.5, 0.5), (21.5, 27.5, 0.5), (18.1, 21.9, 0.5), (16.25, 22.4, 0.5)],
    "Net-(J2-CC1)": [(19.75, 26.85, 0.5), (20.0, 28.3, 0.5)],
    "Net-(J2-CC2)": [(20.6, 23.95, 0.5)],
    "USB_DP": [(21.1, 26.0, 0.5), (18.2, 25.3, 0.5)],
    "USB_DM": [(20.2, 26.0, 0.5), (18.2, 26.05, 0.5)],
    "TX": [(22.85, 12.0)],
    "RX": [(22.85, "U1.40")],
    "IO0": [(20.4, "U1.4"), ("R15.2", 10.0)],
    "LED_EXT": [(3.8, "R14.2", 0.5)],
    "WHEEL_EXT": [(3.8, "R12.1", 0.5)],
    "GND": [
        # converter: under and above U2, at its capacitors, at D4
        (19.6, 35.9, 0.5), (19.0, 33.35), (19.8, 33.35), (21.1, 41.6), (20.4, 41.2, 0.5), (22.3, 43.3), (23.6, 43.3),
        (24.3, 40.0, 0.5), (17.75, 48.6, 0.5), (18.95, 48.6, 0.5), (20.35, 47.0), (20.35, 46.0), (21.3, 50.2),
        # USB
        (16.25, 24.45, 0.5), (21.0, 22.1, 0.5), (19.6, 22.1, 0.5), (21.35, 28.4, 0.5), (21.35, 23.6, 0.5), (15.6, 28.2, 0.5),
        # spark input
        (8.6, 28.9), (7.2, 31.8, 0.5), (9.7, 35.7), (11.2, 32.6, 0.5), (11.4, 36.6), (16.0, 25.9, 0.5),
        # left strip
        (3.9, 6.75, 0.5), (3.9, 8.9, 0.5), (6.9, "U1.63", 0.5), (5.2, 16.0, 0.5),
        # under the module, between the nine pads of its ground pad, and around them
        (14.125, 11.475, 0.5), (15.775, 11.475, 0.5), (14.125, 13.125, 0.5), (15.775, 13.125, 0.5),
        (11.4, 10.6), (18.5, 10.6), (11.4, 14.0), (18.5, 14.0), (18.5, 17.0), (12.5, 16.6), (20.0, 12.5),
        # along the edge of the antenna zone
        (10.0, 6.6), (12.5, 6.6), (15.0, 6.6), (17.5, 6.6), (20.0, 6.6), (27.15, 5.2), (27.15, 7.67),
        # stitching
        (5.0, 41.0), (10.2, 42.0), (5.0, 50.0), (10.3, 50.0), (15.0, 43.5), (15.0, 48.0), (6.0, 37.5), (9.0, 38.5),
        (24.9, 31.0, 0.5), (27.2, 31.5, 0.5), (27.1, 43.0), (26.9, 21.0, 0.5),
    ],
}
# copper areas that win over ground: (net, layer, corners)
POURS = [
    ("VIN", "F", [(16.1, 43.2), (16.1, 40.6), (18.4, 40.6), (18.4, 38.3), (18.2, 38.1), (18.2, 36.5), (20.0, 36.5), (20.0, 38.1),
                  (23.7, 38.1), (23.7, 39.8), (20.2, 39.8), (20.2, 43.2)]),
    ("+3V3", "F", [(26.1, 33.4), (27.5, 33.4), (27.5, 41.8), (26.35, 41.8), (26.35, 37.6), (26.1, 37.6)]),
]

SILK_H = 1.0
TEXTS = [
    ("F", "SPARK", 2.95, 39.9, 1.0, 0, "c"),
    ("F", "GND", 7.73, 39.9, 1.0, 0, "c"),
    ("F", "+12V", 12.6, 40.1, 1.0, 0, "c"),
    ("F", "OUT", 9.0, 26.3, SILK_H, 0, "c"),
]
J4_TEXT = ("LED", "GND", "BTN", "3V3", "WHL", "GND")
J3_TEXT = ("3V3", "GND", "TX", "RX", "IO0", "EN")
TEXTS += [("F", t, 24.87, 19.1 - 2.54 * i, SILK_H, 90, "c") for i, t in enumerate(J3_TEXT)]
TEXTS += [("F", t, 3.05, 6.4 + 2.54 * i, SILK_H, 90, "c") for i, t in enumerate(J4_TEXT)]
TEXTS += [("B", t, 24.4, 19.1 - 2.54 * i, SILK_H, 0, "l") for i, t in enumerate(J3_TEXT)]
TEXTS += [("B", t, 3.3, 6.4 + 2.54 * i, SILK_H, 0, "r") for i, t in enumerate(J4_TEXT)]
TEXTS += [
    ("B", "SPARK", 3.2, 43.4, 1.0, 0, "c"),
    ("B", "GND", 7.73, 43.4, 1.0, 0, "c"),
    ("B", "+12V", 12.81, 43.4, 1.0, 0, "c"),
    ("B", "spark-sensor-esp-12v", 12.0, 36.8, SILK_H, 0, "c"),
    ("B", "v1.0", 12.0, 38.2, SILK_H, 0, "c"),
    ("B", "+12V: switched, 1 A fuse", 12.3, 39.7, SILK_H, 0, "c"),
    ("B", "One ground wire only", 12.3, 41.1, SILK_H, 0, "c"),
]


def add_outline(board):
    """Rounded rectangle, open at the right edge where the USB footprint brings its own piece."""
    r, e, t, y0, y1 = R_CORNER, pcbnew.Edge_Cuts, TOP, USB[1] - USB_HALF, USB[1] + USB_HALF
    for a, b in (((r, t), (W - r, t)), ((W, t + r), (W, y0)), ((W, y1), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, t + r))):
        v1.add_poly_shape(board, e, [a, b], 0.1)
    k = r * (1 - math.sqrt(0.5))
    for start, mid, end in [((W - r, t), (W - k, t + k), (W, t + r)), ((W, H - r), (W - k, H - k), (W - r, H)),
                            ((r, H), (k, H - k), (0, H - r)), ((0, t + r), (k, t + k), (r, t))]:
        a = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        a.SetArcGeometry(mm(*start), mm(*mid), mm(*end))
        a.SetLayer(e)
        a.SetWidth(pcbnew.FromMM(0.1))
        board.Add(a)


def main():
    net_pins, comps = read()
    pins = {pin: name for name, ps in net_pins.items() for pin in ps}
    assert set(comps) == set(PLACE), (set(comps) ^ set(PLACE))
    if os.path.exists(PCB_FILE):
        os.remove(PCB_FILE)
    board = pcbnew.CreateEmptyBoard()      # not NewBoard(): it rewrites the .kicad_pro
    board.GetDesignSettings().SetBoardThickness(pcbnew.FromMM(THICKNESS))

    nets = {}
    for name in sorted(set(pins.values())):
        nets[name] = pcbnew.NETINFO_ITEM(board, name)
        board.Add(nets[name])
    add_outline(board)

    for ref in sorted(comps):
        c = comps[ref]
        lib, name = c["fpid"].split(":", 1)
        fp = pcbnew.FootprintLoad(LIBS.get(lib, os.path.join(v1.FP_DIR, lib + ".pretty")), name)
        assert fp is not None, c["fpid"]
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref)
        fp.SetValue(c["value"])
        fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
        fp.SetSheetname("/")
        fp.SetSheetfile(NAME + ".kicad_sch")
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
        rt.SetTextThickness(pcbnew.FromMM(v1.SILK_T))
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
        v1.add_zone(board, [(0, ANT), (W, ANT), (W, H), (0, H)], nets["GND"], layer)
    for net, layer, pts in POURS:
        v1.add_zone(board, pts, nets[net], pcbnew.F_Cu if layer == "F" else pcbnew.B_Cu, priority=1)
    v1.add_zone(board, [(0, TOP), (W, TOP), (W, ANT), (0, ANT)])
    for ref in ("H1", "H2"):
        x, y, _ = PLACE[ref]
        v1.add_zone(board, v1.circle_pts(x, y, v1.HOLE_KEEPOUT_D / 2))

    for args in TEXTS:
        v1.add_text(board, *args)
    v1.add_rsp_logo(board, cx=13.0, cy=30.5, scale=0.37)

    board.BuildConnectivity()
    assert pcbnew.SaveBoard(PCB_FILE, board, True)  # True: leave the .kicad_pro untouched
    print("saved", os.path.basename(PCB_FILE))


if __name__ == "__main__":
    main()
