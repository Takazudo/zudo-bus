---
title: 'Mechanical design'
description: 'Outline, connector and fixing positions, labels on the back, and hardware clearances.'
sidebar_position: 3
---

The board is a plain rectangle of **212 × 46 mm**, 1.6 mm thick. It is mounted **component side down** on twelve [printed legs](../build/mounting-legs.md), so the back is the face you see. The [case fit](../verification/case-fit.md) page has the clearances in the 40HP zudo-case.

- **Headers:** J101–J106 face the lower long edge and J107–J112 the upper one, at 30 mm pitch.
- **Screw terminals:** P1/P2 at the left end and P7/P8 at the right end, seen from the component side. P1 and P7 take wires from the upper long edge, P2 and P8 from the lower one. Their screws face the case floor once the board is mounted.
- **LEDs:** LED1 to LED3 sit side by side at the upper edge, next to P1.
- **Fixings:** twelve 3.2 mm holes for M3. H1 and H12 are 5.5 mm from the short edges on the centre line. H2–H11 sit in pairs between the headers.
- **Test points:** TP1–TP3 sit on the protected rails beside their MOSFETs. TP6 is ground.

## Read the board from the back

![Back of the r7 board, drawn from the Gerber files](/orders/2026-12-25-r7b/gerber-bottom.png)

| On the back                                          | Meaning                                    |
| ---------------------------------------------------- | ------------------------------------------ |
| Solid stripe with "-12V RED" at each header          | The red wire of the ribbon cable goes here |
| "-12V", "+12V", "+5V" beside the three light cutouts | The rail that the LED shows                |
| GND, −12V, +5V, +12V at each terminal                | The wire that belongs there                |
| J101–J112                                            | The header on the other side               |
| "FEED ONE END ONLY"                                  | The terminals at the other end are live    |

The front carries the same stripe, voltages and terminal names, and the reference of every fitted part. The front stripe is interrupted by the header body. `-12V` and a triangle mark pin 1. `scripts/check-silkscreen.py` compares both faces with the netlist.

## The LEDs shine through the board

LED1 to LED3 are reverse-mount parts from Lite-On, the LTST-C230 series. They are soldered on the component side, and their lenses point into milled cutouts of 2.0 × 2.5 mm. The light leaves on the back, 3.6 mm from the board edge. Copper and solder mask are kept away from the cutouts. How bright the light looks in a lit room has not been tested.

The cutouts are part of the board edge. `zudo-bus.kicad_dru` allows 0.25 mm of copper clearance at these three cutouts only. JLCPCB asks for 0.2 mm. The corners have a 0.5 mm radius, so a 1.0 mm router bit can cut them and the lens still clears them by 0.24 mm.

## What limits the length

The terminals, the three LEDs and the MOSFETs of the reverse-polarity protection share the space before the first header. The LEDs fill the gap between P1 and J107 at the edge, and Q1 and Q3 fill the gap between P2 and J101. A shorter board would need fewer ports or a smaller terminal.

## Shrouded connector layout

The DEALON DW254P-2X8-L0 header has a molded shroud. The header mouths stay 1.8 mm inside the board edge, and the screw terminals 2 mm. JLCPCB can therefore add straight V-cut rails to both long edges for assembly.

The manufacturer drawing gives a 27.94 mm nominal body length for 16 pins, 2.54 mm row and pin pitch, 0.64 mm square pins and 1.02 mm PCB holes. The STEP model is a visual aid. The [drawing and component record](../components/records/c4749189/index.mdx) control dimensions.

## M3 hardware clears the copper

`scripts/check-mechanical.py` checks all twelve holes on both faces. Each keep-out radius includes hole and screw tolerances.

| Hardware                         | Diameter | Keep-out radius |
| -------------------------------- | -------: | --------------: |
| Screw head                       |  6.00 mm |         3.29 mm |
| ISO 7092 washer, small           |  6.00 mm |         3.54 mm |
| Pole of the printed leg          |  7.00 mm |         3.79 mm |
| ISO 7089 washer, H1 and H12 only |  7.00 mm |         4.04 mm |

**No copper lies under the legs, screw heads or small washers.** Between headers the plastic body starts 4.15 mm from the hole centre, against a pole radius of 3.5 mm.

## Physical verification still required

- Print one leg and try it with a screw and a fitted board before printing twelve.
- Look at the LEDs from the back in a lit room and in the case.
- Mate a real keyed IDC cable. Check that its red wire lies on the stripe and that the plug seats fully.
- Check cable bend radius, enclosure walls and legs at both edges.
- Inspect the header housings for heat damage. JLCPCB's wave soldering usually runs hotter than DEALON's limit of 220 °C for 4 seconds.
- Check drill fit and solder joints on a prototype. Header holes are 1.02 mm against a 0.905 mm pin diagonal. Screw-terminal holes are 1.30 mm against the drawing's 1.20 mm.

Automated PCB checks establish geometry and connectivity. They do not establish fit with a real case or cable.
