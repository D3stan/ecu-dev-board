# Box for spark-sensor + WEMOS S3 MINI

One 3D-printed box for both boards, in the style of the first one (`../enclosure/`): two halves with a lip, rounded corners, two M3 screws from below, tunnels for cable ties, engraved labels.

**Outer size: 86.8 x 32.9 x 28.6 mm.** The ledge for the USB cable stands out 6.2 mm more, the `0` button 1.5 mm. The first box measures 45.2 x 29.2 x 25.9 mm.

> **For a variant C board only** (OUT_N, 47 ohm): SPARK to the coil tap, GND to the chassis. Variants A and B are wired the other way round, see `../README.md`. Do not follow the labels and steps here with them.

> **Nothing has been printed yet.** The design is checked by numbers only (`check.py`). Some sizes of the S3 MINI are estimates: [measure them](#measure-before-printing) before printing.

| Closed, USB end | Open |
|---|---|
| ![](render-assembled-usb-end.png) | ![](render-open.png) |

| Cut along the box | Cut through the buttons |
|---|---|
| ![](render-section-long.png) | ![](render-section-button.png) |

| Cut through the catch | Catch, ledge and base |
|---|---|
| ![](render-section-catch.png) | ![](render-catch-and-ledge.png) |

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
| **End to end** | 86.8 x 32.9 x 28.6 mm | 82 cm³ | chosen: narrow, so it lies on a frame tube; 150 V at one end, USB and button at the other |
| Side by side | about 45.5 x 57 x 28.6 mm | 74 cm³ | 57 mm is wide for a tube; the 150 V side lies beside the ESP32; the reset button faces the other board |
| Stacked | about 45.5 x 33 x 32 mm, 45 mm high with Dupont plugs | 48 to 68 cm³ | too high; covers the J1 screws; 150 V under the ESP32 |

The height comes from the S3 MINI end: 1.6 mm floor, 2 mm for the wires to bend, 14 mm Dupont plug, 2.5 mm header, the board, and the USB plug with 1.6 mm of roof over it. With soldered wires only, the box could be lower (parameters `box_h` and `z_split`).

## Requirements

| # | Met? | How |
|---|---|---|
| E1 holds both boards | yes, **with foam tape** | spark-sensor: clamped by the two M3 screws. S3 MINI: four columns, two pegs in its 2 mm holes, walls on all sides, four pads in the lid. The pads stop 0.4 mm above the board; foam tape fills that. Without tape it can move up by 0.4 mm, plus the 0.2 mm play of the catch |
| E2 compact | yes, at the limit | 28.6 mm high against "about 28" |
| E3 soldered or Dupont | yes, both | tight: 2.0 mm for the wires under the S3 MINI plugs, 3.0 mm above the J2 plug |
| E4 hand-fitted parts | yes | room over D3 for the 47 ohm resistor (9.8 x 2.6 x 3.9 mm checked), 7 mm between the boards for the 1 kohm |
| E5 usable when closed | yes | see [Outside](#outside) |
| E6 LED visible | yes, **depends on the filament** | 0.6 mm of plastic left over the LED, no hole. See [LED](#outside) |
| E7 antenna and 150 V | yes | nearest metal of the box (M3 screws) 14 mm from the antenna, J1 35 mm from the S3 MINI. A block in the lid ends 0.4 mm above J1, so no finger reaches it |
| E8 straps, strain relief | yes | two 5.6 x 2 mm tunnels for ties up to 4.8 mm. USB: a ledge under the plug, a tie goes through it and around the plug. Spark wires: a curved slot in the end wall, see [Cables](#cables-and-mounting) |
| E9 prints without supports | yes | walls 1.6 mm or more, except the LED skin and the 0.2 mm layer over the screw heads. All heights are whole 0.2 mm layers. Longest bridges: 6.2 mm over the screw heads, 5.6 mm over the tie tunnels |
| E10 closes and opens | yes | 2 x M3x12, self-cutting in the lid posts, as the first box, and a catch at the USB end. See [Opening](#opening-and-the-catch) |
| E11 parametric | yes | 102 named parameters. Only the size of the letters is fixed |

## Outside

| What | How it works |
|---|---|
| `0` button | A tongue of the side wall, 6 mm wide, with a raised pad. The button of the S3 MINI is pressed from the side, so the tongue is too. Moves 0.3 mm to touch the button and about 0.3 mm more to click. At 1.5 mm the pad is level with the wall and the finger stops there. Calculated force about 4 N, of which about 2 N is the button |
| RST | 2 mm hole in the opposite side wall. A pin of 1.8 mm or less, 4 mm deep |
| LED | Print the lid in **white, natural or transparent** filament. Black at 0.6 mm hides most of the light. With a dark lid set `led_skin` to 0.01: this gives a 4.4 mm hole, to fill with transparent filament or hot glue. Never leave it open |
| USB-C | The plug goes in with its body, up to about 12.7 x 7.2 mm. The opening is 13.3 x 7.8 mm; a printed opening comes out smaller |
| J1 | Two 3.5 mm holes in the lid for the screws (blade up to 3 mm, 8 mm deep), two openings of 3.5 x 3.6 mm for wires up to about 3.0 mm with insulation |

**Not waterproof.** The lip behind the seam stops direct spray only: the seam is 0.2 mm open all round, and water can creep in. A thin film of silicone grease on the lip and tape over the two slits of the catch help. The USB opening, the slits of the `0` button and of the catch, the RST hole and the J1 openings let water in. Keep the lid from facing up, stay away from the wheel spray, let both cables hang in a loop lower than the box, and cover the J1 holes with tape.

## Opening and the catch

The two screws hold only the spark end. At the USB end the lid has two spring fingers, one on each side of the USB opening. Each has a ridge that sits 0.5 mm behind the lip of the base.

To open:

1. Undo the two M3 screws from below.
2. Lift the lid straight up at the two **corners** of the USB end, outside the slits, or on the long RST side near that end. **Never under the fingers**, right beside the USB opening: a blade there pushes the ridge deeper into its groove. The ridges have 45 degree flanks: the fingers bend out by 0.25 to 0.5 mm and let go. Calculated: 5 to 14 N for both, up to 1.0 % strain. Do not lever the fingers outwards: further than that they can break. This is a catch for now and then, not for hundreds of times.

The USB plug and its tie can stay on if the head of the tie does not touch a finger, see [Cables](#cables-and-mounting). To close, press the USB end down until both fingers click. Then **push the lid towards the J1 end while you tighten the screws**: clicking shut moves it 0.25 mm the other way, and there the catch holds only half as much.

If a finger breaks, the screws still hold the lid. Before you trust the catch on the bike, close the empty box, put the screws in and pull the USB end up by hand.

**What touches first:** the posts of the lid touch the sensor board while the seam is still 0.2 mm open. This is on purpose: the screws then clamp the board, not the seam. The gap is normal; do not tighten the screws to close it. This works for boards of 1.4 mm and more.

## Cables and mounting

| What | How |
|---|---|
| **Box on the frame** | **Floor against the tube**, two ties through the tunnels and around the tube only |
| **`0` side** | **Never a tie or Velcro over it.** A strap holds the button down: GPIO0 is then low at power-up, the ESP32 does not start the program and **records nothing** |
| USB cable | Tie 2.5 mm wide through the ledge, at its outer side, and around the body of the plug, with the **head on top of the plug**: beside it, it blocks a finger of the catch. First wind two turns of electrical tape around the plug body, to fill the 0.33 mm above the ledge. **No foam tape there**: 1 mm of it pushes the plug up and strains the socket |
| Spark wires | Bend both down along the end wall, side by side, and put a tie 2.5 mm wide through the curved slot and across them. The slot is 7 mm below the openings, with room for two wires of 3.0 mm. For stiff wires that will not bend so tightly: tie them to the frame close to the box |
| Both cables | Tie them to the frame too, close to the box |

Tunnel 2 lies under the button and the RST hole. It cannot move a few millimetres: the Dupont plugs of the S3 MINI reach down beside it. Between the boards it would leave the USB end of the box hanging free for 40 mm.

## Print

| Setting | Value |
|---|---|
| Material | PETG or ASA |
| Orientation | as in the STL: base on its floor, lid on its roof |
| Layer | 0.2 mm. The layer over the screw heads is exactly one layer |
| Walls | 4 lines of 0.4 mm |
| Infill | 25 % or more |
| Supports | none |
| Cooling | normal for PETG, with a **minimum layer time of 10 to 15 s** |
| Beside the base | a spare tower at least 26 mm high |
| Plastic | 34.8 cm³, at most 44 g of PETG |

Above 21.4 mm the `0` tongue is the only thing that is printed of the base, 6 x 1.6 mm. Without the tower and the minimum layer time it stays hot and gets soft and crooked. The tongue and the two fingers of the lid stand upright and bend across their layers. The calculated stress is low (about 10 MPa in the tongue, 20 MPa in the fingers while they click), but layers that stick badly will break there.

The lettering is in the first two layers of the lid. The insides of A, B, D, P and R are left out, because such small islands come loose from the print bed. The `0` sits close to the rounded edge: the 0.3 mm of plastic between them may not print. That is only a blemish; to change it, move the digit 0.6 mm inwards in `fusion_build.py`.

**Buy:** 2 screws M3x12, cylinder or pan head (head up to 6 mm wide and 3 mm high). Foam tape about 1 mm thick, for the lid pads. Two cable ties 2.5 mm wide and 150 mm long for the cables, two up to 4.8 mm wide for the frame.

## Assemble

1. Run a blade through the two slits of the catch: a finger that hangs on strings of plastic can crack at the first click. Try the empty box first: the lid must go straight down, with the tongue in its notch, and click at the USB end. Open it again as [described](#opening-and-the-catch). Push each M3 screw through the thin layer in the base.
2. Solder the headers of the S3 MINI **downwards**, or solder the wires. Fit the 47 ohm on D3 (not needed on a v1.1 variant C board, which has it as R6) and the 1 kohm in the wire from OUT_N to GPIO5.
3. Put in the spark-sensor board, J1 at the end with the two square openings.
4. Put the S3 MINI on its pegs, USB at the notch and button `0` at the tongue. Lay the wires **flat on the floor**, between the boards and under the S3 MINI: they pass below the antenna. Nothing over the antenna.
5. Stick foam tape on the four lid pads for the S3 MINI.
6. Lid on, press the USB end down until it clicks, then two M3x12 from below while you push the lid towards the J1 end. Stop when they get tight: they cut their thread in plastic. The seam stays about 0.2 mm open.
7. Push the wires into J1 and tighten its screws through the lid. Match SPARK and GND: **never swap them**. This is for variant C: GND on the coil tap shorts the CDI.
8. Small ties on both cables, then the box on the frame, see [Cables and mounting](#cables-and-mounting). Press `0` once to feel the click.

## Measure before printing

**First compare your S3 MINI with the photo on [wemos.cc](https://www.wemos.cc/en/latest/s3/s3_mini.html).** A copy may have its buttons, LED or USB socket in other places, or buttons that are pressed from above. Then this box does not fit.

From the maker's drawing (`dim_s3_mini_v1.0.0.pdf` on [wemos.cc](https://www.wemos.cc/en/latest/s3/s3_mini.html)): board 34.3 x 25.4 mm, corners, notch, holes, pin rows, positions of buttons, LED and USB. The outer size agrees with CNX Software and CircuitPython. The rest is estimated from photos and similar parts, or taken from the KiCad models. The exact part of J1 is not known, so measure it on your board:

| Measure | Assumed | Fits without a change | Parameter |
|---|---|---|---|
| **Thickness of the S3 MINI board** | 1.2 mm | 1.0 to 1.5 | `s3_t` |
| **How far button `0` stands out of the board edge** | 1.3 mm | 1.0 to 1.5 | `s3_btn_out` |
| Middle of button `0` above the board | 1.0 mm | 0.5 to 1.5 | `s3_btn_z` |
| Height of the USB socket above the board | 3.26 mm | 3.0 to 3.6 | `s3_usb_h` |
| **Body of your USB-C plug** | 12.5 x 7 mm | up to 12.7 x 7.2 | `plug_w`, `plug_h` |
| Length of your Dupont housings | 14 mm | up to 14.5 | `dupont_l`, then `box_h` |
| **Height of J1 above the board** | 13.8 mm (KiCad model) | up to 14.0 | `j1_h` |
| **J1: middle of the wire holes above the board** | 3.85 mm (KiCad model) | 3.6 to 4.0 | `j1_wire_z` |
| **J1: middle of the screws from the board edge** | 5.3 mm (KiCad model) | 5.1 to 5.5 | `j1_x` |
| Thickness of the spark-sensor board | 1.6 mm | 1.4 to 1.7 | `pcb_t` |
| Diameter of the spark wires, with insulation | 2.4 mm | up to about 3.0 | `j1_hole` (stays below 3.5) |

To change one: Fusion, Modify > Change Parameters, then export again. Eleven changes were tried this way (walls, clearances, board sizes, height, plug, catch, ledge). The model followed each time, with no error and no collision. New heights should be whole layers again: `check.py` says which are not.

## Check

`check.py` reads the exported files and needs no Fusion. It tests collisions with every part of both boards, the USB plug, Dupont housings and wires, putting it together, clearances, the catch, the cable ties, layer heights, wall thickness, openings against the parts behind them, distances, and the STL files. Result on 2026-12-28: all 104 pass.

**Not verified:** anything about a real print. In particular the feel and life of the `0` tongue, whether the catch clicks and holds (its force and strain are calculated with a simple beam formula and assumed values for PETG), the light through the skin, the fit of the lip, how well the small ties hold, water, and Wi-Fi range next to a metal tube.

## Build it again

1. Board model, next to the scripts:
   `kicad-cli pcb export step --subst-models -f --no-dnp --user-origin 100x122mm -o board.step ../spark-sensor.kicad_pcb`
2. In Fusion, with an empty design or this one open: run `fusion_build.py`, then `fusion_export.py`.
3. `check.py`.

**The `.f3d` is not in this repository, on purpose.** Fusion leaves pieces of its memory in every `.f3d`: the name and ids of the signed-in account were found there, and part of a sign-in token. Get the design from the Fusion project, or build it with the script.
