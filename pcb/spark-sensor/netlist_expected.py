"""Expected netlist of spark-sensor: section 2 of pcb/spark-sensor-plan.md, plus R6 (v1.1)."""

NETS = {
    "SPARK_IN": {("J1", "1"), ("R2", "1")},
    "HV_MID": {("R2", "2"), ("R1", "1")},
    "DET_A": {("R1", "2"), ("D3", "1"), ("D1", "1"), ("Q1", "2"), ("R6", "1")},
    "ENV": {("D1", "3"), ("C1", "1"), ("R3", "1"), ("D2", "3"), ("R4", "1"), ("TP1", "1")},
    "OUT": {("R4", "2"), ("J2", "3")},
    "OUT_N": {("Q1", "3"), ("R5", "2"), ("J2", "4")},
    "+3V3": {("D2", "2"), ("C2", "1"), ("R5", "1"), ("J2", "1")},
    "GND": {("J1", "2"), ("D3", "2"), ("C1", "2"), ("R3", "2"), ("D2", "1"),
            ("C2", "2"), ("Q1", "1"), ("J2", "2"), ("R6", "2")},
    "unconnected-(D1-K-Pad2)": {("D1", "2")},
}

R0805 = "Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder"
C0805 = "Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder"
SOT23 = "Package_TO_SOT_SMD:SOT-23"

# ref -> (value, footprint); default build is variant B
PARTS = {
    "J1": ("Screw_Terminal_01x02", "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal"),
    "R2": ("2.2k", R0805),
    "R1": ("2.2k", R0805),
    "D3": ("1N4148W", "Diode_SMD:D_SOD-123"),
    "D1": ("BAT54S", SOT23),
    "C1": ("10n", C0805),
    "R3": ("470k", R0805),
    "D2": ("BAT54S", SOT23),
    "R4": ("10k", R0805),
    "C2": ("10u", C0805),
    "Q1": ("MMBT3904", SOT23),
    "R5": ("10k", R0805),
    "R6": ("47R", R0805),
    "TP1": ("TestPoint", "Connector_PinHeader_2.54mm:PinHeader_1x01_P2.54mm_Vertical"),
    "J2": ("Conn_01x04", "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"),
    "H1": ("MountingHole", "MountingHole:MountingHole_3.2mm_M3"),
    "H2": ("MountingHole", "MountingHole:MountingHole_3.2mm_M3"),
}
