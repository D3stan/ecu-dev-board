# Box for spark-sensor + WEMOS S3 MINI

One 3D-printed box for both boards, in the style of the first one (`../enclosure/`): two halves with a lip, rounded corners, two M3 screws from below, tunnels for cable ties, engraved labels.

**Outer size: 86.8 x 32.9 x 28.5 mm** (the `0` button stands out 1 mm more). The first box measures 45.2 x 29.2 x 25.9 mm.

> **Nothing has been printed yet.** The design is checked by numbers only (`check.py`). Some sizes of the S3 MINI are estimates: [measure them](#measure-before-printing) before printing.

| Closed, USB end | Open |
|---|---|
| ![](render-assembled-usb-end.png) | ![](render-open.png) |

| Cut along the box | Cut through the buttons |
|---|---|
| ![](render-section-long.png) | ![](render-section-button.png) |

More: [spark end](render-assembled-spark-end.png), [underside](render-underside.png), [boards in the base](render-boards-in-base.png), [print orientation](render-print-orientation.png).

## Files

| File | What |
|---|---|
| `spark-s3-mini-enclosure-base.stl`, `-lid.stl` | to print, already in print orientation |
| `spark-s3-mini-enclosure-assembly.step` | box, both boards, cables and screws, assembled |
| `check.py` | all checks: `uv run --with build123d python check.py` |
| `fusion_build.py`, `fusion_export.py` | build the design in Fusion with all its parameters, export it |

In Fusion: project "ECU DEV Board", folder "spark-sensor enclosure", design "spark-sensor + S3 MINI enclosure".

## Why end to end

| Arrangement | Outer size | Volume | Verdict |
|---|---|---|---|
| **End to end** | 86.8 x 32.9 x 28.5 mm | 81 cm³ | chosen: narrow, so it lies on a frame tube; 150 V at one end, USB and button at the other |
| Side by side | about 45.5 x 57 x 28.5 mm | 74 cm³ | 57 mm is wide for a tube; the 150 V side lies beside the ESP32; the reset button faces the other board |
| Stacked | about 45.5 x 33 x 32 mm, 45 mm high with Dupont plugs | 48 to 68 cm³ | too high; covers the J1 screws; 150 V under the ESP32 |

The height comes from the S3 MINI end: 1.6 mm floor, 2 mm for the wires to bend, 14 mm Dupont plug, 2.5 mm header, the board, and the USB plug with 1.6 mm of roof over it. With soldered wires only, the box could be lower (parameters `box_h` and `z_split`).

## Requirements

| # | Met? | How |
|---|---|---|
| E1 holds both boards | yes, **with foam tape** | spark-sensor: clamped by the two M3 screws. S3 MINI: four columns, two pegs in its 2 mm holes, walls on all sides, four pads in the lid. The pads stop 0.4 mm above the board; foam tape fills that. Without tape it can move up by 0.4 mm |
| E2 compact | yes, at the limit | 28.5 mm high against "about 28" |
| E3 soldered or Dupont | yes, both | tight: 2.0 mm for the wires under the S3 MINI plugs, 3.0 mm above the J2 plug |
| E4 hand-fitted parts | yes | room over D3 for the 47 ohm resistor (9.8 x 2.6 x 3.9 mm checked), 7 mm between the boards for the 1 kohm |
| E5 usable when closed | yes | see [Outside](#outside) |
| E6 LED visible | yes, **depends on the filament** | 0.6 mm of plastic left over the LED, no hole. See [LED](#outside) |
| E7 antenna and 150 V | yes | nearest metal of the box (M3 screws) 14 mm from the antenna, J1 35 mm from the S3 MINI. A block in the lid ends 0.3 mm above J1, so no finger reaches it |
| E8 straps, strain relief | yes | two 5 x 2 mm tunnels, as the first box. A slot in each end wall for a small cable tie that holds the cable |
| E9 prints without supports | yes | walls 1.6 mm or more, except the LED skin and the 0.2 mm layer over the screw heads. Longest bridges: 6.2 mm over the screw heads, 5 mm over the tie tunnels |
| E10 closes and opens | yes | 2 x M3x12, self-cutting in the lid posts, as the first box |
| E11 parametric | yes | 91 named parameters. Only the size of the letters is fixed |

## Outside

| What | How it works |
|---|---|
| `0` button | A tongue of the side wall, 6 mm wide, with a raised pad. The button of the S3 MINI is pressed from the side, so the tongue is too. Moves 0.3 mm to touch the button and about 0.3 mm more to click. At 1 mm the pad is level with the wall and the finger stops there. Calculated force about 4 N, of which about 2 N is the button |
| RST | 2 mm hole in the opposite side wall. A pin of 1.8 mm or less, 4 mm deep |
| LED | Print the lid in **white, natural or transparent** filament. Black at 0.6 mm hides most of the light. With a dark lid set `led_skin` to 0.01: this gives a 4.4 mm hole, to fill with transparent filament or hot glue. Never leave it open |
| USB-C | The plug goes in with its body, up to 13.1 x 7.6 mm |
| J1 | Two 3.5 mm holes in the lid for the screws (blade up to 3 mm, 8 mm deep), two square 3.5 mm openings for the wires |

**Not waterproof.** The seam has a lip with a V-groove, which stops splashes. The USB opening, the slits of the `0` button, the RST hole and the J1 openings let water in. Mount it with the lid down or to the side, away from the wheel spray, let both cables hang in a loop lower than the box, and cover the J1 holes with tape.

## Print

| Setting | Value |
|---|---|
| Material | PETG or ASA |
| Orientation | as in the STL: base on its floor, lid on its roof |
| Layer | 0.2 mm. The layer over the screw heads is exactly one layer |
| Walls | 4 lines of 0.4 mm |
| Infill | 25 % or more |
| Supports | none |
| Plastic | 34.5 cm³, at most 44 g of PETG |

The `0` tongue stands upright and bends across its layers. The calculated stress is low (about 10 MPa), but print the base with little cooling, so that the layers stick well.

**Buy:** 2 screws M3x12, cylinder or pan head (head up to 6 mm wide and 3 mm high). Foam tape about 1 mm thick. Two cable ties 2.5 mm wide and 150 mm long for the cables, two up to 4.8 mm wide for the frame.

## Assemble

1. Try the empty box first: the lid must go straight down, with the tongue in its notch. Push each M3 screw through the thin layer in the base.
2. Solder the headers of the S3 MINI **downwards**, or solder the wires. Fit the 47 ohm on D3 (not needed on a v1.1 variant C board, which has it as R6) and the 1 kohm in the wire from OUT_N to GPIO5.
3. Put in the spark-sensor board, J1 at the end with the two square openings.
4. Put the S3 MINI on its pegs, USB at the notch and button `0` at the tongue. Lay the wires between the boards and under the S3 MINI, not over the antenna.
5. Stick foam tape on the four lid pads for the S3 MINI.
6. Lid on, two M3x12 from below. Stop when they get tight: they cut their thread in plastic.
7. Push the wires into J1 and tighten its screws through the lid. Match SPARK and GND: **never swap them**, GND on the coil tap shorts the CDI.
8. Small ties through the slots in the end walls: one around the two spark wires, one around the body of the USB plug. Tie the USB cable to the frame too, close to the box.

## Measure before printing

From the maker's drawing (`dim_s3_mini_v1.0.0.pdf` on [wemos.cc](https://www.wemos.cc/en/latest/s3/s3_mini.html)): board 34.3 x 25.4 mm, corners, notch, holes, pin rows, positions of buttons, LED and USB. The outer size agrees with CNX Software and CircuitPython. The rest is estimated from photos and similar parts:

| Measure | Assumed | Fits without a change | Parameter |
|---|---|---|---|
| **Thickness of the S3 MINI board** | 1.2 mm | 1.0 to 1.5 | `s3_t` |
| **How far button `0` stands out of the board edge** | 1.3 mm | 1.2 to 1.5 | `s3_btn_out` |
| Middle of button `0` above the board | 1.0 mm | 0.5 to 1.5 | `s3_btn_z` |
| Height of the USB socket above the board | 3.26 mm | 3.0 to 3.6 | `s3_usb_h` |
| **Body of your USB-C plug** | 12.5 x 7 mm | up to 13.1 x 7.6 | `plug_w`, `plug_h` |
| Length of your Dupont housings | 14 mm | up to 14.5 | `dupont_l`, then `box_h` |
| Height of J1 above the board | 13.8 mm (KiCad model) | up to 14.0 | `j1_h` |
| Thickness of the spark-sensor board | 1.6 mm | 1.5 to 1.7 | `pcb_t` |
| Diameter of the spark wires, with insulation | 2.4 mm | up to 3.4 | `j1_hole` (stays below 3.5) |

To change one: Fusion, Modify > Change Parameters, then export again. Eleven changes were tried this way (walls, clearances, board sizes, height, plug). The model followed each time, with no error and no collision; one collision found on the way, with 2 mm walls, is fixed.

## Check

`check.py` reads the exported files and needs no Fusion. It tests collisions with every part of both boards, the USB plug, Dupont housings and wires, putting it together, clearances, wall thickness, openings against the parts behind them, distances, and the STL files. Result on 2026-12-28: all pass.

**Not verified:** anything about a real print. In particular the feel and life of the `0` tongue, the light through the skin, the fit of the lip, how well the small ties hold, water, and Wi-Fi range next to a metal tube.

## Build it again

1. Board model, next to the scripts:
   `kicad-cli pcb export step --subst-models -f --no-dnp --user-origin 100x122mm -o board.step ../spark-sensor.kicad_pcb`
2. In Fusion, with an empty design or this one open: run `fusion_build.py`, then `fusion_export.py`.
3. `check.py`.

**The `.f3d` is not in this repository, on purpose.** Fusion leaves pieces of its memory in every `.f3d`: the name and ids of the signed-in account were found there, and part of a sign-in token. Get the design from the Fusion project, or build it with the script.
