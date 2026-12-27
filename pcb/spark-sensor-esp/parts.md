# Parts, with live JLCPCB data

Read on 27 and 28 December 2026 from the parts search of jlcpcb.com (type, stock, price for small numbers). Stock moves every hour; check it again when ordering. A second source, the public jlcsearch database, gave the same types for the parts compared, but older stock numbers.

"Basic" and "Preferred" parts have no loading fee in economic assembly; each "Extended" type has one (about 3 USD).

## On the board

| Ref | Part | LCSC | Type | Stock | Why this one |
|---|---|---|---|---|---|
| U1 | ESP32-S3-MINI-1-N8, 8 MB flash, PCB antenna | C2913206 | **Extended** | 13,221 | The smallest S3 module with antenna and 8 MB. 4.70 USD |
| U2 | TLV1117LV33DCYR, 3.3 V, 1 A, SOT-223 | C15578 | **Extended** | 19,406 | Needs only 0.23 V more than its output at 500 mA, stable with ceramic capacitors |
| U3 | 74LVC1G17W5-7, Schmitt buffer, SOT-23-5 | C151394 | **Extended** | 16,496 | Clean edge from the slow recovery of C1 |
| J2 | USB-C socket TYPE-C-31-M-12, 16 pins | C165948 | **Extended** | 175,446 | No USB-C socket is Basic or Preferred |
| Q1 | MMBT3904, SOT-23 | C20526 | Basic | 3,095,091 | As v1 |
| D1 | 1N4148W, SOD-123 | C81598 | Basic | 2,647,766 | Holds Q1's emitter at +0.8 V on positive pulses |
| R1, R2, R3 | 3.0k 1 % 0805 | C17661 | Basic | 1,179,001 | 150 V each, 133 V at 400 V input |
| R4 | 150R 1 % 0805 | C17471 | Basic | 600,123 | Trigger level, to swap by hand |
| C1 | 2.2 nF 5 % C0G 0805 | C28260 | Basic | 85,318 | C0G does not change with voltage or temperature |
| R5 | 22k 1 % 0603 | C31850 | Basic | 2,751,991 | |
| R6 | 100k 1 % 0603 | C25803 | Basic | 15,639,004 | |
| R7, R11, R14 | 1k 1 % 0603 | C21190 | Basic | 30,737,261 | |
| R8, R9 | 5.1k 1 % 0603 | C23186 | Basic | 11,605,631 | |
| R10, R12, R13 | 10k 1 % 0603 | C25804 | Basic | 53,519,889 | |
| R15 | 47R 1 % 0603 | C23182 | Basic | 822,497 | |
| R16 | 120R 1 % 0603 | C22787 | Basic | 3,078,965 | |
| C2, C6, C8 | 100 nF 50 V X7R 0603 | C14663 | Basic | 30,117,698 | |
| C3, C4 | 10 uF 25 V X5R 0603 | C96446 | Basic | 4,895,499 | |
| C5 | 22 uF 25 V X5R 0805 | C45783 | Basic | 3,758,756 | |
| C7 | 1 uF 50 V X5R 0603 | C15849 | Basic | 11,807,125 | |
| SW1 | Button TS-1088-AR02016, 3.9 x 3 x 2 mm | C720477 | Basic | 1,153,611 | |
| LED1 | KT-0805G, green 525 nm, 175 to 430 mcd at 5 mA | C2297 | Basic | 3,069,113 | Brighter at 5 mA than the Basic red one (C84256, 195 mcd at 20 mA) |

22 types: 4 Extended, 0 Preferred, 18 Basic.

Not from JLCPCB: J1, a 5.08 mm two-way screw terminal like the one on v1 (footprint of the Phoenix MKDS 1,5/2-5,08), soldered by hand.

## Looked at and not used

| Part | Why not |
|---|---|
| AMS1117-3.3 (C6186), the only Basic 3.3 V regulator for this current | Needs up to 1.3 V: at 4.5 V input it leaves 3.2 V. It also needs an output capacitor with some series resistance |
| **C48937499, sold under the same name "TLV1117LV33DCYR"** | Its listing says 1.2 V dropout. **Do not accept it as a substitute for C15578** |
| LDL1117S33R (C435835, Extended, 15,367) | A good second choice with the same pins, if C15578 runs out |
| Regulators in SOT-23-5 | About 200 C/W: too hot at 60 C |
| 2 x 2.2k 0805 as on v1 | 200 V on each at 400 V, for a 150 V part |
| USBLC6-2SC6 USB protection (C7519, Extended) | A fifth Extended type, for a socket that is used on a desk and with a power bank inside a box |
| 82R 0805, 3.3 nF 0805 | None found as Basic or Preferred |
