#!/usr/bin/env python3
"""Simulate the spark input of spark-sensor-esp.

    python3 sim/simulate.py           every table quoted in the README
    python3 sim/simulate.py --check   the same runs as pass/fail, exit code 1 on a failure

Nothing here is measured. Assumptions that matter:
- The spark is a fast front (1 us) that falls to 0 V in 20 us, or half a sine of 20 us. The bench only
  showed "about -150 V for about 20 us", so tables that depend on the shape show both.
- A spike of the burst is 2 us wide at its foot, 0.5 us of it the front. The bench did not record the width, and it
  matters: one table goes up to 10 us.
- Q1 is the common public 2N3904 SPICE model, D1 the 1N4148 one. A given part differs a little.
- The Schmitt gate is a switch at the data sheet's thresholds, scaled from 3.0 V to 3.3 V. The data sheet gives only
  limits; "typical" is the middle between them.
"""
import itertools
import math
import sys

from ngspice import run

VDD = 3.3
# 74LVC1G17 (Diodes Inc. DS35124, 3.0 V row x 1.1): upper and lower threshold, as (lowest, middle, highest)
VT_UP, VT_DOWN = (1.65, 1.925, 2.20), (0.88, 1.155, 1.43)
R1 = 3000          # each of the three series resistors
R_E = 150          # R4, sets the trigger level
C1 = 2.2e-9        # C0G
R_PULL, R_FILT = 100e3, 22e3

MODELS = """
.model qn npn(is=6.734f bf=416.4 vaf=74.03 ikf=66.78m ise=6.734f ne=1.259 br=0.7371 cjc=3.638p
+ mjc=0.3085 vjc=0.75 cje=4.493p mje=0.2593 vje=0.75 tf=301.2p tr=239.5n itf=0.4 vtf=4 xtf=2 rb=10
+ eg=1.11 xti=3 xtb=1.5)
.model dn d(is=2.52n rs=0.568 n=1.752 cjo=4p m=0.4 tt=20n bv=100 ibv=100u)
.model clamp d(is=1e-14 rs=20 cjo=1p)
"""


def spark(t, v, shape="fast"):
    """Points of one pulse that starts at t seconds."""
    if shape == "fast":
        return [(t, 0), (t + 1e-6, v), (t + 20e-6, 0)]
    if shape == "sine":
        return [(t + 20e-6 * i / 20, v * math.sin(math.pi * i / 20)) for i in range(21)]
    if shape == "square":
        return [(t, 0), (t + 0.5e-6, v), (t + 20e-6, v), (t + 20.5e-6, 0)]
    raise ValueError(shape)


def ringing(t, v):
    """The worst spark of the bench: four falling edges within 0.13 ms."""
    return [p for dt, k in ((0, 1), (40e-6, .8), (85e-6, .7), (130e-6, .6)) for p in spark(t + dt, v * k)]


def burst(t, v, width=2e-6, flat=False):
    """100 spikes, 25 us apart: the closest spacing the bench recorded. width is at the foot; pointed or flat on top."""
    one = [(0, 0), (0.5e-6, v)] + ([(width - 0.5e-6, v)] if flat else []) + [(width, 0)]
    return [(t + i * 25e-6 + dt, x) for i in range(100) for dt, x in one]


def simulate(points, stop, front="gate", c=C1, rs=3 * R1, re=R_E, temp=25, vdd=VDD,
             up=VT_UP[1], down=VT_DOWN[1], leak=0.0, pull=R_PULL, d1=True, step=None):
    """front: 'gate' this board, 'plain' collector through 1k straight to the pin like v1 (10k pull-up)."""
    pts = [(0, points[0][1] if points[0][0] <= 0 else 0)]
    for t, v in points:
        if t > pts[-1][0]:
            pts.append((t, v))
    pwl = "\n+ ".join(f"{t:.9g} {v:.6g}" for t, v in pts)
    net = [f"spark input\nvs spark 0 pwl({pwl})", f"r1 spark a {rs / 3}\nr2 a b {rs / 3}\nr3 b e {rs / 3}",
           "q1 col 0 e qn", f"vdd vdd 0 {vdd}", "cp e 0 5p", "cc col 0 5p"]
    if re:
        net.append(f"re e 0 {re}")
    if d1:
        net.append("d1 e 0 dn")
    if c:
        net.append(f"c1 col 0 {c}")
    if front == "gate":
        net += [f"rf col g {R_FILT}", f"rp vdd g {pull}", "cg g 0 6p", f"il g 0 {leak}", "dg 0 g clamp"]
        if vdd > 1:
            mid, half = (up + down) / 2, (up - down) / 2
            net += [f"s1 vdd y g 0 sh\ns2 y 0 g 0 sl", f".model sh sw(vt={mid} vh={half} ron=25 roff=1e9)",
                    # the low switch is the same one, open when the high one is closed
                    f".model sl sw(vt={mid} vh={half} ron=1e9 roff=25)"]
        else:
            net.append("ry y 0 330k")      # unpowered: 10 uA at 3.3 V is the data sheet's worst leakage
        net.append("ro y pin 1k")
    else:
        net += [f"rp vdd col {pull}", "ro col pin 1k"]
    net += ["ri vdd pin 45k", "cpin pin 0 8p", "dp1 pin vdd clamp\ndp2 0 pin clamp"]   # inside the ESP32-S3
    step = step or min(1e-6, stop / 2000)
    text = "\n".join(net) + MODELS + f".temp {temp}\n.options method=gear reltol=1e-3\n.tran {step} {stop} 0 {step}\n.end"
    r = run(text, ["pin", "col", "e", "g", "y"] if front == "gate" else ["pin", "col", "e"])
    return r


def edges(r, name="pin", level=VDD / 2, falling=True):
    t, v = r["time"], r[name]
    out = []
    for i in range(1, len(v)):
        a, b = v[i - 1], v[i]
        if (a > level >= b) if falling else (a < level <= b):
            out.append(t[i - 1] + (t[i] - t[i - 1]) * (a - level) / (a - b))
    return out


T0 = 20e-6


def first_edge(v, shape="fast", **kw):
    """Delay of the first falling edge after the start of the spark, in us, or None."""
    e = edges(simulate(spark(T0, v, shape), 60e-6, step=0.05e-6, **kw))
    return (e[0] - T0) * 1e6 if e else None


def trigger(shape="fast", **kw):
    """Weakest pulse that still gives an edge, in V."""
    lo, hi = 0.5, 400.0
    while hi - lo > 0.25:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if first_edge(-m, shape, **kw) else (m, hi)
    return -hi


def burst_limit(width=2e-6, flat=False, **kw):
    """Weakest burst that gives an edge, in V. C1 adds the spikes up, so it is not the level of one spike."""
    lo, hi = 5.0, 400.0
    while hi - lo > 0.5:
        m = (lo + hi) / 2
        lo, hi = (lo, m) if edges(simulate(burst(T0, -m, width, flat), 2.6e-3, **kw)) else (m, hi)
    return -hi


def hold(v=-150, **kw):
    """How long the pin stays low after one spark, in us."""
    r = simulate(spark(T0, v), 2e-3, **kw)
    f, u = edges(r), edges(r, falling=False)
    return (u[0] - f[0]) * 1e6


def corners():
    """Parts and gate at their limits: C1 5 %, resistors 1 % (small, so only R4 and the pull-up move)."""
    for c, r, p, u, d, leak in itertools.product((.95, 1.05), (.99, 1.01), (.99, 1.01),
                                                 (VT_UP[0], VT_UP[2]), (VT_DOWN[0], VT_DOWN[2]), (-5e-6, 5e-6)):
        yield dict(c=C1 * c, re=R_E * r, pull=R_PULL * p, up=u, down=d, leak=leak)


V1 = dict(front="plain", c=0, rs=4400, re=47, pull=10e3, d1=False)
OPTIONS = [("v1 with 47 ohm: 10k pull-up, no capacitor, no gate", V1)] + [
    (f"this board, C1 = {n}", dict(c=c)) for n, c in
    (("none", 0), ("1 nF", 1e-9), ("2.2 nF", 2.2e-9), ("4.7 nF", 4.7e-9), ("10 nF", 10e-9))]
SPARKS = (-80, -150, -300, -400)


def fmt(x, n=2):
    return "none" if x is None else f"{x:.{n}f}"


def table(title, head, rows):
    print(f"\n### {title}\n\n| {' | '.join(head)} |\n|{'---|' * len(head)}")
    for r in rows:
        print("| " + " | ".join(str(x) for x in r) + " |")


def stress():
    """name, source points, extra settings. Every one is a thing B7 or the bench asks for."""
    sq = lambda v: spark(T0, v, "square")
    return [
        ("spark -150 V", spark(T0, -150), {}),
        ("spark -400 V, 20 us flat", sq(-400), {}),
        ("spark -80 V", spark(T0, -80), {}),
        ("burst to -25 V, 2 us spikes", burst(T0, -25), {}),
        ("burst to -40 V, 2 us spikes", burst(T0, -40), {}),
        ("burst to -40 V, 2 us spikes, 85 C", burst(T0, -40), dict(temp=85)),
        ("burst to -25 V, 10 us flat spikes, 85 C", burst(T0, -25, 10e-6, True), dict(temp=85)),
        ("+150 V, 20 us flat (also: wires swapped)", sq(150), {}),
        ("+400 V, 20 us flat (also: wires swapped)", sq(400), {}),
        ("+15 V DC", [(0, 15), (1, 15)], {}),
        ("-15 V DC", [(0, -15), (1, -15)], {}),
        ("-400 V, board without power", sq(-400), dict(vdd=0)),
        ("+400 V, board without power", sq(400), dict(vdd=0)),
    ]


def stress_rows():
    rows = []
    for name, pts, kw in stress():
        r = simulate(pts, 2.5e-3 if "burst" in name else 100e-6, **kw)
        amps = max(abs(y - p) for y, p in zip(r["y"], r["pin"])) / 1000        # through R7, 1k
        rows.append((name, len(edges(r)), min(r["e"]), max(r["e"]), min(r["col"]), min(r["g"]),
                     min(r["pin"]), max(r["pin"]), amps * 1e3))
    return rows


def ride(period, v, n, extra=()):
    pts = []
    for i in range(n):
        pts += ringing(T0 + i * period, v)
        pts += [(t + i * period, x) for t, x in extra]
    r = simulate(sorted(pts, key=lambda p: p[0]), T0 + n * period, step=2e-6)
    return edges(r)


def resistor_load(volts, n=3, ohm=R1, width=20e-6, rate=250):
    v = volts / n
    return dict(volts=v, peak=v * v / ohm, energy=v * v / ohm * width, mean=v * v / ohm * width * rate)


def tables():
    table("Options: delay of the first edge, and how long the pin stays low",
          ["Front end", *(f"{v} V" for v in SPARKS), "spread -80 to -400 V", "low after -150 V", "edges, 4-edge spark"],
          [(n, *(fmt(x) for x in d), fmt(None if None in d else max(d) - min(d)), fmt(hold(**k), 0),
            len(edges(simulate(ringing(T0, -150), 1.5e-3, **k))))
           for n, k in OPTIONS for d in [[first_edge(v, **k) for v in SPARKS]]])
    table("This board: delay of the first edge in us, by shape and temperature",
          ["Shape", "Temperature", *(f"{v} V" for v in SPARKS)],
          [(s, f"{t} C", *(fmt(first_edge(v, s, temp=t)) for v in SPARKS))
           for s in ("fast", "sine") for t in (0, 25, 85)])
    lo_hi = {v: [first_edge(v, **k) for k in corners()] for v in SPARKS}
    table("This board: delay with every part and the gate at its limits, 25 C, fast front",
          ["Spark", "shortest", "longest"], [(f"{v} V", fmt(min(d)), fmt(max(d))) for v, d in lo_hi.items()])
    h = [hold(temp=t, **k) for t in (0, 85) for k in corners()]
    print(f"\nPin low after one spark, all limits, 0 to 85 C: {min(h):.0f} to {max(h):.0f} us")
    table("Trigger level against R4: weakest 20 us spark, and weakest burst, that give an edge",
          ["R4", "spark, 0 C", "spark, 25 C", "spark, 85 C", "burst, 25 C", "burst, 85 C"],
          [(n, *(f"{trigger(re=r, temp=t):.0f} V" for t in (0, 25, 85)),
            *(f"{burst_limit(re=r, temp=t):.0f} V" for t in (25, 85)))
           for n, r in (("not fitted", None), ("470", 470), ("330", 330), ("220", 220), ("**150**", 150),
                        ("120", 120), ("100", 100), ("68", 68), ("47", 47))])
    table("Weakest burst that gives an edge, by width of its spikes, at 25 / 85 C",
          ["Spike", *(f"R4 = {r}" for r in (150, 120, 100))],
          [(f"{w * 1e6:.0f} us, {'flat' if flat else 'pointed'}",
            *(" / ".join(f"{burst_limit(w, flat, re=r, temp=t):.0f}" for t in (25, 85)) + " V" for r in (150, 120, 100)))
           for w, flat in ((2e-6, False), (5e-6, False), (5e-6, True), (10e-6, False), (10e-6, True))])
    table("What the parts and the ESP pin see",
          ["Case", "falling edges at the pin", "Q1 emitter, V", "Q1 collector, lowest V", "gate input, lowest V",
           "ESP pin, V", "ESP pin, highest mA"],
          [(n, e, f"{a:.2f} to {b:.2f}", fmt(c), fmt(g), f"{p:.2f} to {q:.2f}", fmt(i))
           for n, e, a, b, c, g, p, q, i in stress_rows()])
    table("Load on one series resistor, 20 us flat pulses, 250 per second",
          ["Series resistors", "Spark", "volts each", "peak W", "uJ per pulse", "mean mW"],
          [(n, f"{v} V", fmt(d["volts"], 0), fmt(d["peak"], 1), fmt(d["energy"] * 1e6, 0), fmt(d["mean"] * 1e3, 0))
           for n, k in (("2 x 2.2k (v1)", dict(n=2, ohm=2200)), ("3 x 3.0k (this board)", {}))
           for v in (150, 300, 400) for d in [resistor_load(v, **k)]])


def check():
    bad = 0

    def ok(name, good, detail):
        nonlocal bad
        bad += not good
        print(f"{'ok  ' if good else 'FAIL'} {name}: {detail}")

    t = {x: trigger(temp=x) for x in (0, 25, 85)}
    ok("trigger level near -60 V at 25 C", -66 < t[25] < -54, f"{t[25]:.1f} V")
    ok("trigger level 0 to 85 C stays between -75 and -45 V", -75 < t[0] and t[85] < -45, f"{t[0]:.1f} to {t[85]:.1f} V")
    v1 = trigger(**V1)
    ok("same model agrees with the hand calculation for v1 with 47 ohm (-60 V)", -66 < v1 < -54, f"{v1:.1f} V")
    d = {v: [first_edge(v, **k) for k in corners()] for v in (-150, -400)}
    ok("first edge at -150 V within 3 us, all limits", all(x and x < 3 for x in d[-150]), f"{min(d[-150]):.2f} to {max(d[-150]):.2f} us")
    ok("-150 against -400 V moves the edge less than 2 us", max(d[-150]) - min(d[-400]) < 2, f"{max(d[-150]) - min(d[-400]):.2f} us")
    h = [hold(temp=x, **k) for x in (0, 85) for k in corners()]
    ok("pin low longer than 130 us and shorter than 1 ms, all limits", min(h) > 130 and max(h) < 1000, f"{min(h):.0f} to {max(h):.0f} us")
    e = [len(edges(simulate(ringing(T0, v), 1.5e-3, temp=x, **k))) for v in (-150, -400) for x in (0, 85) for k in corners()]
    ok("a spark with 4 edges gives 1, all limits", set(e) == {1}, f"{sorted(set(e))} edges")
    e = ride(4e-3, -150, 6)
    p = [(b - a) * 1e6 for a, b in zip(e, e[1:])]
    ok("15,000 rpm, 4 edges per spark: 1 edge each, 4 ms apart", len(e) == 6 and max(abs(x - 4000) for x in p) < 0.2, f"{len(e)} edges, periods {min(p):.2f} to {max(p):.2f} us")
    for v in (-25, -40):
        e = ride(40e-3, -150, 2, burst(8.2e-3, v))
        ok(f"two turns at 1,500 rpm with the burst to {v} V: 2 edges", len(e) == 2, f"{len(e)} edges")
    for name, n, elo, ehi, col, g, plo, phi, mamps in stress_rows():
        want = 1 if name.startswith("spark") else 0
        clamp = max(0, -0.5 - col) / R_FILT * 1e6     # into the gate's input clamp, 50 mA allowed
        ok(name, n == want and ehi < 6 and clamp < 100 and plo > -0.3 and phi < VDD + 0.3 and mamps < 5,
           f"{n} edges, emitter {elo:.2f} to {ehi:.2f} V, gate input {g:.2f} V and {clamp:.0f} uA, pin {plo:.2f} to {phi:.2f} V, {mamps:.2f} mA")
    r = resistor_load(400 * 1.02)
    # 150 V: UniRoyal 0805 working voltage. 12 W: Vishay CRCW0805 curve for repeated 20 us pulses, as a guide.
    ok("series resistors at 400 V", r["volts"] < 150 and r["peak"] < 12 and r["mean"] < 0.0625,
       f"{r['volts']:.0f} V, {r['peak']:.1f} W peak, {r['mean'] * 1e3:.0f} mW mean")
    print("all passed" if not bad else f"{bad} FAILED")
    return bad


if __name__ == "__main__":
    sys.exit(bool(check()) if "--check" in sys.argv else tables())
