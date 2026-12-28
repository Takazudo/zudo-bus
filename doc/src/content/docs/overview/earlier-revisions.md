---
title: 'Earlier revisions'
description: 'What is still needed for the r2 boards ordered in September 2026, and why r3 to r6 must not be ordered.'
sidebar_position: 3
---

**Use r7 for any new order.** Only r2 was ever ordered. This page keeps what is needed to inspect and test those boards. Every other page describes r7.

**Do not order r3, r4 or r5.** Their placement files turn Q1, Q2 and Q3 a quarter turn wrong, so the parts would not match their pads.

| Revision       | Status                                                                                       | Files                                                                                         |
| -------------- | -------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- |
| r2, 2026-09-20 | Order placed. Awaiting boards.                                                               | [Package](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-09-20-r2)  |
| r3, 2026-12-11 | Do not order. Wrong Q1–Q3 angle, and the job file specifies 35 µm copper.                    | [Package](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-12-11-r3)  |
| r4, 2026-12-11 | Do not order. Wrong Q1–Q3 angle.                                                             | [Package](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-12-11-r4)  |
| r5, 2026-12-24 | Do not order. Wrong Q1–Q3 angle.                                                             | [Package](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-12-24-r5)  |
| r6, 2026-12-25 | Never ordered. Replaced by r7, which is 8 mm shorter and made for mounting with the back up. | [Package](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-12-25-r6b) |

The original 2026-09-20 package is superseded by r2, which exports U1 with the confirmed 180° placement correction. Do not apply that correction twice.

## Do not put metal hardware on H1 or H4 of an r2 board

**These two fixings reach exposed live copper.** A metal screw head or standoff at H1 touches D8 on the external +5 V input. A metal washer or standoff at H4 reaches D2 on the +12 V rail. Leave both holes empty or use nylon hardware. Copper under the other fixings is covered only by solder mask, so use insulating washers there too.

## How r2 differs from r7

| Item        | r2                                                                                                                                                                                    |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Outline     | 203 × 39 mm. It is not sized for the zudo-case.                                                                                                                                       |
| Headers     | Eight, J101–J108. Nearest the input: J101 and J105. Farthest: J104 and J108.                                                                                                          |
| Input       | P1/P2 screw terminals, or the P3–P6 FASTON tabs at the other end                                                                                                                      |
| Protection  | Series diodes and board PTCs. The TVS diodes sit on the raw inputs.                                                                                                                   |
| +5 V        | JP1 selects the on-board AMS1117 (pins 1–2) or the external supply (pins 2–3)                                                                                                         |
| Test points | TP1 +12 V rail, TP2 −12 V rail, TP3 external +5 V after D6, TP4 AMS1117 output, TP5 selector output before F4, TP6 GND. Nothing measures the +5 V rail after F4, so use a header pin. |

Three r2 legends mislead. "USE +5V IN DIRECT" is not direct, because that path still runs through D6 and D8. "+5V Rail" beside TP5 marks the point before F4, not the protected rail. "+5V IN" beside TP3 marks the point after D6.

## Expected results on r2

**External +5 V is expected to fail under load.** At 0.5 A about 3.45–3.50 V reaches the headers, because D6 and D8 together drop about 1.3 V. The ±12 V rails also lose more than 0.2 V in their diodes, and 1.2 A on +12 V exceeds the 1 A rating of D2. The AMS1117 output uses a ceramic capacitor, while the manufacturer discusses stability with solid tantalum. No +5 V load rating has been verified.

Use the [bench acceptance](../verification/bench-acceptance.md) matrix with these changes, a current-limited supply and dummy loads:

| Row   | On r2                                                                                                                                      |
| ----- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| 1     | Check continuity from the FASTON tabs as well as the screw terminals.                                                                      |
| 3     | The series diode should block a reversed input. Record the leakage.                                                                        |
| 5     | Test JP1 open, on 1–2 and on 2–3. For each, apply only +12 V, only external +5 V, then both. Record any current into the unpowered source. |
| 6–8   | Load the nearest, the farthest and then all eight headers. Stay within 1 A on +12 V and record the voltage at the header.                  |
| 9     | Skip. PD20 is not claimed for r2.                                                                                                          |
| 13–14 | A board PTC or the source should clear a rail short. A shorted TVS sits before the PTC, so only the source can clear it.                   |

Record results in [issue 11](https://github.com/Takazudo/zudo-bus/issues/11).

## The resin cover for the FASTON tabs

The [cover STL](https://github.com/Takazudo/zudo-bus/blob/main/manufacturing/jlcpcb/2026-09-20-r2/jlc3dp/faston-cover-v2.stl) slides over the unused tabs of an r2, r3 or r4 board. The [design notes](https://github.com/Takazudo/zudo-bus/blob/main/manufacturing/jlcpcb/2026-09-20-r2/jlc3dp/DESIGN-NOTES.md) give its dimensions and limits. It has not been fitted to a real board. Fit it only with power disconnected.
