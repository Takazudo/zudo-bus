---
title: 'Mechanical Design'
---

The board is a plain rectangle of **220 × 46 mm**, 1.6 mm thick. It is sized to lie flat across the 40HP zudo-case. The [case fit](/docs/overview/case-fit/) page has the dimensions and clearances.

- **Headers:** J101–J106 face the lower long edge and J107–J112 the upper one, at 30 mm pitch.
- **Screw terminals:** P1/P2 at the left end and P7/P8 at the right end. P1 and P7 take wires from the upper long edge, P2 and P8 from the lower one. No wire leaves over the short edges, where only 3.2 mm remain to the case wall.
- **Fixings:** twelve M3 holes. H1 and H12 are 5.5 mm from the short edges on the centre line. H2–H11 sit in pairs between the headers.
- **Test points:** TP1–TP3 sit on the protected rails beside their MOSFETs. TP6 is ground.

## Shrouded connector layout

The DEALON DW254P-2X8-L0 header has a molded shroud. The header mouths stay 1.8 mm inside the board edge, and the screw terminals 2 mm. JLCPCB can therefore add straight V-cut rails to both long edges for assembly.

The manufacturer drawing gives a 27.94 mm nominal body length for 16 pins, 2.54 mm row and pin pitch, 0.64 mm square pins and 1.02 mm PCB holes. The STEP model is a visual aid. The [drawing and component record](/docs/components/records/c4749189/) control dimensions.

## Read the board without a schematic

Every fitted part has its reference printed beside it. The rail names stand next to their terminals, LEDs and test points on the front. The back repeats the terminal names and carries the Takazudo Modular logo. `-12V` and a triangle mark pin 1 of each header, clear of the screw heads. `scripts/check-silkscreen.py` checks these labels.

## M3 hardware clears the copper

`scripts/check-mechanical.py` checks all twelve holes on both faces against generic M3 hardware. Each keep-out radius includes hole, screw and bore tolerances.

| Hardware                          | Diameter | Keep-out radius |
| --------------------------------- | -------: | --------------: |
| Screw head                        |  6.00 mm |         3.29 mm |
| Hex standoff, 5.5 mm across flats |  6.35 mm |         3.46 mm |
| ISO 7092 washer, small            |  6.00 mm |         3.54 mm |
| ISO 7089 washer, H1 and H12 only  |  7.00 mm |         4.04 mm |

**No copper lies inside these envelopes.** Between headers the plastic body starts 3.74 mm from the hole centre. **Use screw heads and washers of 6 mm or less at H2–H11.** A 7 mm washer fits only at H1 and H12. Its keep-out is also free of copper everywhere.

## Physical verification still required

- Mate a real keyed IDC cable. Check that the red stripe is at −12 V and that the plug seats fully.
- Check cable bend radius, enclosure walls and mounting hardware at both edges.
- Inspect the header housings for heat damage. JLCPCB's wave soldering usually runs hotter than DEALON's limit of 220 °C for 4 seconds.
- Check drill fit and solder joints on a prototype. Header holes are 1.02 mm against a 0.905 mm pin diagonal. Screw-terminal holes are 1.30 mm against the drawing's 1.20 mm.
- Try 6 mm M3 washers between fitted headers.

Automated PCB checks establish geometry and connectivity. They do not establish fit with a real case or cable.
