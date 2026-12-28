#!/usr/bin/env python3
"""Simulate the 12 V supply of spark-sensor-esp-12v.

    python3 sim/supply.py           every table, with the sources of the pulses
    python3 sim/supply.py --check   the same runs as pass/fail, exit code 1 on a failure

The spark input is the one of ../spark-sensor-esp and is simulated there (sim/simulate.py).
Nothing here is measured. The pulses: ISO 7637-2, 12 V. The values of its 2004 edition and the load dumps of ISO 16750-2 are
quoted in TI's TIDUC41 (table 7) and TIDUC42; -150, +112, -220 and +150 V are said to be the maxima of the 2011 edition, by
a web search, not by the standard. Both are for cars. Models: 1N4007W, TVS and fuse from the values of their data sheets, once
with the TVS that clamps highest, at 25 and 85 C, and once with the one that conducts first. The buck converter is only a load that draws constant power;
its own ripple is a second circuit with ideal switches, without its control loop.
"""
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "spark-sensor-esp", "sim"))
from ngspice import run  # noqa: E402

VIN_MAX, VIN_ABS = 65.0, 70.0      # LMR51606: recommended and absolute maximum
D3_MAX = 60.0                      # RB160M-60: reverse voltage
FUSE_R, FUSE_I2T = 0.49, 0.10      # JFC1206-1100FS: cold resistance, A2s to melt
# SMB10J33A: breakdown at 1 mA and 25 C, and 53.3 V at 18.76 A for 10/1000 us. Shorter pulses warm it less and clamp
# lower, but the data sheet gives no number for them, so this resistance is used everywhere
TVS_HIGH, TVS_LOW = 40.6, 36.7
RD = (53.3 - 40.6) / 18.76
HOT = 1.06                         # 85 C: +0.1 % per degree (from ST's SMBJ33A)
TVS_J = {1: 1.0, HOT: 0.6}         # 1000 W for 1 ms at 25 C, 60 % of it at 85 C (figure 1)
C_IN = 2 * 2.2e-6                  # C11, C13
DERATED = 0.45                     # what is left of a 100 V 1206 X7R capacitor near 50 V (estimate)
LEAD_L, LEAD_R, LEAD_C = 1e-6, 0.03, 100e-12   # about a metre of wire and its way back


def pwl(points):
    return "pwl(" + "\n+ ".join(f"{t:.9g} {v:.6g}" for t, v in points) + ")"


def pulse(base, us, rise, tau, t0):
    """ISO 7637-2 shape: rises in `rise`, then falls exponentially (duration = 2.3 tau) back to `base`."""
    import math
    return [(0, base), (t0, base), (t0 + rise, base + us)] + [
        (t0 + rise + tau * k / 8, base + us * math.exp(-k / 8)) for k in range(1, 57)] + [(t0 + rise + 8 * tau, base)]


def chain(source, ri, stop, step, amps=0.15, vbr=TVS_HIGH, c=C_IN, extra="", want=(), start=None):
    """Fuse, D2 (1N4007W), TVS, input capacitors and a load of `amps` at 3.3 V. `start`: VIN at the beginning."""
    watts = 3.3 * amps / 0.8
    net = f"""supply
vs s 0 {source}
ri s h {ri + LEAD_R}
lh h t {LEAD_L}
ct t 0 {LEAD_C}
rf t f {FUSE_R}
d2 f vin m7
.model m7 d(is=2.55n n=1.75 rs=0.04 cjo=15p tt=2u bv=1000 ibv=5u)
* the TVS: nothing up to its breakdown, then its dynamic resistance; a plain diode forwards
btv vin 0 i = v(vin) > {vbr} ? (v(vin)-{vbr})/{RD} : (v(vin) < -0.7 ? (v(vin)+0.7)/0.05 : v(vin)*1e-7)
cin vin c1 {c}
rc c1 0 5m
bl vin 0 i = v(vin) > 3.6 ? {watts}/v(vin) : 0
rk vin 0 1e6
{extra}
{f'.ic v(vin)={start}' if start is not None else ''}
.options method=gear reltol=1e-3
.tran {step} {stop} 0 {step}
.end"""
    r = run("\n".join(x for x in net.splitlines() if x), ["vin", "t", "f", "vs#branch", *want])
    t, vin = r["time"], r["vin"]
    i = [-x for x in r["vs#branch"]]
    tvs = [max(0.0, (v - vbr) / RD) for v in vin]

    def integral(y):
        return sum((a + b) / 2 * (q - p) for a, b, p, q in zip(y, y[1:], t, t[1:]))
    return {**r, "i": i, "tvs": tvs, "i2t": integral([x * x for x in i]),
            "joule": integral([a * b for a, b in zip(tvs, vin)]), "rev": max(a - b for a, b in zip(vin, r["f"]))}


def iso(which, us, **kw):
    """One pulse of ISO 7637-2 for 12 V, on 13.5 V."""
    v0 = 13.5 - 0.7
    if which == "1":         # the supply goes away, then the pulse; source 10 ohm
        pts = [(0, 13.5), (1e-4, 13.5), (1.01e-4, 0)] + [(t + 1.5e-4, v) for t, v in pulse(0, us, 1e-6, 870e-6, 1e-6)[1:]]
        return chain(pwl(pts), 10, 6e-3, 2e-6, start=v0, **kw)
    if which == "2a":
        return chain(pwl(pulse(13.5, us, 1e-6, 21.7e-6, 1e-5)), 2, 2.5e-4, 5e-8, start=v0, **kw)
    one = pulse(0, us, 5e-9, 65e-9, 0)[1:]                       # 150 ns, 100 us apart, ten of them
    pts = [(0, 13.5)] + [(1e-6 + k * 1e-4 + t, 13.5 + v) for k in range(10) for t, v in one]
    return chain(pwl(pts), 50, 1e-3, 2e-8, start=v0, **kw)


def spark_on_supply(volt, vbr=TVS_HIGH):
    """GND and SPARK wires swapped: at a spark the board's GND goes to -volt, so +12V stands volt higher.
    The CDI is a 1 uF capacitor with 0.5 ohm (estimate); what the board takes, the coil does not get."""
    c = 1e-6
    q = f"vs s0 0 13.5\ncq s0 s1 {c}\nsw s1 s2 trig 0 scr\nrq s2 s 0.5\nds s0 s dby\nvt trig 0 pwl(0 0 1e-5 0 1.01e-5 1)\n"
    net = f"""swapped
{q}.ic v(s1)={13.5 + volt} v(vin)=12.8
.model scr sw(vt=0.5 vh=0.1 ron=0.05 roff=1e8)
.model dby d(is=1n n=1.8 rs=0.02)
lh s t {LEAD_L}
rf t f {FUSE_R}
d2 f vin m7
.model m7 d(is=2.55n n=1.75 rs=0.04 cjo=15p tt=2u bv=1000 ibv=5u)
btv vin 0 i = v(vin) > {vbr} ? (v(vin)-{vbr})/{RD} : v(vin)*1e-7
cin vin 0 {C_IN * DERATED}
rl vin 0 200
.options method=gear reltol=1e-3
.tran 2e-8 6e-5 0 2e-8
.end"""
    r = run(net, ["vin", "t", "f"])
    t = r["time"]
    i = [(a - b) / FUSE_R for a, b in zip(r["t"], r["f"])]
    p = [max(0.0, (v - vbr) / RD) * v for v in r["vin"]]

    def integral(y):
        return sum((a + b) / 2 * (n - m) for a, b, m, n in zip(y, y[1:], t, t[1:]))
    return max(r["vin"]), max(i), integral([x * x for x in i]), integral(p)


def ripple(vin, amps, ind=10e-6, cout=3 * 7.5e-6):
    """Buck at 1.1 MHz with ideal switches: ripple at the output capacitors and on the 12 V wire, V peak to peak."""
    f, vout = 1.1e6, 3.3
    duty = (vout + amps * (0.36 + 0.13)) / (vin - amps * (0.7 - 0.36))
    net = f"""ripple
vb b 0 {vin}
lw b w {LEAD_L} ic={vout * amps / vin:.6g}
rw w v {FUSE_R + 0.1}
cin v c1 {C_IN * 0.85} ic={vin}
rc c1 c2 5m
lc c2 0 1n
chf v 0 100n ic={vin}
* k is 1 while the upper switch is on (0.7 ohm), 0 while the lower one is (0.36 ohm)
vk k 0 pulse(0 1 0 5n 5n {duty / f - 5e-9:.6g} {1 / f:.6g})
bs sw 0 v = v(k)*(v(v)-0.7*i(l1)) - (1-v(k))*0.36*i(l1)
bi v 0 i = v(k)*i(l1)
l1 sw o {ind} ic={amps}
rl o out 0.13
co out e1 {cout} ic={vout}
re e1 e2 2m
le e2 0 0.4n
il out 0 {amps}
.options method=gear reltol=1e-4
.tran 2n 200u 180u 2n uic
.end"""
    r = run(net, ["out", "v"])
    span = [max(r[k]) - min(r[k]) for k in ("out", "v")]
    return span[0], span[1], sum(r["out"]) / len(r["out"])


def cases():
    """name -> (result, sentence for the table)."""
    out = {}
    for name, which, us in (("pulse 1, -150 V, 10 ohm, 2 ms", "1", -150), ("pulse 2a, +55 V, 2 ohm, 50 us", "2a", 55),
                            ("pulse 2a, +112 V, 2 ohm, 50 us", "2a", 112), ("pulse 3a, -220 V, 50 ohm, 150 ns", "3", -220),
                            ("pulse 3b, +150 V, 50 ohm, 150 ns", "3", 150)):
        out[name] = iso(which, us, c=C_IN * (DERATED if us > 0 else 1))
        if us > 0:
            out[name + ", D4 at 85 C"] = iso(which, us, c=C_IN * DERATED, vbr=TVS_HIGH * HOT)
    dump = [(0, 14), (1e-3, 14), (6e-3, 35), (406e-3, 35), (420e-3, 14)]
    out["load dump, 35 V for 400 ms, 0.5 ohm"] = chain(pwl(dump), 0.5, 0.45, 5e-5, vbr=TVS_LOW, start=13.2)
    out["35 V for ever"] = chain("35", 0.1, 0.02, 1e-5, vbr=TVS_LOW, start=34.2)
    out["battery reversed, -14 V"] = chain("-14", 0.05, 0.02, 1e-5, start=0)
    dip = [(0, 12.6), (1e-3, 12.6), (6e-3, 6), (56e-3, 6), (66e-3, 8), (90e-3, 12.6)]
    out["starting: 6 V, Wi-Fi sending (0.36 A)"] = chain(pwl(dip), 0.02, 0.1, 1e-5, amps=0.36, start=11.8)
    for v in (14.4, 28):
        out[f"plugged in live, {v:g} V"] = chain(f"pwl(0 0 1e-6 0 1.05e-6 {v})", 0.05, 2e-4, 2e-8, start=0)
    return out


def main(check):
    bad = []

    def need(ok, text):
        if not ok:
            bad.append(text)
    print("case | VIN, V | highest current, A | TVS, A | energy in the TVS, mJ | I2t in the fuse, A2s | reverse on D2, V")
    res = cases()
    for name, r in res.items():
        print(f"{name} | {min(r['vin']):.1f} to {max(r['vin']):.1f} | {max(map(abs, r['i'])):.2f} | {max(r['tvs']):.1f} | "
              f"{r['joule'] * 1e3:.2f} | {r['i2t']:.4f} | {max(0, r['rev']):.0f}")
        need(max(r["vin"]) < D3_MAX, f"{name}: VIN above the limit of D3")
        need(min(r["vin"]) > -0.8, f"{name}: VIN below ground")
        need(max(0, r["rev"]) < 800, f"{name}: D2")
        if "ever" not in name and "load dump" not in name:
            need(r["i2t"] < 0.22 * FUSE_I2T, f"{name}: fuse, too much for many pulses")
    need(max(res["load dump, 35 V for 400 ms, 0.5 ohm"]["tvs"]) == 0, "load dump: the TVS conducts")
    need(min(res["starting: 6 V, Wi-Fi sending (0.36 A)"]["vin"]) > 4.0, "starting: VIN below 4.0 V")

    print("\nmore than it is made for, rising in 5 ms (ISO 16750-2 test A: 79 to 101 V, 0.5 to 4 ohm, 10 ms minus 5 at most).")
    print("Until the fuse opens (I2t = 0.10): V, ohm, D4 | ms | highest VIN | energy in D4, J (it takes this in 1 ms)")
    for v, ri in ((45, 0.1), (60, 0.1), (79, 0.5), (79, 4), (101, 0.5), (101, 4)):
        for vbr, hot in ((TVS_LOW, 1), (TVS_HIGH, 1), (TVS_HIGH, HOT)):
            r = chain(f"pwl(0 13 5e-3 {v})", ri, 0.05, 2e-5, start=12.3, vbr=vbr * hot)
            acc, e, t = 0.0, 0.0, r["time"]
            for k in range(1, len(t)):
                dt = t[k] - t[k - 1]
                acc += r["i"][k] ** 2 * dt
                e += r["tvs"][k] * r["vin"][k] * dt
                if acc > FUSE_I2T:
                    break
            high = max(r["vin"][:k + 1])
            print(f"{v}, {ri}, {vbr * hot:.1f} V at {25 if hot == 1 else 85} C | "
                  + (f"{t[k] * 1e3:.1f}" if acc > FUSE_I2T else "not within 50") + f" | {high:.1f} | {e:.2f} ({TVS_J[hot]:.1f})")
            if v >= 79:             # what the README says about a load dump without suppression
                need(high < D3_MAX, f"{v} V, {ri} ohm: VIN above the limit of D3")
                need(acc > FUSE_I2T and (hot > 1 or e < TVS_J[1]), f"{v} V, {ri} ohm: energy in D4")
    print("Afterwards the open fuse has up to 100 V across it, made for 63 V.")

    print("\nGND and SPARK swapped, one spark: VIN, A in the fuse, I2t, mJ in the TVS, W at 100 and 250 sparks per second")
    for v in (150, 300, 400):
        vin, i, i2t, e = spark_on_supply(v)
        print(f"-{v} V: {vin:.0f} V, {i:.0f} A, {i2t:.4f}, {e * 1e3:.1f} mJ, {e * 100:.1f} W, {e * 250:.1f} W")

    print("\nripple: input V, load A, mV on 3.3 V, mV on VIN")
    for vin, amps in ((5, 0.36), (12.5, 0.05), (12.5, 0.15), (12.5, 0.36), (17, 0.36), (34, 0.36)):
        o, i, mean = ripple(vin, amps, ind=8e-6)
        print(f"{vin} | {amps} | {o * 1e3:.1f} | {i * 1e3:.0f} | (mean {mean:.2f} V)")
        need(o < 0.02, f"ripple {o * 1e3:.0f} mV")
    print("When Wi-Fi starts to send, 3.3 V also jumps by 50 to 65 mV (estimate by TI's rule). Espressif asks for less than 80 mV "
          "on the ESP32\nand gives no number for the S3.")
    print("CHECK:", "FAILED\n  " + "\n  ".join(bad) if bad else "all passed")
    return bool(check and bad)


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
