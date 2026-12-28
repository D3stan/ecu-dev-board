# USB-C socket made of the board's edge

`PCBTypeC_14P` (footprint and symbol) from the KiCad library
[pcb-edge-usb-c](https://github.com/AnasMalas/pcb-edge-usb-c) by Anas Malas, [CC0 1.0](LICENSE). Copied on 2026-12-28.

Changed in this copy: only the 14-contact part is here; the symbol names this library; both the symbol and the
footprint are left out of the parts list and the position file, because there is no part to place; the footprint allows the
open mask between its contacts, which the design rule check would report. Copper, mask,
silkscreen, outline and rule areas are the author's.

What it asks of the board: 0.8 mm thick (0.6 mm also works), ENIG or hard gold on the contacts, never HASL or OSP.
