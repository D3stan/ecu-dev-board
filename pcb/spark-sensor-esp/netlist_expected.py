"""Expected netlist of spark-sensor-esp, written from README.md and the data sheets, not from gen_sch.py.

Module pins (ESP32-S3-MINI-1 data sheet, pin table): 3 = 3V3, 4 = IO0, 8 = IO4, 9 = IO5, 10 = IO6,
11 = IO7, 23 = IO19 = USB D-, 24 = IO20 = USB D+, 39 = TXD0, 40 = RXD0, 45 = EN.
"""


def pins(text):
    return {tuple(p.split(".")) for p in text.split()}


U1_GND = [1, 2, 42, 43, *range(46, 66)]
U1_USED = [3, 4, 8, 9, 10, 11, 23, 24, 39, 40, 45]

NETS = {
    # spark input
    "SPARK": pins("J1.1 R1.1"),
    "HV1": pins("R1.2 R2.1"),
    "HV2": pins("R2.2 R3.1"),
    "EMIT": pins("R3.2 R4.1 D1.2 Q1.2"),
    "COL": pins("Q1.3 C1.1 R5.1"),
    "TRIG": pins("R5.2 R6.2 U3.2"),
    "SPARK_BUF": pins("U3.4 R7.1"),
    "SPARK_N": pins("R7.2 TP1.1 U1.8"),
    # power
    "VBUS": pins("J2.A4 J2.A9 J2.B4 J2.B9 C3.1 U2.3"),
    "+3V3": pins("U2.2 C4.1 C5.1 C6.1 C2.1 U1.3 U3.5 R6.1 R10.1 R12.1 R13.1 J3.1 J4.6"),
    "GND": pins("J1.2 J2.A1 J2.A12 J2.B1 J2.B12 J2.SH R8.2 R9.2 C1.2 C2.2 C3.2 C4.2 C5.2 C6.2 C7.2 C8.2 "
                "R4.2 D1.1 Q1.1 U2.1 U3.3 SW1.1 LED1.1 J3.2 J4.2 J4.4 " + " ".join(f"U1.{n}" for n in U1_GND)),
    # USB
    "Net-(J2-CC1)": pins("J2.A5 R8.1"),
    "Net-(J2-CC2)": pins("J2.B5 R9.1"),
    "USB_DM": pins("J2.A7 J2.B7 U1.23"),
    "USB_DP": pins("J2.A6 J2.B6 U1.24"),
    # flashing row, in the order of requirement B4: 3V3, GND, TX, RX, IO0, EN
    "TX": pins("U1.39 J3.3"),
    "RX": pins("U1.40 J3.4"),
    "IO0": pins("U1.4 R12.2 J3.5"),
    "EN": pins("U1.45 R10.2 C7.1 J3.6"),
    # button GPIO5, LED GPIO6, wheel sensor GPIO7
    "BTN_EXT": pins("J4.3 SW1.2 R11.1"),
    "BTN": pins("R11.2 R13.2 C8.1 U1.9"),
    "LED": pins("U1.10 R15.1 R16.1"),
    "LED_A": pins("R15.2 LED1.2"),
    "LED_EXT": pins("R16.2 J4.1"),
    "WHEEL_EXT": pins("J4.5 R14.1"),
    "WHEEL": pins("R14.2 U1.11"),
}
# pins that must stay open: 30 of the module (strapping pins IO3, IO45, IO46 among them), SBU, NC of U3
OPEN = {("U1", str(n)) for n in range(1, 66) if n not in U1_GND + U1_USED} | pins("J2.A8 J2.B8 U3.1")

R0805 = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
ROW6 = "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical"

# ref -> (value, footprint, LCSC number or "" for parts JLCPCB does not place)
PARTS = {
    "U1": ("ESP32-S3-MINI-1-N8", "RF_Module:ESP32-S2-MINI-1", "C2913206"),
    "U2": ("TLV1117LV33", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", "C15578"),
    "U3": ("74LVC1G17", "Package_TO_SOT_SMD:SOT-23-5", "C151394"),
    "J2": ("TYPE-C-31-M-12", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12", "C165948"),
    "Q1": ("MMBT3904", "Package_TO_SOT_SMD:SOT-23", "C20526"),
    "D1": ("1N4148W", "Diode_SMD:D_SOD-123", "C81598"),
    "R1": ("3.0k", R0805, "C17661"),
    "R2": ("3.0k", R0805, "C17661"),
    "R3": ("3.0k", R0805, "C17661"),
    "R4": ("150R", R0805, "C17471"),
    "R5": ("22k", R0603, "C31850"),
    "R6": ("100k", R0603, "C25803"),
    "R7": ("1k", R0603, "C21190"),
    "R8": ("5.1k", R0603, "C23186"),
    "R9": ("5.1k", R0603, "C23186"),
    "R10": ("10k", R0603, "C25804"),
    "R11": ("1k", R0603, "C21190"),
    "R12": ("10k", R0603, "C25804"),
    "R13": ("10k", R0603, "C25804"),
    "R14": ("1k", R0603, "C21190"),
    "R15": ("47R", R0603, "C23182"),
    "R16": ("120R", R0603, "C22787"),
    "C1": ("2.2n C0G", C0805, "C28260"),
    "C2": ("100n", C0603, "C14663"),
    "C3": ("10u", C0603, "C96446"),
    "C4": ("10u", C0603, "C96446"),
    "C5": ("22u", C0805, "C45783"),
    "C6": ("100n", C0603, "C14663"),
    "C7": ("1u", C0603, "C15849"),
    "C8": ("100n", C0603, "C14663"),
    "SW1": ("TS-1088", "Button_Switch_SMD:SW_SPST_TS-1088-xR020", "C720477"),
    "LED1": ("KT-0805G green", "LED_SMD:LED_0805_2012Metric", "C2297"),
    "J1": ("SPARK", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal", ""),
    "J3": ("FLASH", ROW6, ""),
    "J4": ("WIRES", ROW6, ""),
    "TP1": ("SPARK_N", "TestPoint:TestPoint_Pad_D1.5mm", ""),
    "H1": ("M3", "MountingHole:MountingHole_3.2mm_M3", ""),
    "H2": ("M3", "MountingHole:MountingHole_3.2mm_M3", ""),
}
