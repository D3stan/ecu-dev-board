# spark-sensor-esp-12v: the ESP board, fed by the motorcycle's battery

`../spark-sensor-esp/` with two changes: it runs from the 12 V of the motorcycle, and its USB-C socket is the board edge itself (KiCad library `PCB_USBC`, footprint `PCBTypeC_14P`, by Anas Malas, CC0). Requirements B1, B2, B4, B5, B7 to B13 of `../spark-sensor-esp/REQUIREMENTS.md` still hold. These replace B3 and B6 or are new.

| # | Requirement |
|---|---|
| C1 | **One plug-in point.** +12 V, GND and SPARK are together at the CDI. One 5.08 mm terminal, three ways: `+12V`, `GND`, `SPARK`, ground in the middle, fitted by hand, also usable as solder pads. One ground wire only: a second one would lead spark current through the board. |
| C2 | **Runs** from 6 to 18 V for ever and through starting the engine (dips to 6 V). 5 V from USB alone is enough too, down to 4.5 V at the plug. |
| C3 | **Survives**, each stated with its source: battery the wrong way round for ever; 24 V for minutes and a failed regulator, as high as the parts allow; the load dump of ISO 16750-2 with central suppression (35 V); the pulses 1, 2a, 3a and 3b of ISO 7637-2 for 12 V; all of them also with the TVS at 85 C. Say what it does not survive. The load dump without suppression (79 to 101 V) is not required: it may blow the fuse. |
| C4 | A fault on the board must not burn the bike's wiring: a fuse, on the board or in the wire, chosen and written down. |
| C5 | 3.3 V comes from a switching regulator straight from the input, with no linear regulator behind it if ripple allows: at 60 C air every part stays at least 15 C below its limit at 150 mA average. It holds the module's Wi-Fi peaks. Ripple as Espressif's hardware guidelines ask. |
| C6 | USB and battery may be connected together. Neither feeds the other, and the contacts at the board edge never carry battery voltage, also when a part leaks. |
| C7 | The switching noise must not make edges on the spark input or cost Wi-Fi range: regulator, coil and their loop away from the spark input and the antenna. |
| C8 | `PCBTypeC_14P` as its author asks: board **0.8 mm**, gold finish (ENIG), both CC resistors, no power copper where the latch rubs. It is for flashing and service, not for daily use: tens to hundreds of plug-ins. A plug body of 12.5 x 7 mm must reach the board edge. Copy the footprint into the project, with its licence. The outline must let a plug in at JLCPCB's +-0.2 mm and have no slot under 1.0 mm: tongue 6.60 mm, 8.60 mm wall to wall, slots 1.00 mm. |
| C9 | **Not enormous:** parts on one side, about 28 x 55 mm or less. Smaller if it fits without weakening C3, C7 or the 1 mm around SPARK. |
| C10 | For a price comparison: the same circuit with parts on both sides, as small as it really gets, as a placement with outline, BOM and position file. No routing needed until it is chosen. Done: [22 % dearer](parts.md#price), not chosen. |

Not wanted: battery charging, switching itself off, measuring the battery, CAN, more inputs.
