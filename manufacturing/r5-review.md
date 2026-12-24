# Hold r5 checkout pending process and electrical review

Reviewed 2026-12-24 UTC. No order, reservation, upload, assembly trial or bench measurement was made. Keep [physical acceptance #11](https://github.com/Takazudo/zudo-bus/issues/11) open. The protection circuit is unchanged from r4, so its open margins carry over. The outline, connectors, routing and population of 59 parts are new.

## Protection margins require measurements

The PD15 input magnitude maxima in `scripts/power-budget.py` exceed every fitted TVS working standoff. Use the no-load case so no helpful series drop is assumed. The separation from minimum breakdown at the specified test current cannot guarantee leakage above standoff.

| Protected rail | Input maximum | Standoff | Breakdown band | Leakage at standoff | Pulse clamp |
| --- | ---: | ---: | --- | --- | --- |
| +12 V, D1 | 12.48 V | 12 V | 13.3–14.7 V at 1 mA | 2.5 µA | 19.9 V at 10.1 A |
| −12 V, D3 | 12.37 V | 12 V | 13.3–14.7 V at 1 mA | 2.5 µA | 19.9 V at 10.1 A |
| +5 V, D5 | 5.20 V | 5 V | 6.40–7.25 V at 10 mA | 1.6 mA | 9.2 V at 21.7 A |

See [Jingdao SMF12CA](../components/sources/C353317.pdf) and [FUXINSEMI SMF5.0CA](../components/sources/C908214.pdf), electrical tables at room temperature. D5 note 6 doubles the 800 µA row for bidirectional devices. Measure isolated TVS current at operating extremes including hot soak. Capture residual at both the TVS and load under the actual source waveform. Compare against the lowest downstream absolute maximum including capacitors and modules. A pulse clamp cannot absorb sustained regulator failure. Higher standoff family rows SMF13CA and SMF6.0CA raise the quoted residual to 21.5 V and 10.3 V respectively at different peak currents. Defer substitution until surge requirements, exact parts, land patterns and supply are verified.

- [Q1 AO4407A](../components/sources/C16072.pdf) and [Q2 AO4468](../components/sources/C87410.pdf) have ±25 V and ±20 V gate limits. Static drives approach −12.48 V and +12.37 V. A 19.9 V excursion with grounded gates leaves only 0.1 V on Q2 before overshoot. [D9](../components/sources/C260889.pdf) has 13.8–15.6 V specified at 5 mA. With R5 at 10 kΩ, assuming that voltage gives just 0.43–0.61 mA at 19.9 V. The test-current band cannot be used as a guaranteed dynamic clamp. Scope gate to source directly.
- [Q3 UMW AO4409 C347462](../components/sources/C347462.pdf) is the −30 V P-channel part with ±20 V gate limit. Its electrical table specifies 12 mΩ maximum at −4.5 V, −10 A. At 4.81 V nominal low input only 310 mV remains for loss before dropping below that drive magnitude. Use protected-source voltage for this check. Its 4.5 V charge row has inconsistent typical and maximum values. Avoid deriving a guaranteed startup time from it.
- During startup the body diode initially charges the protected rail. Check gate slew, inrush, reverse current, shutdown and restart with the intended cable and module capacitance. For example, 150 µF plus nominal 10 µF bulk charged to 12 V in 1 ms alone needs 1.92 A average before other loads. Measure actual ramps and device dissipation. PD15 PTC hold currents of 1.5/1.1/1.5 A give no clearing-time guarantee. PD20 latch thresholds near 2/1.9/0.44 A require a separate transient screen. Capture current versus time through trip and recovery, integrate resistive loss using actual branch currents and compare FET stress with pulse SOA. A steady copper rise screen cannot establish short-duration temperature. Require per-rail source protection, one source and external regulated +5 V only.

## Confirm assembly service before approving the layout

[JLCPCB fabrication](https://jlcpcb.com/capabilities/pcb-capabilities) offers two-layer FR4 with finished 2 oz outer copper. Its [copper guide](https://jlcpcb.com/help/article/jlcpcb-copper-weight) gives 0.16 mm minimum trace and space for 2 oz. Confirm 70 µm nominal on both faces, finished thickness 1.6 mm, and minimum guaranteed copper and barrel plating. [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) include top-side SMT and through-hole placement. The FAQ lists 70 × 70 mm minimum Standard single-board size. At 220 × 42 mm obtain explicit service approval or review a supplier panel with rails and depanel clearance. The connector mouths overhang both long edges by about 0.5 mm, so rails on those edges need a gap.

Review the actual placement preview against native KiCad coordinates. In the top view, Q1 and Q3 pin 1 is upper right and Q2 pin 1 is lower left. The D9 cathode is on the left. The LED1 cathode is on −12 V, and the LED2 and LED3 anodes are on +12 V and +5 V. No legacy U1 offset applies.

### Alternate population for process review only

Keep the complete 16-line BOM canonical. If connector processing is unavailable, separate both connector purchasing lines from the service BOM and CPL. Leave 43 SMD placements on 14 lines. A qualified second operation must fit the following 16 parts after reflow, with documented process approval and independent inspection.

1. Fit P1, P2, P7 and P8 C8465. Confirm lead fit and solder fill with 1.30 mm drills versus 1.20 mm recommended. The wire entries of P1/P7 face the top long edge and those of P2/P8 the bottom long edge. Check pins 1/2 against GND/−12 V on P1/P7 and +5/+12 V on P2/P8.
2. Fit J101–J112 DEALON C4749189 with pin pair 1–2 at −12 V and verify key and stripe with a cable. Require a documented profile within 220 °C and 4 seconds. Do not assume hand soldering satisfies the drawing. If no process is qualified, hold assembly.

Run `python3 scripts/check-alternate-population.py <release-directory>` to reconcile this split against the full BOM, placement list and THT review. This verifies population coverage only. Require measured process evidence, joint inspection, continuity and isolation before energizing.

## The December 11 catalog snapshot must be refreshed

Public JLCPCB part pages retrieved 2026-12-11. Counts are raw page metadata (`overseasStockCount`), possibly cached. The r5 purchasing file keeps 16 of the 17 parts; the MPNs matched then. Counts were not refreshed for r5. Manufacturer labels vary in punctuation and abbreviation. Confirm exact manufacturer, package, stock, attrition, minimum quantity and assembly eligibility in the actual order. **C4749189 is the part to check first:** it listed only 272 pieces and r5 uses twelve per board, so five boards need 60 plus attrition.

| Part | BOM MPN | Per board | Catalog manufacturer | Catalog count | UTC |
| --- | --- | ---: | --- | ---: | --- |
| [C16072](https://jlcpcb.com/partdetail/C16072) | AO4407A | 1 | Alpha & Omega Semicon | 12673 | 23:22:16 |
| [C14663](https://jlcpcb.com/partdetail/C14663) | CC0603KRX7R9BB104 | 24 | YAGEO | 36236154 | 23:22:16 |
| [C2286](https://jlcpcb.com/partdetail/C2286) | KT-0603R | 1 | Hubei KENTO Elec | 9720073 | 23:22:16 |
| [C8465](https://jlcpcb.com/partdetail/C8465) | WJ500V-5.08-2P | 4 | Ningbo Kangnex Elec | 249189 | 23:22:17 |
| [C15850](https://jlcpcb.com/partdetail/C15850) | CL21A106KAYNNNE | 3 | Samsung Electro-Mechanics | 9025936 | 23:22:17 |
| [C17520](https://jlcpcb.com/partdetail/C17520) | 0805W8F2201T5E | 2 | UNI-ROYAL(Uniroyal Elec) | 2392087 | 23:22:17 |
| [C25804](https://jlcpcb.com/partdetail/C25804) | 0603WAF1002T5E | 3 | UNI-ROYAL(Uniroyal Elec) | 46258312 | 23:22:17 |
| [C25623](https://jlcpcb.com/partdetail/C25623) | 0805W8J0102T5E | 1 | UNI-ROYAL(Uniroyal Elec) | 272726 | 23:22:18 |
| [C87410](https://jlcpcb.com/partdetail/C87410) | AO4468 | 1 | Alpha & Omega Semicon | 3342 | 23:22:18 |
| [C347462](https://jlcpcb.com/partdetail/C347462) | AO4409 | 1 | UMW(Youtai Semiconductor Co., Ltd.) | 10553 | 23:22:18 |
| [C353317](https://jlcpcb.com/partdetail/C353317) | SMF12CA | 2 | Shandong Jingdao Microelectronics | 42923 | 23:22:19 |
| [C260889](https://jlcpcb.com/partdetail/C260889) | BZT52C15S-7-F | 1 | Diodes Incorporated | 6216 | 23:22:20 |
| [C5382145](https://jlcpcb.com/partdetail/C5382145) | NCD1608A1 | 1 | Foshan NationStar Optoelectronics | 4454 | 23:22:20 |
| [C908214](https://jlcpcb.com/partdetail/C908214) | SMF5.0CA | 1 | FUXINSEMI | 191777 | 23:22:20 |
| [C4749189](https://jlcpcb.com/partdetail/C4749189) | DW254P-2X8-L0 | 12 | DEALON | 272 | 23:22:20 |
| [C19171392](https://jlcpcb.com/partdetail/C19171392) | YLED0603YG | 1 | YONGYUTAI | 34491 | 23:22:20 |

## Layout decision

- Twelve headers fit as six per long edge at 30 mm pitch. The same C8465 terminal at both ends replaces the four C305825 FASTON tabs.
- Every power drop to a header uses four parallel vias. At a 3 A screen the highest barrel current is 0.90 A, estimated at 2.2 K. The r4 board reached 1.77 A and 16.7 K.
- The raw inputs run the full length of the board so that both ends reach the MOSFETs at the left. Feeding the right end therefore loses more: 73.9 mV against 59.1 mV on +12 V at PD15.
- Each fixing has a copper-free 4.15 mm radius on both faces. The checker reports no violations. It warns at ten holes because the header courtyards start 3.66 mm from the centre; the nearest header body is at 4.05 mm against a 4.04 mm washer envelope. Test the washer against real headers, or fit screws without washers there.
- `scripts/check-mechanical.py` now measures a footprint's drawn body and its lead area as two shapes. One hull around both also covered empty corners beside the right-angle leads and reported contact where there is no part.
