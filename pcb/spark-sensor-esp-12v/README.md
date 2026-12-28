# spark-sensor-esp-12v v1.0

[`../spark-sensor-esp/`](../spark-sensor-esp/README.md) fed by the motorcycle's battery, with the board's edge as USB-C socket. 28 x 51.7 mm, 2 layers, **0.8 mm, ENIG**, 45 parts on the top side, one screw terminal by hand.

**Not built and not measured yet.** Numbers are *simulated* (`sim/supply.py` and `sim/heat.py` print them all), *bench* (the older v1 board) or *estimate*.

![top](render-top.png)

[Bottom](render-bottom.png), [3D](render-3d.png), [schematic](schematic.pdf), [parts and prices](parts.md), [requirements](REQUIREMENTS.md).

## Wiring

| J1 | Goes to |
|---|---|
| SPARK | coil primary, the side the CDI drives (about -150 V, *bench*) |
| GND | ground at the CDI. **The only ground wire** |
| +12V | 12 V **behind the ignition switch**, through a 1 A fuse. At a DC-CDI: its own 12 V wire |

- **Fuse** at the tap, wire of 0.5 mm2 or more. F1 on the board does not protect that wire.
- **Not on a permanent 12 V.** The board never switches off and empties a 6 Ah battery within days (*estimate*).
- **One ground wire.** A second one (metal box, sensor on the chassis) leads spark current through the board. A wheel sensor gets its ground from J4.
- **Never have USB plugged in while wiring, or with the wires in doubt.**
- **Kill switch:** if it cuts this 12 V, the logger goes off too. The firmware syncs its log as it writes and is designed to lose at most about 3 s; the power-cut test on the board is still open.

**Check the wires before you tighten the screws: unplug the coil first.** The GND wire then still beeps to the engine, the SPARK wire must not. (With the coil in, both beep: its primary is about an ohm.)

| Mistake | What happens (*simulated*) |
|---|---|
| **SPARK wire on the GND screw**, wherever the other two are | **Breaks the board**: 71 A per spark at -150 V, 190 A at -400 V |
| +12V and GND swapped | No current. But the board's ground is at 12 V: USB or a sensor on the bike's ground is a short circuit past F1 |
| +12V and SPARK swapped | Survives **a short time** only: the +12V copper is 0.25 mm from ground. No power |

| Pin | J3: pogo clip | J4: wires |
|---|---|---|
| 1 (square) | 3V3, **leave open** | LED: external LED to GND, has 100 ohm |
| 2 | GND | GND |
| 3 | TX (GPIO43) | BTN: external button to GND |
| 4 | RX (GPIO44) | 3V3 for the wheel sensor |
| 5 | IO0 | WHL: wheel sensor, GPIO7 through 1k, **3.3 V at most** |
| 6 | EN | GND |

- **J3's 3V3 stays open:** U2 is forced PWM and can pump an outside supply back into VIN.
- **J4 is not in the older board's order:** BTN and WHL changed places.
- `OUT`, a test pad, is the ESP's spark pin: 3.3 V, low at a spark.
- As on the older board: [firmware and settings](../spark-sensor-esp/README.md#firmware), [trigger table for R4](../spark-sensor-esp/README.md#trigger-level-r4).

## USB

The gold contacts on the right edge are the socket ([by Anas Malas, CC0](pcb-edge-usb-c/README.md)), for flashing and service: tens to hundreds of plug-ins. Support the plug, the tongue can snap. Our outline is not the author's: tongue 6.60 mm (6.69), wall to wall 8.60 (8.40), slots 1.00 (0.855), so that a plug ([opening 6.83, shell 8.25](https://www.farnell.com/cad/3154550.pdf)) still fits at JLCPCB's +-0.2 mm.

- USB alone runs the board, from 4.5 V at the plug. USB and battery together are allowed.
- **Not covered: D3 failing as a short.** Battery voltage then reaches the computer. Measure first (step 4 below), again once a season.
- A computer on a mains charger ties the bike's ground to earth. Use a laptop on its battery, engine off.
- Bare contacts carry up to 1.5 V, from the ESP's USB pin. Cover them in the box.

## What the supply takes

*Simulated* with D4 at 25 and 85 C. The pulses are those for cars; nobody has recorded this motorcycle.

- **Runs** at 6 to 18 V, through starting dips to 6 V, at 24 V, at 35 V and through a suppressed load dump (35 V, 400 ms).
- **Survives** a reversed battery and the pulses 1, 2a, 3a and 3b of ISO 7637-2: at most 54.5 V behind D2, 56.3 V with D4 hot. D3 ends at 60 V.
- **Does not survive more than about 35 V for long.** D4 gets too hot, should fail as a short, and F1 opens (*estimate*): board dead, wiring safe.
- **A battery that comes off while the engine runs** (79 to 101 V without suppression) blows F1 after 3 to 6 ms, with at most 53 V behind D2 and 0.5 to 0.8 J in D4. At 25 C D4 takes 1 J in 1 ms: the board **probably survives**. At 85 C it takes 0.6 J: open. The blown fuse then has up to 100 V across it, made for 63 V.

U2 switches at 1.1 MHz all the time, 7.0 mm from the output of the spark buffer and 9.4 mm from its input `TRIG`. If a radio or the CDI minds, clip a ferrite over the three wires.

## Heat

At 60 C air and 150 mA (*simulated*, cautious) every part is at least 34 C below its limit, **except three**: the button at 85 C (limit 80), LED1 at 88 C (85), the board under the module at 99 C (85). At 45 C all are within limits. Keep the box out of the sun.

## Ordering at JLCPCB

1. Upload `production/spark-sensor-esp-12v-gerbers.zip`. 2 layers, **0.8 mm**, **ENIG** (never HASL or OSP on the contacts). Gold fingers: no.
2. **Confirm Production file: Yes** (0.98 EUR), and tick **"Do not confirm automatically"**, or it goes ahead after 48 hours. Check the USB tongue and slots in their drawing.
3. Assembly: **Standard**, top side, edge rails and fiducials added by JLCPCB, confirm parts placement: yes.
4. Upload `production/jlcpcb/bom.csv` and `cpl.csv`. Look at the stock of U2 and D4 first. Write this in the remarks:

> The USB-C connector is the board edge itself (right side), it is not a missing part. Tongue 6.60 mm wide (6.40 to 6.80), 8.60 mm from wall to wall (8.40 to 8.80), both slots 1.00 mm wide, inner corners radius 0.50 mm. If this is not possible, ask before production. Edge rails with a routed gap and break-off tabs, no V-cut. Tabs only here, measured from the antenna edge (top): left edge 22 to 28 mm and 43 to 50 mm, right edge 6 to 18 mm and 46 to 50 mm. No tabs on the top edge, on the bottom edge, or on the right edge from 18 to 46 mm (USB contacts and ceramic capacitors). Please remove the rails after assembly.

5. Preview: U1's antenna at the top edge, pin 1 of U2 top right, U3 top left, U4 bottom left; bar of D4 up, D1 and D2 right, D3 left; LED1's cathode right. On 28 December 2026 every part of these files was right.

J1: any 5.08 mm three-way screw terminal with the pins in one row, or solder the wires into its 2.6 mm pads.

### Price, and why one side

JLCPCB's quote page, 28 December 2026, 5 boards with parts, without shipping and tax: these files cost **150.69 EUR**, step 2 included. The comparison was made just before D4 and the USB outline changed, without step 2: 149.09 EUR on one side, **181.79 EUR** with [parts on both sides](two-sided/README.md), 23.2 x 45 mm. That is 22 % more, for a second setup and stencil. [All lines](parts.md#price).

One side it is: the small one runs about 9 C hotter (*estimate*), loses half of its ground plane or needs four layers, and saves 5 x 7 mm in a box sized by terminal, plug and antenna.

## First power-up

Bench supply with a current limit, meter. No CDI and no USB until the step that says so.

1. Magnifier: U1, U2 and the USB contacts, no bridges. Calliper: tongue 6.40 to 6.80 mm wide; do not force a plug on a wider one.
2. Meter, no power: 3V3 to GND and +12V to GND are not shorts. USB 5 V contact to GND: about 1 kohm.
3. Bench supply **12 V, limit 0.1 A**. Expect less than 50 mA, and 3.2 to 3.4 V at J3 pin 1.
4. **Still at 12 V, measure the 5 V contacts of the USB tongue: less than 2 V.** Healthy is 0.7 to 1.5 V. A shorted D3 shows 6 V or more: never plug in a computer.
5. Turn slowly from 6 to 18 V: 3.3 V stays. Swap the two supply wires: no current. Swap them back.
6. Supply off and disconnected, 10 kohm across +12V and GND of the terminal. USB in: 3.3 V is there, and less than 1 V across the 10 kohm. `esptool.py flash_id` must say 8 MB. Flash. USB out.
7. Bench supply 12 V, limit 0.3 A. LED, button and Wi-Fi work. Above 50 mA on average the heat numbers no longer hold.
8. The CDI on the bench: steps 5 to 9 of [the older board](../spark-sensor-esp/README.md#first-power-up). GND first, then SPARK, then +12V.
9. On the motorcycle, with the fuse in the wire. With a scope: +12V stays between 6 and 18 V, starting and at full rpm.

## Rebuild

`./build.sh`, with KiCad 10 on a Mac and `../spark-sensor-esp`, makes everything and stops at the first error. Do not edit the board in KiCad, the next build overwrites it. Last run: ERC, netlist and DRC all 0.

## Not verified

- Everything on a real board: supply, heat, trigger level, whether U2's noise reaches the spark input.
- The stability of U2 with these capacitors, chosen by TI's table.
- The fit of a plug. The author tested 0.6 mm boards with 4 layers. On the narrowest tongue, a plug pushed to one side has 0.04 mm left before a contact touches the next pad (*estimate*). Next to 5 V that is only CC, with 5.1 kohm to ground.
- Vibration: 0.8 mm bends easily. Support the board near the terminal and the USB edge.
- Wi-Fi range in the box: keep 15 mm around the antenna free of metal.
