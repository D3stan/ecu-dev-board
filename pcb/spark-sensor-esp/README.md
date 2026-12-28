# spark-sensor-esp v1.0

The spark sensor and the ESP32-S3 on one board: a wire from the primary of a CDI ignition coil goes in, Wi-Fi comes out. It runs the road-dyno firmware with one setting changed. It replaces `../spark-sensor/` (variant C) plus a separate ESP32 board.

25 x 48.5 mm, 2 layers, 1.6 mm, 32 parts placed by JLCPCB on the top side, one screw terminal by hand, two M3 holes.

**Not built and not measured yet.** Numbers here are marked: *simulated* (`sim/simulate.py`, for heat `sim/heat.py`), *datasheet*, *bench* (measured on the older v1 board) or *estimate*.

![top](render-top.png)

[Bottom](render-bottom.png), [3D](render-3d.png), [schematic](schematic.pdf), [parts with stock and prices](parts.md), [requirements](REQUIREMENTS.md). In the pictures the module and the USB socket are plain blocks: KiCad has no 3D model of them.

## Two warnings

- **Power from a USB power bank only, never from the motorcycle.** Board ground, USB ground and the CDI ground are one. A laptop on a mains charger ties them to the house's earth as well: take the SPARK wires off before you plug in a computer.
- **Swapped SPARK wires do not hurt the board, but they can short the CDI.** The board's GND then sits on the coil. If anything else ties the board to the motorcycle's chassis (a wheel sensor's ground, a metal box, a USB lead), the coil is shorted through the board's ground track. Connect GND first, and check it with a meter.

## Connections

| J1, screw terminal | Goes to |
|---|---|
| SPARK | coil primary, the side the CDI drives (about -150 V, *bench*) |
| GND | ground of the CDI, short wire |

| Pin | J3: pogo clip, 2.54 mm | J4: wires, 2.54 mm |
|---|---|---|
| 1 (square) | 3V3 | LED: external LED to GND, 120 ohm is on the board |
| 2 | GND | GND |
| 3 | TX (GPIO43) | WHL: wheel sensor, GPIO7 through 1k, **3.3 V at most** |
| 4 | RX (GPIO44) | 3V3 for the wheel sensor, up to about 10 mA (*estimate*); its current heats U2 too, see [Power](#power) |
| 5 | IO0 | BTN: external button to GND, next to the one on the board |
| 6 | EN | GND |

`OUT` is a test pad on the ESP's spark pin: 3.3 V at rest, low at a spark.

## Firmware

road-dyno needs two lines in `firmware/sdkconfig.local`:

```
CONFIG_BOX_WIFI_PASSWORD="your own, 8 to 63 characters"
CONFIG_SPARK_FALLING=y
```

- The password has no default: without it the build stops.
- Add `CONFIG_WHEEL_FITTED=y` only with a wheel sensor.
- Leave everything else at its default: spark GPIO4, button GPIO5, LED GPIO6, wheel GPIO7, 8 MB flash with the 8 MB layout.
- **Do not reuse the settings file of the bench board** (WEMOS S3 MINI). It says 4 MB, spark on GPIO5 and button on GPIO0. With it this board would look for sparks on its button.
- Build fresh: remove `firmware/sdkconfig` and `firmware/build/` first, because old settings win over the defaults.

Check with `esptool.py flash_id` that the board says 8 MB, then flash over USB: `esptool.py --chip esp32s3 write_flash @flash_args` in the build folder. If the board does not answer, connect IO0 to GND on J3, plug USB in, then let go. With a pogo clip on J3, leave its 3V3 wire open and power the board from USB: U2 must not get 3.3 V at its output while it has no input (*datasheet*).

GPIO5 and GPIO7 use the pull-ups inside the ESP, which the firmware turns on. IO0 and EN have 10k on the board.

## How the requirements are met

| # | Answer |
|---|---|
| B1 | ESP32-S3-MINI-1-N8: PCB antenna, 8 MB, 13,215 in stock |
| B2 | Default pins as above. 0 is on J3 and has a 10k pull-up, 43 and 44 are TX and RX on J3, 19 and 20 are USB. 3, 45, 46 and 26 to 37 are open. `check_netlist.py` compares every pin |
| B3 | USB-C, 5 V, linear regulator TLV76133. See [Power](#power): enough voltage at 4.5 V (*datasheet*); at 60 C below its limit, but without much to spare (*simulated*) |
| B4 | J3, six pads in one row, plus USB-C with D+ and D-, protected against static by U4 |
| B5 | One side. 23 types: 18 Basic, 5 Extended, all in stock on 28 December 2026, see [parts.md](parts.md). JLCPCB places the module only in **Standard** assembly, where Basic saves nothing, see [Ordering](#ordering-at-jlcpcb) |
| B6 | 25 x 48.5 mm, 0.5 mm over the aim: the module is 20.5 mm long, not 20.0 mm as in KiCad's footprint |
| B7 | Three 3.0k resistors in series and a diode. See [Spark input](#spark-input) |
| B8 | R4, 0805 with long pads for a soldering iron, marked on the board. [Table](#trigger-level-r4) |
| B9 | Button SW1, green LED1, pads for external ones and the wheel sensor on J4 |
| B10 | J1, 5.08 mm. Without the terminal its two 2.6 mm pads take wires |
| B11 | Antenna end flush with the board edge, no copper on either layer over the full width for 5.1 mm, as long as the module's antenna part. The spark input is at the other end, 26 mm from the antenna to the nearest high-voltage pad. **Keep 15 mm around the antenna free of metal, wires and battery**, also in the box (Espressif's layout guide) |
| B12 | Two 3.2 mm holes at the terminal end, 7 mm around each free of copper. Parts on top only; tallest are the terminal and the USB socket (3.3 mm). USB sticks out 0.4 mm on the right. `production/spark-sensor-esp.step` is for the box |
| B13 | 1.0 mm from SPARK, HV1 and HV2 to all other nets, checked by DRC. One exception: the two pads of R3 itself, 0.8 mm, because an 0805 footprint has no more. Between them are 133 V at most |

## Spark input

```
SPARK -- 3.0k -- 3.0k -- 3.0k --+-- emitter Q1 (base on GND) collector --+-- 22k --+-- U3 Schmitt -- 1k -- GPIO4
                                |                                        |         |
                         R4 150R and D1 to GND                     C1 2.2 nF    100k to 3V3
```

A negative spark pulls Q1's emitter below ground, Q1 conducts and empties C1. C1 fills again slowly, so one spark with 1 to 4 edges gives one edge. U3 turns the slow voltage into a clean one.

### Why it differs from v1

| Change | Reason |
|---|---|
| 3 x 3.0k, not 2 x 2.2k | At 400 V each v1 resistor sees 200 V; the part is made for 150 V (*datasheet*). Now 133 V |
| D1 | On a positive pulse R4 alone would let the emitter go to 6.5 V, above Q1's limit of 6 V. D1 holds it at 0.8 V |
| C1 and U3 | One edge per spark. The log then holds one line per spark, not up to four, and the 8 MB last up to four times longer |
| R4 150R, not 47R | Same trigger level with the other resistors and C1 |

### Choice of C1 (*simulated*, 25 C, 1 us front)

| Front end | delay at -80 / -150 / -300 / -400 V, us | low after one spark, us | edges from a 4-edge spark |
|---|---|---|---|
| v1 with 47 ohm | 0.82 / 0.46 / 0.24 / 0.19 | 12 | 4 |
| no C1 | 0.66 / 0.43 / 0.29 / 0.25 | 17 | 4 |
| 1 nF | 1.53 / 0.96 / 0.65 / 0.56 | 117 | 1, but too short for the 0.13 ms seen on the bench |
| **2.2 nF** | **2.38 / 1.26 / 0.85 / 0.73** | **239** | **1** |
| 4.7 nF | 4.54 / 1.85 / 1.13 / 0.98 | 492 | 1 |
| 10 nF | misses -80 V | 1029 | 1 |

What it costs: the delay changes with spark strength by 1.65 us between -80 and -400 V, against 0.63 us on v1. At 15,000 rpm sparks are 4 ms apart, so a jump from -150 to -400 V moves one period by 0.5 us, 0.013 %.

With all parts and temperatures at their limits the pin is low for 137 to 456 us (a reviewer's own simulation: 134 to 479 us), far shorter than 4 ms. **Over the 130 us of ringing the margin is only 3 to 5 %**, in the worst case. A miss costs one more line in the log; the live rpm counts edges less than 1 ms apart as one spark.

U3's datasheet gives only limits for its thresholds. The normal case uses the middle between them, 1.93 V up and 1.16 V down, the worst case the limits (*datasheet*, 3.0 V row x 1.1). If the spark rises as a slow half sine and not in 1 us, the delays are 6.9 / 4.1 / 2.5 / 2.1 us.

To go back to v1's behaviour, take C1 off and fit 100R as R4.

### Trigger level: R4

*Simulated.* Weakest 20 us spark, and weakest burst, that give an edge. The burst is 100 spikes, 25 us apart, each 2 us wide at its foot and pointed. The level falls when it gets warm, because Q1's threshold does.

| R4 | spark at 0 / 25 / 85 C | burst at 25 / 85 C |
|---|---|---|
| 470 | -26 / -25 / -22 V | -23 / -20 V |
| 330 | -33 / -32 / -28 V | -29 / -25 V |
| 220 | -45 / -43 / -37 V | -40 / -34 V |
| **150, fitted** | **-61 / -58 / -50 V** | **-54 / -46 V** |
| 120 | -74 / -70 / -60 V | -65 / -56 V |
| 100 | -86 / -81 / -70 V | -76 / -65 V |
| 68 | -120 / -114 / -97 V | -107 / -91 V |
| 47 | -167 / -158 / -135 V | -148 / -127 V |

Extra edges between sparks: smaller R4. Missing sparks: larger R4.

**The width of the spikes matters, and the bench did not record it.** C1 adds them up, so wider ones get through at a lower voltage. Weakest burst that gives an edge, at 25 / 85 C:

| Spike, width at its foot | R4 = 150 | R4 = 120 | R4 = 100 |
|---|---|---|---|
| 2 us, pointed | -54 / -46 V | -65 / -56 V | -76 / -65 V |
| 5 us, pointed | -47 / -40 V | -58 / -49 V | -68 / -57 V |
| 5 us, flat top | -39 / -32 V | -48 / -39 V | -57 / -47 V |
| 10 us, pointed | -44 / -37 V | -54 / -45 V | -65 / -54 V |
| 10 us, flat top | -37 / -30 V | -46 / -37 V | -55 / -44 V |

A reviewer's own simulation gave -44 / -36 V at 5 us and -40 / -32 V at 10 us with 150R. So the burst of -20 to -25 V seen on the bench stays out in every case, but one of -40 V only if its spikes are narrow.

### What it survives (*simulated*)

| Case | edges | Q1 emitter, V | ESP pin, V | ESP pin, mA |
|---|---|---|---|---|
| spark -80 / -150 V | 1 | down to -0.73 / -0.85 | 0.07 to 3.30 | 2.5 |
| -400 V, 20 us flat | 1 | down to -1.15 | 0.07 to 3.30 | 3.1 |
| burst to -25 V, up to 10 us flat spikes, 85 C | 0 | down to -0.41 | 3.30 | 0 |
| burst to -40 V, 2 us spikes, 25 and 85 C | 0 | down to -0.63 | 3.30 | 0 |
| +150 / +400 V, or wires swapped | 0 | up to 0.71 / 0.78 | 3.30 | 0 |
| +15 / -15 V for ever | 0 | 0.25 / -0.25 | 3.30 | 0 |
| -400 / +400 V, board without power | 0 | -1.15 / 0.78 | 0.00 | 0 |

The 2.5 to 3.1 mA last some nanoseconds, while the pin's own capacitance empties; after that it is 0.07 mA. Q1's collector and U3's input go a little below ground at a spark: at most 28 uA flow there, where U3 allows 50 mA.

| One series resistor at 400 V, 20 us, 250 per second | Load | Limit |
|---|---|---|
| Voltage | 133 V (136 V with tolerance) | 150 V working, 300 V overload (*datasheet*, UniRoyal 0805) |
| Mean power | 30 mW | 125 mW up to 70 C (*datasheet*) |
| Peak power | 5.9 W | UniRoyal gives no pulse curve. Vishay's CRCW0805 takes about 12 W for repeated 20 us pulses |

**The pulse rating is therefore a comparison with another maker's part, not a guarantee.** For an engine that often reaches 400 V, fit pulse-proof 0805 resistors.

## Power

| | |
|---|---|
| Module needs | 3.0 to 3.6 V, supply for 0.5 A, 355 mA peak while sending (*datasheet*) |
| Regulator, TLV76133 | Loses 0.45 V typical, 0.8 V at most at 0.5 A (*datasheet*: 0.9 and 1.6 V at 1 A, and it falls with the current). 3.3 V holds down to 4.1 V input |
| Plugging in a live cable | The input may go to 20 V for a moment, 18 V for ever (*datasheet*). A reviewer simulated 6.9 to 8.3 V |
| Capacitors | 10 uF in, 10 uF out, 22 uF and 100 nF at the module. The regulator allows 1 to 220 uF with 2 to 500 mohm (*datasheet*), so ceramic ones are fine |

**Why not the two others.** TLV1117LV33, planned first, ends at 6 V input. LDL1117S33R takes 20 V too, but ST shows it stable only up to 22 uF and only above about 15 mohm; this board has 32 uF of ceramic ones plus those inside the module. It has the same pins and pads and is the spare choice, to be tried on the bench first.

**Heat** (*simulated* with the copper of this board, `sim/heat.py`, 60 C air next to the board, 5.25 V from USB):

| Average current | Cooling | Board, mean | Inside U2 (limit 125 C) |
|---|---|---|---|
| 100 mA | cautious, 10 W/m2K | 82 C | 99 C |
| **150 mA** (*estimate* for this firmware) | cautious, 10 W/m2K | 92 C | **119 C** |
| 150 mA | likely, 13 W/m2K | 85 C | 111 C |
| 200 mA | likely, 13 W/m2K | 93 C | 128 C |

The board is so small that the module's own 0.5 W heats U2 as well; an earlier estimate of 89 C left that out. U2 has 68 mm2 of copper on top. A second piece on the back would gain 2 C and cut the ground plane, so there is none. A wheel sensor that takes 50 mA from J4 would bring U2 to 132 C in the cautious case, 10 mA to 122 C.

60 C is therefore the most this board should see, not a normal day, and two other parts are at their limit there first. The button is made for 80 C and gets 77 to 85 C in the table. The module is made for 85 C in the air right next to it (*datasheet*), and the board under it reaches 89 to 107 C. At 45 C around the board everything is 15 C cooler. Keep the box out of the sun and measure the current ([First power-up](#first-power-up)).

The only Basic regulator for this current, AMS1117-3.3, needs up to 1.3 V and fails at 4.5 V input. A switching regulator would take away about a third of the heat, but adds an inductor and noise next to the antenna and the spark input. It is the thing to change if the measured board gets too hot.

LED1 gets 1 to 12 mA, depending on its forward voltage (2.6 to 3.1 V, *datasheet*).

## Ordering at JLCPCB

JLCPCB places the module only in **Standard** assembly, with X-ray ([its part page](https://jlcpcb.com/partdetail/C2913206), "Standard Only"; the WROOM-1 modules N4, N8R8 and N16R8 are the same). One such part makes the whole order Standard.

1. Upload `production/spark-sensor-esp-gerbers.zip`. 2 layers, 1.6 mm, any colour.
2. Assembly: PCBA type **Standard**, top side. Edge rails and fiducials: **added by JLCPCB**. Confirm parts placement: **yes** (0.45 USD). The order page itself was not opened, so names may differ a little.
3. Upload `production/jlcpcb/bom.csv` and `production/jlcpcb/cpl.csv`, and write this in the remarks:

> Please add the edge rails with a routed gap and break-off tabs, no V-cut. No tabs at the antenna edge (top, module U1 is flush with the edge) and none at the USB socket J2 (right edge, it sticks out 0.4 mm). Tabs only here, measured from the antenna edge: left edge 23 to 36 mm and 41 to 48 mm, right edge 6 to 18 mm and 41 to 48 mm, or anywhere on the bottom edge. No tabs on the left edge from 4 to 22 mm and on the right edge from 20 to 38 mm: capacitors and tracks are close to the edge there. Please remove the rails after assembly.

4. Check these in the preview. Seen from the top, with the antenna up:

| Part | Must look like |
|---|---|
| U1 | antenna at the top edge, 60 pads covered. If it is 2.55 mm too low or too high, drag it |
| J2 | opening to the right, over the edge. If it is 1.6 mm off sideways, drag it |
| U2 | wide tab up, towards the module; three legs down |
| U4 | three legs left, three right; pin 1 at the bottom right, at the white triangle |
| U3 | three legs left, two right; pin 1 top left, at the white triangle |
| Q1 | two legs left, one right |
| D1 | bar (cathode) down, towards the terminal |
| LED1 | cathode down, at the closed end of the white frame |
| SW1 | contacts left and right; either way round is fine |

Rotations and shifts come from laying JLCPCB's own footprint of each part over the board, pin by pin. That method agrees with the v1 boards that JLCPCB built (0 for 0805, 180 for SOT-23).

**Rails.** Standard assembly needs rails and fiducials ([help page](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order)). Boards under 70 x 70 mm get 5 mm rails from JLCPCB ([FAQ](https://jlcpcb.com/help/article/common-pcba-after-sales-issues-and-faq)), and JLCPCB chooses the method ([terms](https://jlcpcb.com/help/article/Terms-and-Conditions-of-JLCPCB-Assembly-Service)). Its pages name both V-cut and break-off tabs, hence the remark: a V-cut would run through the module's edge and the USB socket. The terms also ask for 2.5 mm between parts and board edge, which only the rails give here. Without the request the boards arrive with the rails on; removing them costs extra.

**Cost**, for 5 boards, from the [price page](https://jlcpcb.com/help/article/pcb-assembly-price), read on 28 December 2026 (*estimate*, no quote was made; an FAQ page of JLCPCB shows other, lower fees):

| | USD |
|---|---|
| Setup and stencil, one side | 25.56 + 8.21 |
| 23 part types at 1.53, Basic or Extended | 35.19 |
| Fixtures, storage of stencil and fixture | 16.42 + 9.86 |
| X-ray, 5 modules at 1.64 | 8.20 |
| Soldering at the 0.48 minimum per board, packing | 2.90 |
| Parts | 28 |
| **Together** | **about 135** |

Not in it: the bare boards (a few USD), removing the rails, shipping, tax.

**Cheaper:** put only the other parts on the board in Economic assembly (setup, stencil and four Extended types: about 22 USD) and solder the module by hand. That needs a module with contacts along its edge, an ESP32-S3-WROOM-1, and so another, larger board; the MINI-1 has pads underneath and cannot be soldered with an iron.

## First power-up

Nothing connected to J1 until step 6.

1. Look at U1 and J2 under a magnifier: no bridges, no part turned.
2. Meter, no power: 3V3 to GND and USB 5 V to GND are not shorts.
3. USB from a supply or meter that shows current. Expect less than about 100 mA before the program runs (*estimate*). Measure J3 pin 1: 3.2 to 3.4 V.
4. `esptool.py flash_id` must say 8 MB. Flash the firmware. The LED and the button work, the Wi-Fi shows up. Note the average USB current with the page open: above 150 mA the heat table no longer covers 60 C.
5. Scope on `OUT`: 3.3 V, quiet.
6. Power bank instead of the computer. Solder J1. CDI on the bench, GND first, then SPARK. `OUT` falls once per spark and stays low for 0.14 to 0.46 ms. Compare the page's rpm with the generator.
7. Extra edges or missing sparks: change R4 with the table.
8. **With the board warm** (half an hour in the closed box, page open) look at `OUT` again, about 8 ms after a spark, where the burst comes. If it gets through, R4 = 120R; if that is not enough, 100R.
9. In the same state measure U2 and the button. Then check the Wi-Fi range.
10. Measure the motorcycle's own CDI before connecting it. This input is meant for up to 400 V.

## Rebuild

`./build.sh` makes everything from the scripts and stops at the first error: simulation, schematic, ERC, netlist check, board, DRC with schematic parity, heat, JLCPCB files, STEP, pictures. Under a minute. `./build.sh check` skips the files. Needs KiCad 10 on a Mac.

| File | Does |
|---|---|
| `sim/simulate.py` | tables above; `--check` for pass or fail |
| `sim/heat.py` | heat table, from the copper of the finished board |
| `gen_footprints.py` | four trimmed KiCad footprints and two plain 3D blocks |
| `gen_sch.py`, `netlist_expected.py`, `check_netlist.py` | schematic, and a second, hand-written list of all connections to compare it with |
| `gen_pcb.py`, `spark-sensor-esp.kicad_dru` | board, high-voltage rules |
| `gen_jlcpcb.py` | BOM and placement for JLCPCB |

Do not edit the board in KiCad: the next build overwrites it.

## Not verified

- Nothing is measured: trigger level, delay, heat, Wi-Fi range, noise. The simulation uses common public models for Q1 and D1. It gives -61 V for v1 with 47 ohm, where the hand calculation says -60 V; neither was measured. What the bench did show: with 47 ohm, sparks of about -150 V are counted and the burst is gone.
- The exact shape of the spark. The bench showed about -150 V for about 20 us, no more.
- Ground shift at a spark (1.1 V on the bench) is not in the simulation.
- Pulse load of the series resistors, see above.
- The width of the spikes in the burst, see [Trigger level](#trigger-level-r4).
- Heat: the cooling and the 150 mA are estimates, and the box itself is not in the model.
- The antenna: it is flush with the board edge, with board material under and beside it. Espressif wants it over the edge, or else the board cut away under and beside it. This board does neither, because a cut-out leaves the module's end without support in a box on a motorcycle. It may cost range. No copper is near it, and the phone is a few metres away.
- No JLCPCB quote or upload was made.
