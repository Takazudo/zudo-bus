---
title: 'Mechanical Design'
---

The board is a plain rectangle of **220 × 42 mm**, 1.6 mm thick. It is sized to lie flat across the 40HP zudo-case. The [case fit](/docs/overview/case-fit/) page has the dimensions and clearances.

- **Headers:** J101–J106 face the lower long edge and J107–J112 the upper one, at 30 mm pitch.
- **Screw terminals:** P1/P2 at the left end and P7/P8 at the right end. P1 and P7 take wires from the upper long edge, P2 and P8 from the lower one. No wire leaves over the short edges, where only 3.2 mm remain to the case wall.
- **Fixings:** twelve M3 holes. H1 and H12 are 5.5 mm from the short edges on the centre line. H2–H11 sit in pairs between the headers.
- **Test points:** TP1–TP3 sit on the protected rails beside their MOSFETs. TP6 is ground.

## Shrouded connector layout

The DEALON DW254P-2X8-L0 header has a molded shroud. Its housing projects about 0.5 mm beyond the board edge.

The manufacturer drawing gives a 27.94 mm nominal body length for 16 pins, 2.54 mm row and pin pitch, 0.64 mm square pins and 1.02 mm PCB holes. The STEP model is a visual aid. The [drawing and component record](/docs/components/records/c4749189/) control dimensions.

## M3 hardware clears the copper

`scripts/check-mechanical.py` checks all twelve holes on both faces against generic M3 hardware. Each keep-out radius includes hole, screw and bore tolerances.

| Hardware                          | Diameter | Keep-out radius |
| --------------------------------- | -------: | --------------: |
| Screw head                        |  6.00 mm |         3.29 mm |
| Hex standoff, 5.5 mm across flats |  6.35 mm |         3.46 mm |
| ISO 7089 washer                   |  7.00 mm |         4.04 mm |

**No copper lies inside these envelopes.** Between headers the plastic body is 4.05 mm from the hole centre, which leaves only 0.01 mm beside a washer. Use insulating washers and check your actual hardware.

## Physical verification still required

- Mate a real keyed IDC cable. Check that the red stripe is at −12 V and that the plug seats fully.
- Check cable bend radius, connector overhang, enclosure walls and mounting hardware at both edges.
- Confirm the soldering process against DEALON's limit of 220 °C for 4 seconds.
- Check drill fit and solder joints on a prototype. Header holes are 1.02 mm against a 0.905 mm pin diagonal. Screw-terminal holes are 1.30 mm against the drawing's 1.20 mm.
- Try M3 washers between fitted headers.

Automated PCB checks establish geometry and connectivity. They do not establish fit with a real case or cable.
