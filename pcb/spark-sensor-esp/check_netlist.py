#!/usr/bin/env python3
"""Assert spark-sensor-esp.net (kicad-cli sch export netlist) equals netlist_expected.py."""
import os
import re
import sys

from netlist_expected import NETS, OPEN, PARTS

HERE = os.path.dirname(os.path.abspath(__file__))


def read(path=os.path.join(HERE, "spark-sensor-esp.net")):
    """nets: name -> {(ref, pin)}, parts: ref -> dict(value, fpid, uuid, lcsc)."""
    text = re.sub(r"\s+", " ", open(path, encoding="utf-8").read())
    nets = {}
    for chunk in text.split("(net (code ")[1:]:
        name = re.match(r'"\d+"\) \(name "([^"]*)"\)', chunk).group(1)
        nets[name] = set(re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', chunk))
    parts = {}
    for m in re.finditer(r'\(comp \(ref "([^"]+)"\) \(value "([^"]*)"\) \(footprint "([^"]*)"\)(.*?)'
                         r'\(tstamps "([0-9a-f-]+)"\)', text):
        ref, value, fpid, body, uuid = m.groups()
        lcsc = re.search(r'\(field \(name "LCSC"\) "([^"]*)"\)', body)
        parts[ref] = dict(value=value, fpid=fpid, uuid=uuid, lcsc=lcsc.group(1) if lcsc else "")
    return nets, parts


def main():
    nets, parts = read()
    bad = 0
    single = {n: p for n, p in nets.items() if n.startswith("unconnected-")}
    opened = {x for p in single.values() for x in p}
    named = {n: p for n, p in nets.items() if n not in single}
    if opened != OPEN or any(len(p) != 1 for p in single.values()):
        bad += 1
        print(f"OPEN PINS: missing {sorted(OPEN - opened)}, extra {sorted(opened - OPEN)}")
    for name in sorted(set(NETS) | set(named)):
        if NETS.get(name) != named.get(name):
            bad += 1
            print(f"NET {name}: missing {sorted(NETS.get(name, set()) - named.get(name, set()))}, "
                  f"extra {sorted(named.get(name, set()) - NETS.get(name, set()))}")
    got = {r: (p["value"], p["fpid"], p["lcsc"]) for r, p in parts.items()}
    for ref in sorted(set(PARTS) | set(got)):
        if PARTS.get(ref) != got.get(ref):
            bad += 1
            print(f"PART {ref}: expected {PARTS.get(ref)}, got {got.get(ref)}")
    print(f"{len(named)} nets, {len(opened)} open pins, {len(got)} parts:", "MISMATCH" if bad else "OK")
    return bad


if __name__ == "__main__":
    sys.exit(bool(main()))
