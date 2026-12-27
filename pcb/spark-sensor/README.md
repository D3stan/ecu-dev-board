# spark-sensor v1

Small breakout of the spark-detection envelope circuit from `../Sensor.kicad_sch`
(ENVELOPE path, without the 74HC14). It takes a wire tap on the primary of a CDI
ignition coil (about 150 V, 20 µs spike) and gives a 3.3 V logic pulse for any
ESP32. The ESP32 does the triggering.

38 x 22 mm, 2 layers, 1.6 mm, all parts on top, two M3 holes at the J2 end.
Circuit and design reasons: `../spark-sensor-plan.md`.

**Bench-tested twice (variant C, DC CDI, 14 and 27 Dec 2026): see
`BENCH-TEST.md`.** With a shared ground, use OUT_N: it drops for about 21 µs at
each spark, followed by a burst about 7 ms later that firmware must ignore. OUT
reached 3.9 V in the first test but only 1 V in the second. Not yet tested on
the motorcycle.

## Pinout

| J1 (screw terminal) | Net |
|---|---|
| 1 `SPARK` | SPARK_IN |
| 2 `GND` | GND |

| J2 (1x04 header) | Net |
|---|---|
| 1 `3V3` (pin-1 mark) | +3V3 from the ESP32 |
| 2 `GND` | GND |
| 3 `OUT` | envelope through 10k, positive pulse (variants A, B) |
| 4 `OUT_N` | active-low pulse (variant C only) |

TP1 (`ENV`) is the envelope node before R4, for the scope.

## Variants

One PCB, the fitted parts pick the variant. Default build is **B**.

| Part | A: tested copy | B: protected (default) | C: common ground |
|---|---|---|---|
| R2 | 0R | 2.2k | 2.2k |
| R1 | 4.7k | 2.2k | 2.2k |
| D3 1N4148W | no | fit | no |
| Q1 MMBT3904 | no | no | fit |
| R5 10k | no | no | fit |
| Output used | OUT | OUT | OUT_N (OUT unused) |

All other parts (J1, J2, D1, D2, C1, C2, R3, R4, TP1) are fitted in every variant.

`production/bom-variant-B.csv` is for variant B only. It leaves out Q1 and R5
(variant C only) and H1/H2 (plain holes). The position file lists every
footprint including Q1 and R5; do not place them for B. For A, change R1/R2 and
drop D3; for C, drop D3 and add Q1 + R5.

## Wiring and polarity

> Bench result: with board GND on the CDI ground (shared ground), OUT worked in
> the first test, because the coil rings positive after the spark, but reached
> only 1 V in the second. Don't rely on OUT with a shared ground. See
> `BENCH-TEST.md`.

The detector (D1) only responds to a **positive** pulse on SPARK relative to
board GND.

* **Variants A and B:** board **GND to the CDI coil tap**, **SPARK to chassis
  ground**. Measured from chassis the spike is negative, so this way round the
  board sees a positive pulse. This is how the circuit was tested. It only works
  while the ESP32 supply **floats** from the motorcycle (USB power bank, laptop
  on battery). Never connect the ESP32 ground to the bike in this wiring.
  D3 (variant B) protects D1 if the wires are swapped.
* **Variant C:** for an ESP32 that **shares ground** with the motorcycle. Board
  GND = chassis, SPARK = coil tap. The pulse is negative and Q1 turns it into an
  active-low pulse on OUT_N (R5 pulls up to 3V3).

## Firmware hint

**OUT_N (variant C):** put 1 kΩ in series with the ESP32 pin, trigger on the
**falling edge**, then ignore further edges for about 10 ms.

**OUT:** C1 (10n) with R3 (470k) decays with a 4.7 ms time constant. Above roughly
8000 rpm OUT may not fall below the ESP32 low threshold between sparks, so
trigger on the **rising edge** of OUT. If that is not enough, R3 may go down to
100k.

## Regenerate

From this folder. `kicad-cli` is `/opt/homebrew/bin/kicad-cli` (10.0.8); ignore
the Homebrew Fontconfig warnings.

```sh
# schematic: generate, ERC, netlist, check against netlist_expected.py
python3 gen_sch.py
kicad-cli sch erc --exit-code-violations -o erc.rpt spark-sensor.kicad_sch
kicad-cli sch export netlist -o spark-sensor.net spark-sensor.kicad_sch
python3 check_netlist.py

# board: generate from spark-sensor.net (needs KiCad's Python for pcbnew), then DRC + zone fill
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 gen_pcb.py
kicad-cli pcb drc --refill-zones --save-board --schematic-parity --severity-all \
  --exit-code-violations -o drc.rpt spark-sensor.kicad_pcb

# production files: gerbers, drill + map, top position file, variant-B BOM, zip
./make_production.sh
```
