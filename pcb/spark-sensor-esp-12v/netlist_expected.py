"""Expected netlist of spark-sensor-esp-12v, written from README.md and the data sheets, not from gen_sch.py.

What is not named here must equal ../spark-sensor-esp/netlist_expected.py: spark input, module, button, LED, rows.
LMR51606 pins (data sheet, table 5-1): 1 CB, 2 GND, 3 FB, 4 EN, 5 VIN, 6 SW.
"""
from v1 import load

OLD = load("netlist_expected")
pins = OLD.pins
LIB = "spark-sensor-esp-12v:"
GONE = "U2 J2 C3 C4".split()              # other parts now carry these names

NETS = {**OLD.NETS}
for name in ("VBUS", "Net-(J2-CC1)", "Net-(J2-CC2)"):
    del NETS[name]
for name, ps in NETS.items():
    NETS[name] = {p for p in ps if p[0] not in GONE}
NETS["+3V3"] |= pins("L1.2 R16.1 C3.1 C4.1")
NETS["GND"] |= pins("J2.A1 J2.A12 J2.B1 J2.B12 D4.2 C3.2 C4.2 C10.2 C11.2 C12.2 C13.2 U2.2 R18.2 R19.2")
NETS["USB_DM"] |= pins("J2.A7 J2.B7")
NETS["USB_DP"] |= pins("J2.A6 J2.B6")
NETS |= {
    "BTN_EXT": pins("J4.3 SW1.2 R11.1"),      # the three wires of a wheel sensor side by side: 3V3, WHL, GND
    "WHEEL_EXT": pins("J4.5 R12.1"),
    "+12V": pins("J1.3 F1.1"),
    "FUSED": pins("F1.2 D2.2"),
    "VIN": pins("D2.1 D3.1 D4.1 C10.1 C11.1 C13.1 U2.4 U2.5"),
    "SW": pins("U2.6 L1.1 C9.2"),
    "BOOT": pins("U2.1 C9.1"),
    "FB": pins("U2.3 R16.2 R17.1"),
    "FB_LOW": pins("R17.2 R18.1"),
    "VBUS": pins("J2.A4 J2.A9 J2.B4 J2.B9 U4.5 R19.1 C12.1 D3.2"),
    "Net-(J2-CC1)": pins("J2.A5 R8.1"),
    "Net-(J2-CC2)": pins("J2.B5 R9.1"),
}
OPEN = OLD.OPEN - pins("J2.A8 J2.B8")     # the socket has 14 contacts, no SBU

C1206 = "Capacitor_SMD:C_1206_3216Metric"
SOD123F = "Diode_SMD:D_SOD-123F"
C100N = ("100n", OLD.C0603, "C113803")
C10U = ("10u", OLD.C0805, "C380347")
C2U2 = ("2.2u 100V", C1206, "C577211")
PARTS = {ref: (v, f.replace("spark-sensor-esp:", LIB), c) for ref, (v, f, c) in OLD.PARTS.items()} | {
    "J1": ("BIKE", LIB + "Terminal_1x03_P5.08mm", ""),
    "J2": ("USB-C edge", "spark-sensor-esp-12v:PCBTypeC_14P_1mm_slots", ""),
    "F1": ("1A 63V", "Fuse:Fuse_1206_3216Metric", "C136343"),
    "D2": ("1N4007W", SOD123F, "C18199088"),
    "D3": ("RB160M-60", SOD123F, "C84992"),
    "D4": ("SMB10J33A", "Diode_SMD:D_SMB", "C7429895"),
    "U2": ("LMR51606Y", "Package_TO_SOT_SMD:SOT-23-6", "C22439294"),
    "L1": ("10uH", "Inductor_SMD:L_Changjiang_FNR4030S", "C167879"),
    "C2": C100N, "C6": C100N, "C8": C100N, "C9": C100N, "C10": C100N, "C12": C100N,
    "C3": C10U, "C4": C10U, "C5": C10U,
    "C7": ("1u", OLD.C0603, "C29936"),
    "C11": C2U2, "C13": C2U2,
    "R13": ("100R", OLD.R0603, "C22775"),     # one type for both; a shorted LED wire then takes 33 mA from the pin at most
    "R14": ("100R", OLD.R0603, "C22775"),
    "R16": ("100k", OLD.R0603, "C25803"),
    "R17": ("22k", OLD.R0603, "C31850"),
    "R18": ("10k", OLD.R0603, "C25804"),
    "R19": ("1k", OLD.R0603, "C21190"),
}
