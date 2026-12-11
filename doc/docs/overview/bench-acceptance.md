---
sidebar_position: 8
---

# Bench acceptance — every physical check is pending

This procedure covers the r2 prototype boards ordered on 2026-09-20 and the r3 revision. No board has been measured. Record each result with the instrument, supply settings, load, ambient temperature, cable and board serial. Update a component's open checks only when evidence exists.

Passing these checks makes a board fit for further prototype use. It does not qualify the design for production: that needs several boards, the intended enclosure and supply, and the supplier's DFM and placement review.

## Test points and connectors

| Item                  | r2 (existing prototype)                    | r3 (revised)                    |
| --------------------- | ------------------------------------------ | ------------------------------- |
| Bus input             | P1/P2 screw terminals or P3–P6 FASTON tabs | Same                            |
| Nearest IDC headers   | J101 (bottom), J105 (top), x = 46.5 mm     | Same                            |
| Farthest IDC headers  | J104 (bottom), J108 (top), x = 154.5 mm    | Same                            |
| +12 V rail test point | TP1                                        | TP1 (after Q1)                  |
| −12 V rail test point | TP2                                        | TP2 (after Q2)                  |
| +5 V rail test point  | TP3 is the LDO output, TP5 is before F4    | TP3 (after Q3, protected rail)  |
| GND test point        | TP6                                        | TP6                             |
| +5 V source           | JP1 selects LDO (1–2) or external (2–3)    | External +5 V only, no selector |

Measure delivered voltage at the IDC pins with a header breakout, not only at the test points. Use pin 1–2 (−12 V), 9–10 (+12 V), 11–12 (+5 V) against pins 3–8 (GND).

## Test matrix

Run each row at the nearest and the farthest header unless the row says otherwise. Use a current-limited bench supply first, then the intended zudo-pd board. "Pass" values come from the [power budget](power-budget.md) where it gives them; otherwise the row states its own limit.

| #   | Test                   | Setup                                                                                                                                     | Pass criterion                                                                                                                                                   | r2                                               | r3      |
| --- | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ | ------- |
| 1   | Continuity             | Power off. Each input terminal and FASTON tab to every IDC pin of its rail, near and far.                                                 | Each rail pin reaches its input; GND pins 3–8 reach P1.1 and P4.                                                                                                 | Pending                                          | Pending |
| 2   | Isolation              | Power off. Every pair of rails and each rail to GND, at the input and at the far header.                                                  | No short; resistance consistent with LEDs and capacitors only.                                                                                                   | Pending                                          | Pending |
| 3   | Polarity               | Current-limited supply at 50 mA. Apply each rail reversed, one at a time, then +12/−12 swapped.                                           | r3: rail stays at 0 V ± 0.1 V, input current below the limit. r2: diode blocks; record leakage.                                                                  | Pending                                          | Pending |
| 4   | Idle voltage           | Nominal inputs, no modules.                                                                                                               | Each rail within 0.05 V of its input at near and far headers; LEDs lit.                                                                                          | Pending                                          | Pending |
| 5   | Selector and backfeed  | r2: JP1 open, 1–2, 2–3, each with only +12 V, only external +5 V, and both. r3: power the +5 V rail from the far header with inputs open. | r2: record +5 V and any current into the open source. r3: record reverse current into the +5 V input (expected: conducts through Q3; unsupported configuration). | Pending                                          | Pending |
| 6   | Static load, near      | Electronic loads at J101/J105: +12 V 1.2 A, −12 V 0.8 A, +5 V 0.5 A simultaneously (PD15 claim).                                          | Rail + return drop ≤ 0.20 V per rail; delivered voltage inside the module tolerance in the power budget.                                                         | Pending (r2 +5 V expected to fail through D6+D8) | Pending |
| 7   | Static load, far       | Same currents at J104/J108, both input types.                                                                                             | Same as row 6.                                                                                                                                                   | Pending                                          | Pending |
| 8   | Distributed load       | Same totals split across all eight headers.                                                                                               | Same as row 6.                                                                                                                                                   | Pending                                          | Pending |
| 9   | PD20 screen            | r3 only: 1.7/1.6/0.3 A continuous for 30 min at the far header, then 2.0/1.9/0.4 A for 20 ms.                                             | Drop within the power budget (screw input); PD20 latch does not trip at continuous values.                                                                       | Not claimed                                      | Pending |
| 10  | Load step              | 10 %→90 % of row 6 current, 1 A/µs or the load's limit, at the far header.                                                                | No undershoot beyond the module tolerance; record ringing.                                                                                                       | Pending                                          | Pending |
| 11  | Startup and shutdown   | Switch the zudo-pd output with 50 µF and 150 µF per rail on the far header.                                                               | Monotonic rise; no rail reverses polarity; PD20 discharge brings rails below 1 V.                                                                                | Pending                                          | Pending |
| 12  | Thermal rise           | Row 6 currents for 60 min, then row 9 for r3, at 25 °C and corrected to 40 °C ambient.                                                    | MOSFET, terminal, via and trace rise within the power-budget limits; no part above its rating.                                                                   | Pending                                          | Pending |
| 13  | Controlled short, rail | 0.1 Ω short across each rail at the far header from a current-limited supply set to 3 A, then from the zudo-pd board.                     | r3: the source protection acts (PD15 PTC, PD20 latch); no damage to Q1–Q3, vias or traces; rail recovers after removal. r2: the board PTC or source acts.        | Pending                                          | Pending |
| 14  | Controlled short, TVS  | Short D1, D3 and D5 in turn with a link.                                                                                                  | r3: the source protection acts (the TVS is after the MOSFET; the bus has no fuse). r2: the source must limit; the board PTC does not see this fault.             | Pending                                          | Pending |
| 15  | Overvoltage residual   | Inject a limited surge per the source's worst case on each input.                                                                         | Far-header residual below the module absolute maximum; record peak.                                                                                              | Pending                                          | Pending |
| 16  | Mechanical             | Fit M3 hardware and the cover; check washer insulation at H2, H3, H5–H9; check IDC cable key and red stripe at pin 1.                     | No copper contact; cable seats keyed with stripe at −12 V.                                                                                                       | Pending                                          | Pending |

## Supplier checks are pending

- JLCPCB part match, stock and placement preview for every part, including Q1–Q3 pin 1.
- DEALON solder profile against the 220 °C / 4 s limit.
- 2 oz outer copper and P1/P2 drill acceptance.
- JLC3DP resin grade for the cover.

Record results in [issue 11](https://github.com/Takazudo/zudo-bus/issues/11), the physical-acceptance tracker.
