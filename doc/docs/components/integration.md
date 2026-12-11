---
sidebar_position: 3
---

# Integration findings — hardware remains untested

The component review separates manufacturer ratings, fitted topology and board-level evidence. ERC/DRC success is not a load rating or a fault-protection qualification.

These findings describe r3 (2026-12-11). The r2 findings (1 A series rectifiers, TVS before the PTCs, AMS1117 stability, JP1 shunt) remain true for the r2 boards ordered in September and are covered by the r2 column of the [bench acceptance matrix](../overview/bench-acceptance.md).

| Finding                                                     | Evidence and implication                                                                                                                                      | Required validation                                                                                                                 |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| PTC resistance dominates the board drop                     | BSMD1812-200-30V R1max is 0.100 ohm after a trip; the MOSFETs add at most 13–17 mOhm (12 mOhm for +5 V).                                                      | Measure input-to-header drop at the claimed currents, before and after a trip. See the [power budget](../overview/power-budget.md). |
| PD20 +12 V at 1.7 A is limited by PTC hold                  | Hold current falls to about 1.80 A at 40 °C and 1.66 A at 50 °C.                                                                                              | Treat 40 °C as the limit for that screen and confirm no nuisance trip on the bench.                                                 |
| TVS standoff is below the PD15 maximum                      | SMF12CA standoff 12 V against 12.48 V; SMF5.0CA standoff 5.0 V against 5.20 V. Breakdown starts at 13.3 V and 6.4 V.                                          | Measure TVS leakage and temperature at the highest supply voltage.                                                                  |
| Clamp voltage is not downstream absolute-maximum compliance | SMF12CA clamps at 19.9 V and SMF5.0CA at 9.2 V at their rated pulse currents.                                                                                 | Compare residual transients with actual module ratings and source impedance.                                                        |
| MOSFETs conduct in both directions                          | The reverse-polarity switches do not block reverse current once on. PD20's active discharge relies on this; a second source on a chained bus would back-feed. | Measure back-feed with inputs open and confirm two-source operation stays documented as unsupported.                                |
| Module capacitance sets PD20 startup                        | The board adds 10 µF per rail plus 100 nF bypass per header; PD20 B20 is sized for 150/150/100 µF total.                                                      | Scope startup with representative modules; do not exceed 180 µF per rail with PD20.                                                 |
| Washer envelopes contain covered copper                     | Raw and rail tracks lie 3.55–3.89 mm from H2, H3 and H5–H9, inside the 4.04 mm washer radius.                                                                 | Use insulating washers there and check for contact after assembly.                                                                  |
| Exact mechanical matches need prototypes                    | F1–F3 and D5 now follow their drawings; P1/P2 drills stay 1.30 mm against 1.20 mm.                                                                            | Check land fit, drill fit, polarity and solder joints on the first boards.                                                          |

## Bench acceptance sequence

Follow the [bench acceptance](../overview/bench-acceptance.md) page. It gives the near/far connector matrix for continuity, isolation, polarity, back-feed, static and distributed load, load steps, startup and shutdown, thermal rise and controlled faults for both r2 and r3.

## Reusable records

Each purchased part has `.claude/skills/component-cNNN/SKILL.md` and `record.json`, with a matching human page under this category. `components/review-notes.json` holds maintained research, `components/sources.json` identifies hash-checked local manufacturer PDFs, and `components/placements.json` captures the fitted pin/net/geometry inventory. The generated records explicitly retain `hardware_tested: false`.

Use the component skill for the part being changed and load the related parts it names. Run the validator after edits; regenerating a catalog is not a substitute for reviewing changed connections.
