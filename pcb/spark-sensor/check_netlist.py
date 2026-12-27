#!/usr/bin/env python3
"""Assert spark-sensor.net (kicad-cli sch export netlist) equals netlist_expected.py."""
import os
import re
import sys

from netlist_expected import NETS, PARTS

HERE = os.path.dirname(os.path.abspath(__file__))
text = re.sub(r"\s+", " ", open(os.path.join(HERE, "spark-sensor.net"), encoding="utf-8").read())

nets = {}
for chunk in text.split("(net (code ")[1:]:
    name = re.match(r'"\d+"\) \(name "([^"]*)"\)', chunk).group(1)
    nets[name] = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', chunk))

parts = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\) \(value "([^"]*)"\) \(footprint "([^"]*)"\)', text):
    parts[m.group(1)] = (m.group(2), m.group(3))

ok = True
for name in sorted(set(NETS) | set(nets)):
    if NETS.get(name) != nets.get(name):
        ok = False
        print(f"NET {name}: expected {sorted(NETS.get(name, []))}, got {sorted(nets.get(name, []))}")
for ref in sorted(set(PARTS) | set(parts)):
    if PARTS.get(ref) != parts.get(ref):
        ok = False
        print(f"PART {ref}: expected {PARTS.get(ref)}, got {parts.get(ref)}")
print(f"{len(nets)} nets, {len(parts)} parts:", "OK" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
