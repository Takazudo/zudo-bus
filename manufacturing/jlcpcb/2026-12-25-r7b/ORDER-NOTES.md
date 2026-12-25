# Prototype order notes r7

zudo-bus r7 distributes three regulated rails from a zudo-pd supply to twelve Eurorack headers. This package (`2026-12-25-r7b`) is ready for a **prototype order**. No supplier question has to be answered before checkout, but check the placement preview while you order. **No r7 order has been placed and no board has been tested.**

## Never order an older package

The placement files of r3, r4 and r5 put Q1, Q2 and Q3 a quarter turn wrong. r7 corrects that with +270° on those three parts. The correction is already in `pcb/cpl.csv`, so do not apply it again. r6 has the correct angles but is the older, longer board.

## 1. Upload the Gerbers and choose the PCB options

Upload `pcb/zudo-bus-gerbers.zip`. Do not upload the outer handoff ZIP.

| JLCPCB option | Choose |
| --- | --- |
| Base material | FR-4 |
| Layers | 2 |
| Dimensions | 212 × 46 mm |
| PCB quantity | 5 |
| Delivery format | Single PCB |
| PCB thickness | 1.6 mm |
| PCB colour | Free. Green is suggested. |
| Surface finish | Free. Lead-free HASL or ENIG is suggested. |
| Outer copper weight | **2 oz** |
| Board outline tolerance | Regular |
| Mark on PCB | Remove Mark |
| Confirm production file | Yes |

The board is specified with **2 oz (70 µm) finished outer copper**. The voltage budget in `source/doc/src/content/docs/overview/power-budget.md` assumes it. Leave every other option at its default.

## 2. Add assembly

| JLCPCB option | Choose |
| --- | --- |
| PCBA type | **Standard**. Economic does not offer 2 oz. |
| Assembly side | Top |
| PCBA quantity | 5, or 2 if you only want two assembled |
| Edge rails and fiducials | Added by JLCPCB |
| Confirm parts placement | Yes |
| Depanelization | Free. Boards arrive with the rails attached. JLCPCB can remove them for a fee. |

**Accept the size change to 212 × 70 mm.** The quote form makes it when JLCPCB adds the rails, and it updates the price. Two 12 mm rails go on the 212 mm edges. In the production file, check that the board between them is still 212 × 46 mm. No part reaches past the board edge. The tall parts stay at least 1.8 mm inside it.

## 3. Upload the BOM and the placement file

Upload `pcb/bom.csv` and `pcb/cpl.csv`. Select all 16 lines: 59 parts, of which 43 are SMD and 16 through-hole. Accept no substitution and drop no line. Test pads and mounting holes are not in either file. `pcb/through-hole-review.csv` lists the through-hole parts.

C4749189, the twelve-per-board header, is the scarce part. JLCPCB listed 272 on 2026-12-25. Five boards need 60 and ten need 120.

## 4. Check the placement preview

View the board from the top with P1 and P2 at the left. Correct a wrong part in the preview, and stop the order if you cannot.

| Part | Right | Wrong |
| --- | --- | --- |
| Q1, Q3 | Pin 1 at the **upper right**. Leads point up and down. | Pin 1 in any other corner, or leads pointing left and right |
| Q2 | Pin 1 at the **lower left**. Leads point up and down. | Pin 1 in any other corner, or leads pointing left and right |
| D9 | Cathode band on the **left** | Band on the right |
| LED1, LED2 | Cathode towards the **top** edge, lens down in the cutout | Cathode towards the board centre, or lens up |
| LED3 | Cathode towards the **board centre**, lens down in the cutout | Cathode towards the top edge, or lens up |
| J101–J106 | Open mouth towards the **bottom** edge | Mouth towards the board centre |
| J107–J112 | Open mouth towards the **top** edge | Mouth towards the board centre |
| P1, P7 | Wire entries towards the **top** edge | Entries towards the board centre |
| P2, P8 | Wire entries towards the **bottom** edge | Entries towards the board centre |
| D1, D3, D5 | Either way round | Off the pads |

The LEDs are reverse-mount parts. Each sits over a 2.0 × 2.5 mm cutout in the board and shines through it. If JLCPCB asks about the three cutouts, they are intended.

Resistors and capacitors have no polarity. Check only that they sit on their pads.

## 5. Check the boards when they arrive

- Break off the two edge rails if they are attached. Support the board along the cut.
- Look at the twelve header housings for heat damage. JLCPCB lists C4749189 for wave soldering, usually at 240–260 °C. The part drawing allows 220 °C for 4 seconds. Accept JLCPCB's listed process and inspect the result.
- Compare Q1–Q3, D9 and the LEDs with the table above.
- Follow `source/doc/src/content/docs/overview/bench-acceptance.md` with a current-limited supply before connecting any module.

**Check the wiring with a meter before connecting modules.** The board blocks a reversed rail, but not these mistakes:

- **+5 V and +12 V swapped** drives the +5 V rail towards +12 V.
- **GND swapped with any other wire** shifts the ground of the whole board. With −12 V, the +12 V rail is driven towards 24 V and the +5 V rail towards 17 V. With +12 V, the −12 V rail is driven towards −24 V. With +5 V, it is driven towards −17 V.

The voltage rises until the TVS conducts and the source trips. Modules may be damaged before that.

## Mount the board component side down

Print twelve legs from <https://zudo-bus.zudolab.dev/docs/overview/mounting-legs/> and use twelve M3 × 5 mm screws with heads of **6 mm or less**. Legs, screws, tape and cables are not part of this order. Print and try one leg first.

The board fits the 40HP zudo-case in its metal and printed 5 mm versions by calculation. The terminal screws face the case floor, so finish the wiring and tests first. Fit it before the rail frame. See `source/doc/src/content/docs/overview/case-fit.md`.

## Supported use

- Prototype testing with PD15 (P15 + Board B) on the left terminals P1/P2 or the right terminals P7/P8, one end only.
- The supply must provide all three regulated rails, including +5 V, and overcurrent protection on each. The bus has no fuse.
- PD20 and a second chained board are calculations only.
- Not supported: 1 oz copper, two sources, hot-plugging, an open GND conductor, and more than 180 µF of module capacitance per rail on PD20.

## What this package contains

It holds the fabrication files, source snapshots, ERC and DRC reports, case and power calculations, previews rendered from the Gerbers, and file hashes. Read the design and supplier review in `source/manufacturing/r7-review.md`. File checks do not qualify hardware: this stays an untested prototype until the bench results exist.
