# spark-sensor-esp-12v v1.0

The board of [`../spark-sensor-esp/`](../spark-sensor-esp/README.md), fed by the motorcycle's battery, with its own edge as the USB-C socket. Three wires go in at one terminal, Wi-Fi comes out.

28 x 51.7 mm, 2 layers, **0.8 mm thick, ENIG**, 45 parts of 26 types placed by JLCPCB on the top side, one screw terminal by hand, two M3 holes.

**Not built and not measured yet.** Numbers here are marked *simulated* (`sim/supply.py`, `sim/heat.py`), *datasheet*, *bench* (measured on the older v1 board) or *estimate*.

![top](render-top.png)

[Bottom](render-bottom.png), [3D](render-3d.png), [schematic](schematic.pdf), [parts with stock and prices](parts.md), [requirements](REQUIREMENTS.md). In the pictures the module is a plain block.

## What to connect

| J1, screw terminal | Goes to |
|---|---|
| SPARK | coil primary, the side the CDI drives (about -150 V, *bench*) |
| GND | ground at the CDI. **The only ground wire** |
| +12V | the 12 V **behind the ignition switch**, through a 1 A fuse. At a DC-CDI its own 12 V supply wire is right |

- **Fuse.** Put a 1 A fuse into the +12V wire, close to where you tap the bike's wire, and use wire of 0.5 mm2 or more. F1 on the board (1 A, 63 V) protects against a fault on the board; only the fuse at the tap protects the new wire.
- **Not on a permanent 12 V.** The board never switches itself off. It takes about 50 mA at 12 V (*estimate*, 150 mA at 3.3 V), 1.2 Ah per day: a 6 Ah battery is flat within days.
- **One ground wire.** A second one (metal box, sensor grounded at the chassis) would carry spark current through the board. A wheel sensor gets its ground from J4.
- If the kill switch cuts the CDI's 12 V, the logger loses power at the same moment. Whether the firmware then keeps its last data was not checked here.

### If two wires are swapped

| Swapped | What happens (*simulated*, 150 to 400 V sparks) |
|---|---|
| +12V and GND | No current, nothing breaks. But the board's ground is then at 12 V: with a USB cable or a sensor that also touches the bike's ground it is a short circuit past F1, and only the fuse at the tap helps |
| +12V and SPARK | Survives. D2 blocks the negative sparks, the spark input takes 12 V for ever. The board has no power |
| **GND and SPARK** | **Breaks the board.** Every spark goes through F1, D2 and D4: 71 A at -150 V, 190 A and 102 V at -400 V, where the parts end at 65 to 70 V |

Check the three wires with a meter before you tighten the screws.

### The two rows, 2.54 mm

| Pin | J3: pogo clip | J4: wires |
|---|---|---|
| 1 (square) | 3V3 | LED: external LED to GND, 100 ohm is on the board |
| 2 | GND | GND |
| 3 | TX (GPIO43) | BTN: external button to GND |
| 4 | RX (GPIO44) | 3V3 for the wheel sensor |
| 5 | IO0 | WHL: wheel sensor, GPIO7 through 1k, **3.3 V at most** |
| 6 | EN | GND |

**J4 is not in the order of the older board**: BTN and WHL changed places, so that the three wires of a sensor lie side by side. `OUT` is a test pad on the ESP's spark pin, 3.3 V at rest, low at a spark.

Firmware and its settings are the same: see [there](../spark-sensor-esp/README.md#firmware). With a pogo clip on J3, leave its 3V3 wire open.

## USB

The gold contacts on the right edge are the socket ([library by Anas Malas, CC0](pcb-edge-usb-c/README.md)). It is for flashing and service. The author expects tens to hundreds of plug-ins, not thousands, and the tongue can snap if the cable is pulled up or down: support the plug.

- USB alone runs the board, down to 4.5 V at the plug (*datasheet* of U2 and D3).
- **USB and battery may be connected together** (C6). D2 keeps USB out of the bike, D3 keeps the battery off the contacts. What D3 leaks when hot (about 1 mA at 125 C, *datasheet*, read off a chart) goes through R19: less than 1 V on the contacts.
- **Not covered: D3 failing as a short.** The contacts would then carry battery voltage into the computer. So measure them before you plug in, see [First power-up](#first-power-up). A second diode in series would leave too little voltage at 4.5 V.
- A computer on a mains charger ties the bike's ground to the house's earth. Use a laptop on its battery, engine off.
- Without a plug the contacts are bare, but without voltage. Cover them in the box.

## What the supply takes

```
+12V -- F1 1 A -- D2 1000 V --+-- D4 TVS 33 V -- 2 x 2.2 uF --+-- U2 buck, 4 to 65 V -- 10 uH -- 3.3 V, 2 x 10 uF
                              |                               |
                              +---------- D3 ---- USB 5 V ----+
```

D2 stands **before** the TVS. Negative pulses and a reversed battery are simply blocked: no current, no energy in the TVS or the fuse. A TVS in front of D2 would have to swallow them, and a reversed battery would blow the fuse. The price is about 0.8 V, which the converter does not mind.

*Simulated*, worst values of the TVS and derated capacitors:

| Case | Behind D2 | Peak current | Energy in the TVS | Fuse, I2t of 0.10 A2s | |
|---|---|---|---|---|---|
| 6 to 18 V for ever, 24 V jump start | up to 23.3 V | 0.1 A | 0 | 0 | runs |
| Starting, dip to 6 V while sending | down to 5.0 V | 0.3 A | 0 | 0.006 | runs, needs 4 V |
| Battery reversed, for ever | 0 V | 0 | 0 | 0 | survives |
| 35 V for ever (failed regulator) | 34.3 V | 0.05 A | 0 | 0 | runs |
| Load dump, 35 V for 400 ms (ISO 16750-2, suppressed) | 34.3 V | 0.07 A | 0 | 0.0002 | runs |
| Pulse 1, -150 V, 10 ohm, 2 ms | 3.6 V at the end | 0.4 A | 0 | 0 | survives, may restart |
| Pulse 2a, +55 V, 2 ohm, 50 us | 44 V | 18 A | 1.3 mJ | 0.001 | runs |
| Pulse 2a, +112 V | 56 V | 36 A | 14 mJ | 0.006 | runs |
| Pulses 3a -220 V, 3b +150 V, 50 ohm | 12.9 V | 2.7 A | 0 | 0 | runs |
| Plugged in live at 14.4 / 28 V | 14.3 / 28.9 V | 14 / 27 A | 0 | 0.001 / 0.003 | runs |

Weakest parts behind D2: D3 60 V, U2 65 V (70 V for a moment). D2 itself sees at most 295 V of its 1000 V. The TVS takes 0.6 J in 1 ms (*datasheet*).

Sources: the values of the 2004 edition of ISO 7637-2 and the load dump are quoted in TI's [TIDUC41](https://www.ti.com/lit/pdf/tiduc41) and [TIDUC42](https://www.ti.com/lit/pdf/tiduc42). The higher ones (-150, +112, -220, +150 V) are said to be the maxima of the 2011 edition; they come from a web search, not from the standard. Both are for cars. Nobody has recorded this motorcycle.

**What it does not survive**

- **More than about 34 V for long.** Up to 33.7 V the TVS is guaranteed not to conduct (*datasheet*), 35 V is fine by its lowest breakdown voltage of 36.7 V. From there to about 45 V it conducts for good and gets too hot. It should then fail as a short and F1 opens (*estimate*): the board is dead, the wiring is safe.
- **A battery that comes off while the engine runs** (load dump without suppression, 79 to 101 V). F1 opens after 0.8 to 1.6 ms, the TVS takes 0.34 to 0.48 J, and at 101 V with 0.5 ohm U2 sees 69 V. The wiring is safe, the board may not be.
- GND and SPARK swapped, see above.

**3.3 V.** Ripple 0.5 to 2.6 mV (*simulated*, ideal switches), a jump of about 50 to 65 mV when Wi-Fi starts to send (*estimate* by TI's rule). Espressif asks for less than 80 mV with fast 802.11n on the ESP32; it gives no figure for the S3. So there is no linear regulator behind it.

**Noise.** U2 switches at 1.1 MHz all the time, also at light load. Its switching copper is 9 mm from the nearest net of the spark detector and the coil 28 mm from the antenna zone, with ground between. There is **no coil in the input filter**: 36 to 108 mV of ripple stay on the board's side of D2. If a radio or the CDI minds, clip a ferrite over the three wires.

## Heat

*Simulated* on the copper of this board, 60 C air next to it, 0.8 mm:

| Supply | Average at 3.3 V | Cooling | Heat | Board, mean | Inside U2 | Button |
|---|---|---|---|---|---|---|
| 14.4 V | 150 mA | cautious | 0.68 W | 84 C | 93 C | 83 C |
| 14.4 V | 150 mA | likely | 0.68 W | 78 C | 88 C | 77 C |
| 24 V | 150 mA | cautious | 0.75 W | 86 C | 107 C | 85 C |
| 14.4 V | 200 mA | likely | 0.89 W | 84 C | 96 C | 83 C |

The older board had 92 C and 119 C (limit 125 C) in the first case. Now U2 is 43 C below its limit of 150 C at worst, and every other part has at least 34 C, **except three that miss the 15 C of C5**:

| Part | At 24 V, cautious | Limit (*datasheet*) |
|---|---|---|
| Button SW1 | 85 C | 80 C |
| LED1 | 88 C | 85 C |
| Module U1 | board under it 99 C | 85 C in the air next to it, which is 60 C here |

The module's own 0.5 W warms the whole board, so no other regulator or place would change that. With 45 C around the board everything is 15 C cooler and within limits. Keep the box out of the sun.

## Ordering at JLCPCB

1. Upload `production/spark-sensor-esp-12v-gerbers.zip`. 2 layers, **thickness 0.8 mm**, **surface finish ENIG** (never HASL or OSP on the contacts). Gold fingers: no. Bevel: no.
2. Assembly: **Standard**, top side, edge rails and fiducials added by JLCPCB, confirm parts placement: yes. Why Standard: [see the older board](../spark-sensor-esp/README.md#ordering-at-jlcpcb).
3. Upload `production/jlcpcb/bom.csv` and `cpl.csv`, and write this in the remarks:

> The USB-C connector is the board edge itself (right side), it is not a missing part. Please keep its outline and slots exactly as drawn. Edge rails with a routed gap and break-off tabs, no V-cut. Tabs only here, measured from the antenna edge (top): left edge 22 to 28 mm and 43 to 50 mm, right edge 6 to 18 mm and 46 to 50 mm. No tabs on the top edge, on the bottom edge, or on the right edge from 18 to 46 mm (USB contacts and ceramic capacitors). Please remove the rails after assembly.

4. Check in the preview, seen from the top with the antenna up:

| Part | Must look like |
|---|---|
| U1 | antenna at the top edge, 60 pads covered. If it is 2.55 mm too low or too high, drag it |
| U2 | three legs up, three down; pin 1 top right, at the white triangle |
| U3 | three legs left, two right; pin 1 top left, at the white triangle |
| U4 | three legs up, three down; pin 1 bottom left, at the white triangle |
| Q1 | two legs up, one down |
| D4 | bar up |
| D1, D2 | bar to the right |
| D3 | bar to the left |
| LED1 | cathode to the right, at the closed end of the white frame |

**Cost**, 5 boards: about 147 USD for assembly and parts by the [price page](https://jlcpcb.com/help/article/pcb-assembly-price) (*estimate*, same method as for the older board: 34 fees, 40 for 26 types, 26 fixtures, 8 X-ray, 3 soldering, 36 parts). Without the bare boards (ENIG costs extra), shipping and tax. No quote was made.

J1: any 5.08 mm three-way screw terminal with the pins in one row, or solder the wires into its 2.6 mm pads.

## First power-up

You need a bench supply with a current limit and a meter. No CDI and no USB until the step that says so.

1. Magnifier: U1, U2 and the USB contacts. No bridges, no part turned.
2. Meter, no power. 3V3 to GND and +12V to GND are not shorts. USB 5 V contact to GND: about 1 kohm.
3. Bench supply **12 V, limit 0.1 A**, on +12V and GND. Expect less than 50 mA. J3 pin 1: 3.2 to 3.4 V.
4. **Still at 12 V, measure the 5 V contacts of the USB tongue against GND: less than 1 V.** If not, D3 is bad: never plug in a computer. Repeat this once a season.
5. Turn slowly from 6 to 18 V: 3.3 V stays. Swap the two supply wires: no current. Swap them back.
6. Supply off and disconnected. USB in: 3.3 V is there, and +12V at the terminal stays below 1 V. `esptool.py flash_id` must say 8 MB. Flash.
7. Bench supply 12 V, limit 0.3 A, without USB. LED, button and Wi-Fi work. Note the average current with the page open: above 50 mA the heat table no longer covers 60 C.
8. Now the CDI on the bench: steps 5 to 9 of [the older board](../spark-sensor-esp/README.md#first-power-up). GND first, then SPARK, then +12V.
9. On the motorcycle, 1 A fuse in the wire. If you have a scope, look at +12V while starting and at full rpm: below 6 V or above 18 V is outside what this board is made for.

## Checks and rebuild

`./build.sh` makes everything from the scripts and stops at the first error, in under a minute. Needs KiCad 10 on a Mac and the folder `../spark-sensor-esp`, whose scripts it uses. Last run: ERC 0, netlist against a hand-written list 0 differences, DRC 0 violations, 0 unconnected, 0 schematic parity issues.

Do not edit the board in KiCad: the next build overwrites it. One design rule is relaxed on purpose: the ground contacts of the USB tongue may reach its edge, as their author asks.

The spark input is the one of the older board, part for part. Its [trigger table](../spark-sensor-esp/README.md#trigger-level-r4) and limits hold here too.

## Not verified

- Nothing is measured: supply, heat, trigger level, Wi-Fi range, noise.
- The real pulses on this motorcycle, see above.
- The stability of U2 with these output capacitors: chosen by TI's table and example, not simulated.
- Whether U2's noise reaches the spark input or the Wi-Fi. Distances and ground are the only argument.
- The fit of a USB-C plug. The author tested his contacts at JLCPCB on 0.6 mm boards with 4 layers and recommends 0.8 mm. A plug body of 12.5 x 7 mm reaches the edge in the drawing.
- Vibration: a 0.8 mm board bends more than a 1.6 mm one. Support it in the box near the terminal and the USB edge.
- The antenna is flush with the board edge, as on the older board. Keep 15 mm around it free of metal.
- No JLCPCB quote or upload was made.
