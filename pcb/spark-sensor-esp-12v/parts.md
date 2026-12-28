# Parts, with live JLCPCB data

Read on 28 December 2026, 10:54 (D4: 11:15), from the parts search of jlcpcb.com (type, stock, price for one piece in USD). Stock moves every hour; check it again when ordering.

The module forces **Standard** assembly, where every type costs 1.53 USD, Basic or Extended ([price page](https://jlcpcb.com/help/article/pcb-assembly-price)). So the board uses few types, not many Basic ones: one 100 nF for all places, also the 60 V one; one 10 uF; one 100 ohm for both LEDs; the feedback divider from values that were there already.

| Ref | Part | LCSC | Type | Stock | USD | Why this one |
|---|---|---|---|---|---|---|
| U1 | ESP32-S3-MINI-1-N8, 8 MB | C2913206 | Extended | 13,191 | 4.698 | As on the older board. Standard assembly only, with X-ray |
| U2 | LMR51606YFDBVR, buck 0.6 A, 1.1 MHz, SOT-23-6 | C22439294 | Extended | **2,997** | 1.144 | 4 to 65 V, 70 V for a moment, no diode needed, constant frequency. **Smallest stock: look first.** Spare below |
| D2 | 1N4007W, 1 A, 1000 V, SOD-123FL | C18199088 | Extended | 2,475,226 | 0.009 | Sees up to 370 V backwards (*simulated*) |
| D3 | RB160M-60, Schottky 1 A, 60 V, SOD-123F | C84992 | Extended | 27,662 | 0.147 | USB to VIN: low drop, and VIN may reach 56 V. Not two in series: too little would be left of 4.5 V at the plug |
| D4 | SMB10J33A, TVS 1000 W (LGE), SMB | C7429895 | Extended | **1,875** | 0.193 | Quiet at 35 V, clamps below 60 V also at 85 C: 53.3 V at 18.8 A. The 600 W type SMBJ33A (C353366, 63,001 in stock) fits the same pads but reaches 61 V when hot, too much for D3. The 30 V type would conduct in the 35 V load dump, the 36 V type lets too much through |
| F1 | JFC1206-1100FS, 1 A, 63 V DC, breaks 50 A | C136343 | Extended | 16,978 | 0.045 | I2t 0.10 A2s: 17 times what the strongest pulse needs |
| L1 | FNR4030S100MT, 10 uH, 2.4 A, 4 x 4 x 3 mm | C167879 | Extended | 173,047 | 0.047 | Shielded, 130 mohm |
| C11, C13 | 2.2 uF 100 V X7R 1206 | C577211 | Extended | 1,934,649 | 0.106 | Two, because with one the strongest pulse 2a reaches 58 V at D3 when D4 is hot |
| C3, C4, C5 | 10 uF 16 V X7R 0805 | C380347 | Extended | 420,523 | 0.031 | X7R: the board gets warm |
| C2, C6, C8, C9, C10, C12 | 100 nF 100 V X7R 0603 | C113803 | Extended | 211,368 | 0.011 | One type, good for C10 at VIN |
| C7 | 1 uF 25 V X7R 0603 | C29936 | Extended | 3,564,901 | 0.008 | |
| U3 | 74LVC1G17W5-7, Schmitt buffer, SOT-23-5 | C151394 | Extended | 16,479 | 0.111 | As on the older board |
| U4 | USBLC6-2SC6, SOT-23-6 | C7519 | Extended | 43,745 | 0.166 | As on the older board |
| Q1 | MMBT3904, SOT-23 | C20526 | Basic | 3,074,042 | 0.010 | As on the older board |
| D1 | 1N4148WS, SOD-323 | C2128 | Basic | 3,613,595 | 0.010 | As on the older board |
| R1, R2, R3 | 3.0k 1 % 0805 | C17661 | Basic | 1,159,081 | 0.003 | 150 V each |
| R4 | 150R 1 % 0805 | C17471 | Basic | 510,595 | 0.003 | Trigger level, to swap by hand |
| C1 | 2.2 nF 5 % C0G 0805 | C28260 | Basic | 83,558 | 0.037 | |
| R5, R17 | 22k 1 % 0603 | C31850 | Basic | 2,686,932 | 0.002 | |
| R6, R16 | 100k 1 % 0603 | C25803 | Basic | 15,029,412 | 0.002 | |
| R7, R11, R12, R19 | 1k 1 % 0603 | C21190 | Basic | 29,774,239 | 0.002 | R19 keeps the USB contacts near 0 V |
| R8, R9 | 5.1k 1 % 0603 | C23186 | Basic | 11,565,791 | 0.002 | CC1 and CC2 |
| R10, R15, R18 | 10k 1 % 0603 | C25804 | Basic | 51,887,154 | 0.001 | |
| R13, R14 | 100R 1 % 0603 | C22775 | Basic | 10,795,390 | 0.001 | About 2 to 6 mA in LED1 (*estimate*). A shorted LED wire takes 33 mA from the pin at most |
| SW1 | Button TS-1088-AR02016 | C720477 | Basic | 1,136,022 | 0.050 | Made for 80 C only, see the heat table |
| LED1 | KT-0805G, green | C2297 | Basic | 3,029,051 | 0.016 | |

26 types: 13 Extended, 13 Basic. Parts for one board: about 7 USD.

Not from JLCPCB: J1, a three-way 5.08 mm screw terminal. J2, the USB-C socket, is the board itself.

## Price

JLCPCB's quote page, 28 December 2026, 5 boards, 0.8 mm, ENIG, Standard assembly, parts placement confirmed, in EUR. Without shipping and tax. The two columns were quoted with the 600 W type for D4 and without the production file check. The files as they are now cost **150.69** on one side: parts 36.39 with the 1000 W type, production file check 0.98, the rest as below.

| | One side | [Both sides](two-sided/README.md) |
|---|---|---|
| Boards | 17.92 | 17.92 |
| Setup | 24.03 | 48.06 |
| Stencil | 7.72 | 15.44 |
| Parts | 35.75 | 36.64 |
| Feeders, 26 types | 37.61 | 37.61 |
| Soldering | 2.02 | 2.09 |
| Fixture | 15.44 | 15.44 |
| X-ray | 7.70 | 7.70 |
| Small fees | 0.89 | 0.89 |
| **Total** | **149.09** | **181.79** |

## Converters looked at

| Part | Input | Why not |
|---|---|---|
| LMR16006X (C87080), 59,996 in stock, 0.53 USD | 60 V | **The spare**: same pins and pads, but it needs an extra Schottky diode at SW, so a small change of the board. Its limit is only 4 V above the strongest pulse |
| LMR36506 | 65 V | Costs 1.56 USD, 2 x 2 mm package with hidden pads |
| LMR14006 | 40 V | Below the 44 to 56 V of pulse 2a |
| TPS560430 | 36 V | The TVS would have to clamp below 36 V and stay quiet at 35 V |
| AP63203, TPS54202 | 32 V, 28 V | Below the load dump |
