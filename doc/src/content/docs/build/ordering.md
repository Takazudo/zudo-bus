---
title: 'Order the boards'
description: 'Every JLCPCB option for an r7 prototype order, on one page.'
sidebar_position: 1
---

**r7 is ready for a prototype order at JLCPCB.** Follow this page from top to bottom. No r7 order has been placed and no board has been tested.

[![Assembled r7 board with twelve shrouded headers and screw terminals at both ends](/assets/bus-preview/assembled.png)](../assembly/index.mdx)

## 1. Download three files

| Upload             | File                                                                |
| ------------------ | ------------------------------------------------------------------- |
| PCB fabrication    | [Gerber and drill ZIP](/orders/2026-12-25-r7b/zudo-bus-gerbers.zip) |
| Assembly parts     | [BOM CSV](/orders/2026-12-25-r7b/bom.csv)                           |
| Assembly positions | [CPL CSV](/orders/2026-12-25-r7b/cpl.csv)                           |

The [complete r7 bundle](/orders/2026-12-25-r7b/zudo-bus-order-2026-12-25-r7b.zip) adds sources, reports and [order notes](/orders/2026-12-25-r7b/ORDER-NOTES.txt). It is for your records. Do not upload it.

## 2. Choose the PCB options

Upload the Gerber ZIP and set these. Leave every other option at its default.

| JLCPCB option           | Choose                                     |
| ----------------------- | ------------------------------------------ |
| Base material           | FR-4                                       |
| Layers                  | 2                                          |
| Dimensions              | 212 × 46 mm                                |
| PCB quantity            | 5                                          |
| Delivery format         | Single PCB                                 |
| PCB thickness           | 1.6 mm                                     |
| PCB colour              | Free. Green is suggested.                  |
| Surface finish          | Free. Lead-free HASL or ENIG is suggested. |
| Outer copper weight     | **2 oz** (70 µm)                           |
| Board outline tolerance | Regular                                    |
| Mark on PCB             | Remove Mark                                |
| Confirm production file | Yes                                        |

## 3. Choose the assembly options

Turn on PCB assembly.

| JLCPCB option            | Choose                                                                         |
| ------------------------ | ------------------------------------------------------------------------------ |
| PCBA type                | **Standard**. Economic does not offer 2 oz.                                    |
| Assembly side            | Top                                                                            |
| PCBA quantity            | 5, or 2 if you only want two assembled                                         |
| Edge rails and fiducials | Added by JLCPCB                                                                |
| Confirm parts placement  | Yes                                                                            |
| Depanelization           | Free. Boards arrive with the rails attached. JLCPCB can remove them for a fee. |

**Accept the size change to 212 × 70 mm.** The quote form makes it when JLCPCB adds the rails, and it updates the price. Two 12 mm rails go on the 212 mm edges. In the production file, check that the board between them is still 212 × 46 mm.

**Check the three LED windows.** JLCPCB's Gerber viewer and the production file must show them as open cutouts beside P1, each 2.0 × 2.5 mm. If a window is closed, stop the order. About 0.8 mm of board remains between neighbouring windows. If JLCPCB asks about that, the windows are intended and must stay.

Then upload the BOM and the CPL. Select all 16 lines: 59 parts, 43 SMD and 16 through-hole. Accept no substitution.

## 4. Check the placement preview

View the board from the top with P1 and P2 at the left. **Correct a wrong part in the preview, and stop the order if you cannot.**

| Part       | Right                                                         | Wrong                                                       |
| ---------- | ------------------------------------------------------------- | ----------------------------------------------------------- |
| Q1, Q3     | Pin 1 at the **upper right**. Leads point up and down.        | Pin 1 in any other corner, or leads pointing left and right |
| Q2         | Pin 1 at the **lower left**. Leads point up and down.         | Pin 1 in any other corner, or leads pointing left and right |
| D9         | Cathode band on the **left**                                  | Band on the right                                           |
| LED1, LED2 | Cathode towards the **top** edge, lens down in the cutout     | Cathode towards the board centre, or lens up                |
| LED3       | Cathode towards the **board centre**, lens down in the cutout | Cathode towards the top edge, or lens up                    |
| J101–J106  | Open mouth towards the **bottom** edge                        | Mouth towards the board centre                              |
| J107–J112  | Open mouth towards the **top** edge                           | Mouth towards the board centre                              |
| P1, P7     | Wire entries towards the **top** edge                         | Entries towards the board centre                            |
| P2, P8     | Wire entries towards the **bottom** edge                      | Entries towards the board centre                            |
| D1, D3, D5 | Either way round                                              | Off the pads                                                |

Q1–Q3 already include JLCPCB's +270° offset in the CPL. The value comes from two published rotation tables and has not been seen in the preview yet, so look at these three first. If they are right, change nothing. The LEDs need no offset: JLCPCB's own library footprint has pin 1, the cathode, on the same side as ours. This has not been seen in the preview either.

## Stock was enough on 2026-12-25

The twelve-per-board header C4749189 is the scarce part. JLCPCB listed **272**. Five boards need 60 and ten need 120. Every other line has more than 4,000. For the three LEDs it listed 24,521 (red), 9,094 (green) and 7,819 (blue).

If it sells out, BOOMELE C9142 is the fallback. Its pinout, pitch, body and key match by drawing. Its mouth sits 0.4 mm further out, and its JLCPCB rotation is not verified.

## Compare your upload with these renders

An independent parser drew these from the fabrication ZIP. It draws the LED windows as outlines, not as open holes.

![Front of the r7 board from the Gerber files](/orders/2026-12-25-r7b/gerber-top.png)

![Back of the r7 board from the Gerber files, seen from below](/orders/2026-12-25-r7b/gerber-bottom.png)

## When the boards arrive

1. Break off the two edge rails if they are attached. Support the board along the cut.
1. Inspect the header housings for heat damage. JLCPCB's wave soldering usually runs at 240–260 °C, and the header drawing allows 220 °C for 4 seconds.
1. Compare Q1–Q3, D9 and the LEDs with the table above.
1. **Check the supply wires with a meter before connecting modules.** The board does not stop [+5 V and +12 V swapped, or GND swapped with any other wire](../design/circuit-diagrams.mdx).
1. Follow [bench acceptance](../verification/bench-acceptance.md) with a current-limited supply.
1. Mount the board component side down on the twelve [printed legs](./mounting-legs.md). They are not part of this order.

Use one PD15 supply at one end. PD20 and chained boards are [calculations only](../verification/power-budget.md).

## Do not order an earlier package

r3, r4 and r5 place Q1–Q3 a quarter turn wrong. r6 has the correct angles but is the older, longer board. See [earlier revisions](../overview/earlier-revisions.md).
