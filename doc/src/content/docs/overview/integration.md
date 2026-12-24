---
title: "Integration findings — hardware remains untested"
---

The component review separates manufacturer ratings, fitted topology and board-level evidence. ERC/DRC success is not a load rating or a fault-protection qualification.

These findings describe r5 (2026-12-24). The r2 findings (1 A series rectifiers, TVS on the raw inputs, AMS1117 stability, JP1 shunt) remain true for the r2 boards ordered in September and are covered by the r2 column of the [bench acceptance matrix](bench-acceptance.md).

| Finding                                                     | Evidence and implication                                                                                                                                                                                                | Required validation                                                                                                                            |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| No bus fuse; the source must protect each rail              | The r3 draft's PTCs (2 A hold, 4 A trip) could not act before PD15's 1.5/1.1/1.5 A PTCs or PD20's latch, and their 0.100 ohm R1max broke the 0.20 V drop budget. They were removed; the MOSFETs add at most 13–17 mOhm. | Run the controlled-short rows from the zudo-pd source and check Q1–Q3, vias and traces. Use only sources with per-rail overcurrent protection. |
| PD20 remains a screen | The source trip profile, return path and harness affect the delivered voltage. | Measure each loaded header and compare with the [budget](power-budget.md). |
| TVS standoff is below the PD15 maximum                      | SMF12CA standoff 12 V against 12.48 V; SMF5.0CA standoff 5.0 V against 5.20 V. Breakdown starts at 13.3 V and 6.4 V.                                                                                                    | Measure TVS leakage and temperature at the highest supply voltage.                                                                             |
| Clamp voltage is not downstream absolute-maximum compliance | SMF12CA clamps at 19.9 V and SMF5.0CA at 9.2 V at their rated pulse currents.                                                                                                                                           | Compare residual transients with actual module ratings and source impedance.                                                                   |
| MOSFETs conduct in both directions                          | The reverse-polarity switches do not block reverse current once on. PD20's active discharge relies on this; a second source at the other end or on a chained bus would back-feed.                                                           | Measure back-feed with inputs open and confirm two-source operation stays documented as unsupported.                                           |
| Module capacitance sets PD20 startup                        | The board adds 10 µF per rail plus 100 nF bypass per header; PD20 B20 is sized for 150/150/100 µF total.                                                                                                                | Scope startup with representative modules; do not exceed 180 µF per rail with PD20.                                                            |
| Both ends are live | The left and right terminals are the same raw input nets. The unfed end carries full rail voltage. | Cover the unused terminals. Check the polarity labels at both ends before wiring. |
| Chained boards are a calculation | PD15 totals stay inside 200 mV with a 0.3 m link; PD20 totals do not. One source protection covers both boards. | Repeat the voltage-drop, startup and short-circuit rows on the pair. |
| M3 fixing clearance | No copper lies under the washers. Between headers the plastic body is 4.05 mm from the hole centre against a 4.04 mm washer envelope. | Try the actual washers between fitted headers. |
| Case clearance is calculated | The tightest gap is 2.4 mm, at one plug in the metal case, with an assumed plug size. | Check a real board and cables in both cases. See [case fit](case-fit.md). |
| Exact mechanical matches need prototypes                    | D5 follows its drawing; the screw-terminal drills stay 1.30 mm against 1.20 mm.                                                                                                                                                  | Check land fit, drill fit, polarity and solder joints on the first boards.                                                                     |

## Bench acceptance sequence

Follow the [bench acceptance](bench-acceptance.md) page. It gives the near/far connector matrix for continuity, isolation, polarity, back-feed, static and distributed load, load steps, startup and shutdown, thermal rise and controlled faults for r2, r3 and r5.

## Reusable records

Each purchased part has `.claude/skills/component-cNNN/SKILL.md` and `record.json`, with a matching human page under this category. `components/review-notes.json` holds maintained research, `components/sources.json` identifies hash-checked local manufacturer PDFs, and `components/placements.json` captures the fitted pin/net/geometry inventory. The generated records explicitly retain `hardware_tested: false`.

Use the component skill for the part being changed and load the related parts it names. Run the validator after edits; regenerating a catalog is not a substitute for reviewing changed connections.
