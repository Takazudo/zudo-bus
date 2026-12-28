---
title: 'Bench acceptance'
description: 'Measurements that a real board must pass, from continuity to controlled faults.'
sidebar_position: 5
---

**All physical checks remain pending.** No r7 board exists yet. Record each result in [issue 11](https://github.com/Takazudo/zudo-bus/issues/11) with the instrument, supply settings, load, ambient temperature, cable and board serial. Update a component's open checks only when evidence exists.

Passing these checks makes a board fit for further prototype use. It does not qualify the design for production: that needs several boards, the intended enclosure and supply, and the supplier's DFM and placement review.

Testing an r2 board from the September order? Read [earlier revisions](https://zudo-bus.zudolab.dev/docs/overview/earlier-revisions/) first. It lists what differs.

## Test setup

Connect one regulated source with per-rail overcurrent protection and external +5 V. Use either the left terminals P1/P2 or the right terminals P7/P8. **The terminals at the other end are live when the board is fed. Cover them.**

Use dummy loads throughout. Do not connect modules during fault, sequencing or polarity tests. Start with a current-limited bench supply, then use the intended zudo-pd board.

| Item                        | Location                             |
| --------------------------- | ------------------------------------ |
| Headers nearest the MOSFETs | J101 (lower edge), J107 (upper edge) |
| Farthest headers            | J106 (lower edge), J112 (upper edge) |
| +12 V rail                  | TP1, after Q1                        |
| −12 V rail                  | TP2, after Q2                        |
| +5 V rail                   | TP3, after Q3                        |
| GND                         | TP6                                  |

Measure delivered voltage at the IDC pins with a header breakout, not only at the test points. Use pins 1–2 (−12 V), 9–10 (+12 V) and 11–12 (+5 V) against pins 3–8 (GND).

## Test matrix

**Finish every electrical row before mounting the board.** The terminals and test points face the case floor afterwards.

Start with row 0. Run each other row at the nearest and the farthest header unless it says otherwise. Limits come from the [power budget](power-budget.md) where it gives them. Every row is pending.

| #   | Test                      | Setup                                                                                                                                                                                                       | Pass criterion                                                                                                                                                                                                               |
| --- | ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0   | Supply wiring             | Bus board disconnected, supply on. Measure each wire end against the GND wire: P1.1 or P7.1 GND, P1.2 or P7.2 −12 V, P2.1 or P8.1 +5 V, P2.2 or P8.2 +12 V.                                                 | Every wire carries the voltage printed at its terminal. **The board does not block +5 V and +12 V swapped, or GND swapped with any other wire.** Repeat after any rewiring, before connecting modules.                       |
| 1   | Continuity                | Power off. All four input terminals to every pin of their rail on all twelve headers.                                                                                                                       | Each rail pin reaches its input through its MOSFET. GND pins 3–8 reach P1.1 and P7.1. P1/P7 and P2/P8 have the same pin order. Account for the MOSFET body diode when reading resistance.                                    |
| 2   | Isolation                 | Power off. Every pair of rails and each rail to GND, at the input and the far header. Inspect Q1–Q3, D9, the LEDs, IDC pin 1 and terminal orientation.                                                      | No short. Resistance is consistent with the LEDs and capacitors only.                                                                                                                                                        |
| 3   | Polarity                  | Supply limited to 50 mA. Reverse each rail one at a time, then swap +12 V and −12 V.                                                                                                                        | The rail stays at 0 V ± 0.1 V and the input current stays below the limit.                                                                                                                                                   |
| 4   | Idle voltage              | Nominal inputs without modules, then the source extremes, with each rail alone and all present.                                                                                                             | Each rail is within 0.05 V of its input and the LEDs are lit. Record leakage and gate-to-source voltage.                                                                                                                     |
| 5   | Back-feed                 | Power the +5 V rail from the far header with the inputs open.                                                                                                                                               | Record the reverse current into the +5 V input. It is expected to conduct through Q3. This configuration is unsupported.                                                                                                     |
| 6   | Static load, near         | +12 V 1.2 A, −12 V 0.8 A and +5 V 0.5 A together (PD15 target) at J101 and J107. Feed the left end, then the right end.                                                                                     | Rail plus return drop is at most 200 mV per rail. Measure the rail and GND drops separately with Kelvin leads. Delivered voltage is inside the module tolerance.                                                             |
| 7   | Static load, every header | The row 6 load at each of J101–J112 in turn, from each end.                                                                                                                                                 | Same as row 6.                                                                                                                                                                                                               |
| 8   | Distributed load          | The row 6 totals split equally across all twelve headers, from each end.                                                                                                                                    | Same as row 6.                                                                                                                                                                                                               |
| 9   | PD20 screen               | Exploratory. 1.7/1.6/0.3 A for 30 min at the far header, then 2.0/1.9/0.4 A for 20 ms. Include board and cable capacitance in the source limits first.                                                      | Drop is within the power budget. The PD20 latch does not trip at the continuous values.                                                                                                                                      |
| 10  | Load step                 | 10 % to 90 % of the row 6 current at the far header, at 1 A/µs or the load's limit.                                                                                                                         | No undershoot beyond the module tolerance. Record ringing.                                                                                                                                                                   |
| 11  | Startup and shutdown      | Switch the zudo-pd output with 50 µF and 150 µF per rail on the far header.                                                                                                                                 | Rails rise monotonically and none reverses polarity. PD20 discharge brings each rail below 1 V. Record startup order and input overshoot.                                                                                    |
| 12  | Thermal rise              | Row 6 currents for 60 min in the intended zudo-case, then row 9. Correct the result to 40 °C ambient.                                                                                                       | MOSFETs, terminals, vias, traces and TVS diodes stay within the power-budget limits and their ratings. Record emissivity, ambient and current sharing.                                                                       |
| 13  | Controlled short, rail    | 0.1 Ω across each rail at the far header, from a current-limited supply set to 3 A, then from the zudo-pd board.                                                                                            | The source protection acts (PD15 PTC, PD20 latch). Q1–Q3, vias and traces are undamaged. The rail recovers after removal.                                                                                                    |
| 14  | Controlled short, TVS     | Short D1, D3 and D5 in turn with a link.                                                                                                                                                                    | The source protection acts. The TVS sits after the MOSFET and the bus has no fuse.                                                                                                                                           |
| 15  | Overvoltage residual      | Inject a limited surge per the source's worst case on each input.                                                                                                                                           | The far-header residual stays below the module absolute maximum. Record the peak.                                                                                                                                            |
| 16  | Mechanical                | Print one [leg](https://zudo-bus.zudolab.dev/docs/build/mounting-legs/) and try it, then fit all twelve with M3 × 5 mm screws. Place the board component side down in both cases with real plugs and wires. | Screws grip and no pole splits. Poles clear the header bodies. No copper contact or mask damage. The terminals clear the floor. The result agrees with [case fit](case-fit.md), and the board goes in before the rail frame. |
| 17  | Cable stripe              | Plug a real keyed ribbon cable into one header on each long edge. Look at the back.                                                                                                                         | The red wire leaves the board under the "-12V RED" stripe.                                                                                                                                                                   |
| 18  | LED visibility            | Nominal inputs. Look at the back from arm's length in a lit room, then in the closed case.                                                                                                                  | All three lights and their voltages can be told apart. Record which is weakest.                                                                                                                                              |

**Rows 13–15 need a separately reviewed, energy-limited fixture with independent shutdown.** Set the allowable pulse energy, current and stop conditions from the fitted-part limits first. Capture peak, duration, I²t, residual voltage and recovery for each rail. Then inspect for damage and repeat rows 1 and 6. A PTC trip current alone gives no clearing time, and the 20 ms PD20 load step is not a short circuit.

If a second board is chained, repeat rows 0–8, 10–13 and 16 on the pair at PD15 totals before using it.

## Inspect the assembled boards on arrival

- Compare pin 1 of Q1–Q3, D9, the LEDs, header mouths and terminal entries with the [order page](https://zudo-bus.zudolab.dev/docs/build/ordering/).
- Look for melted or tilted header housings. Wave soldering usually runs hotter than the drawing's limit of 220 °C for 4 seconds.
- Check the solder fill at the screw terminals. Their holes are 1.30 mm against the drawing's 1.20 mm.
- Break off the edge rails, if fitted, before mounting. Support the board along the V-cut.
