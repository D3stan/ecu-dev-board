# Enclosure for spark-sensor v1 + WEMOS S3 MINI

One 3D-printed box for both boards, in the style of the first one (`../enclosure/`, 45.2 x 29.2 x 28 mm). Goes on a motorcycle, powered by a USB power bank.

| # | Requirement |
|---|---|
| E1 | Holds the spark-sensor board (38 x 22 x 1.6 mm, two M3 holes) and a WEMOS / LOLIN S3 MINI. Neither can rattle or slide. |
| E2 | Compact, not cramped: outer height no more than about 28 mm, like the first box. Choose the arrangement (side by side, end to end, stacked) by comparing real sizes, and write down why. |
| E3 | Works with soldered wires **and** with Dupont plugs on J2 and on the S3 MINI pins, header pins soldered downwards. If both cannot fit within E2, soldered wires win and the README says so. |
| E4 | Room for the hand-fitted parts: 47 ohm through-hole resistor on the D3 pads, 1 kohm in the wire from OUT_N to GPIO5. |
| E5 | From outside, closed: the USB-C plug goes fully in, with its plastic body; the two screws of J1 can be turned and both wires go in; the `0` button (GPIO0, the box's only button) can be pressed; reset can be reached with a pin. |
| E6 | The LED light of the S3 MINI can be seen from outside, without a hole that lets water straight in. |
| E7 | Nothing metal of ours near the antenna, and the 150 V side (J1, R1, R2) away from the S3 MINI and from fingers. |
| E8 | Can be strapped down with cable ties or Velcro (slots, like the first box). The spark wire and the USB cable must not pull on the boards. |
| E9 | Prints without supports on an ordinary 0.4 mm FDM printer: walls at least 1.6 mm, clearances 0.2 to 0.3 mm, no unsupported overhang beyond 45 degrees except short bridges. PETG or ASA. |
| E10 | Closes with the same screws or method as the first box, and opens again without breaking. |
| E11 | Fully parametric Fusion design: named user parameters for wall, clearances, heights and board sizes; both boards in it as reference bodies. |

Labels as on the first box: SPARK, GND, USB, and the button.

Deliverables: the Fusion design in the project "ECU DEV Board", folder "spark-sensor enclosure"; here an `.f3d`, a STEP of the assembly, one STL per printed part in print orientation, renders, and a README with sizes, print settings, screws and assembly order.

Checked by numbers, not by eye: no body of a board touches a printed body except where it rests; every opening against the part behind it.
