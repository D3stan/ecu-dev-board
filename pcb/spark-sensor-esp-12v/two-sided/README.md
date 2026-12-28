# Two-sided variant: a placement study for a price, not a board to order

The circuit and the parts of [spark-sensor-esp-12v](../README.md), with parts on both sides and as small as it would still route on two layers. **There are no tracks.** A board made from these files does nothing; the text on its back says so.

| Top | Bottom, seen from below |
|---|---|
| ![top](render-top.png) | ![bottom](render-bottom.png) |

| | One-sided | Two-sided |
|---|---|---|
| Outline | 28 x 51.7 mm, 1448 mm2 | 23.2 x 45 mm, 1044 mm2: **28 % less** |
| Placed by JLCPCB | 45 on top | 10 on top, 35 on the bottom |
| Types | 26 | the same 26 |
| Price, 5 boards, JLCPCB's quote page, 28 December 2026 | 149.09 EUR | 181.79 EUR, **22 % more** |

Kept: all courtyards, 1 mm around SPARK, the antenna zone, both holes, the USB edge free on both sides of the board, both rows, the terminal. The rule check passes; only the missing tracks are reported (75).

**What sets the size.** Width: the terminal and one hole beside it; the module between the two rows needs nearly the same. Length, along the right edge: row J3, USB, coil, one capacitor, hole. Fewer small parts would not make it smaller. 1 to 2 mm more could go, at the cost of the converter's layout.

## The quote

The 32.70 EUR more are a second setup (24.03) and a second stencil (7.72), and under 1 EUR for parts and soldering; [all lines](../parts.md#price). The quote was made with the older D4 and USB outline; neither changes the comparison.

- `two-sided-gerbers-NOT-FOR-ORDER.zip`: 2 layers, 0.8 mm, ENIG, 23.2 x 45 mm
- `jlcpcb/bom.csv` (the same as for the one-sided board) and `jlcpcb/cpl.csv`, assembly on **both sides**, Standard

JLCPCB's [help page](https://jlcpcb.com/help/article/reflow-soldering-principles-and-precautions) says that the side with fewer or smaller parts is soldered first. That is the **bottom** here: it goes through the oven twice, so the module, the coil, the TVS, the button and the 1206 at the TVS are on top. The tallest part below is about 1.8 mm (*estimate*).

Rotations on the bottom are 180 degrees minus KiCad's, plus the correction of the part, as seen from below. All 45 parts fit their pads within 0.3 mm that way. JLCPCB has changed this rule before ([KiBot's notes](https://kibot.readthedocs.io/en/latest/notes_position.html)), so before a real order look at the preview again. On 28 December 2026 it showed every part on its pads with pin 1 and polarity right, on both sides.

## What gets worse

| | One-sided | Two-sided |
|---|---|---|
| Heat, board mean at 60 C air, 150 mA, cautious / likely | 84 / 78 C | about 93 / 85 C (*estimate*: same heat, 28 % less surface) |
| Button (80 C), LED (85 C), module | above their limits at 60 C air | about 9 C further above; at 45 C air the button has about 3 C left |
| Ground on the back | 901 mm2 in one piece, with tracks | at most 411 mm2, before tracks |
| Ground on top | in pieces, the back joins them | about 320 mm2, whole under the module |

- **Noise.** The detector sits under the module, 14 mm from the converter's switching pin and with ground above it: no worse than now. The converter is worse off: its coil is on the other side, so the switching current goes through vias, and there is no unbroken ground near it.
- **Two or four layers.** Two would probably do for the connections (*judgement, not tried*), but not for a good ground under the converter and the USB lines. For a real board take four, with a whole ground layer second from the top.
- **Repair.** All of the detector is under the module: hot air there also heats the module. R4, the trigger resistor, and OUT are still on top.
- **Hand soldering.** The terminal's SPARK pin is soldered 1 mm from R1, the +12V pin 2.6 mm from F1 and R18. A pogo clip on J3 has to clear three parts on the back.
- **Box.** The board cannot lie flat or be taped down; it hangs on two screws and its edges. A USB plug needs about 3 mm below the board in both variants, so the box does not get much thicker.
- **Bending.** 0.8 mm with ceramic capacitors on both faces has no safe side.

## Advice

**Build the one-sided board.** This one saves 5 x 7 mm, and the box is mostly set by the terminal, the USB plug and the 15 mm of free space the antenna wants. It costs heat margin, half of the ground and a second pass through assembly. It makes sense only if the space on the motorcycle is really too short by those millimetres, and then with four layers.

`./build.sh` rebuilds the files; `gen_place.py` uses `../gen_pcb.py` with other numbers.
