# Hold r4 checkout pending process and electrical review

Reviewed 2026-12-11 UTC. No order, reservation, upload, assembly trial or bench measurement was made. Keep [physical acceptance #11](https://github.com/Takazudo/zudo-bus/issues/11) open. The following checks apply to the unchanged 49-part population.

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

[JLCPCB fabrication](https://jlcpcb.com/capabilities/pcb-capabilities) offers two-layer FR4 with finished 2 oz outer copper. Its [copper guide](https://jlcpcb.com/help/article/jlcpcb-copper-weight) gives 0.16 mm minimum trace and space for 2 oz. Confirm 70 µm nominal on both faces, finished thickness 1.6 mm, minimum guaranteed copper and barrel plating, and both open slots. [Assembly capabilities](https://jlcpcb.com/capabilities/pcb-assembly-capabilities) include top-side SMT and through-hole placement. The FAQ lists 70 × 70 mm minimum Standard single-board size. At 203 × 39 mm obtain explicit service approval or review a supplier panel with rails, slot preservation and depanel clearance. Economic size eligibility alone cannot confirm the full combination.

Review the actual placement preview against native KiCad coordinates. Check Q1–Q3 pin 1 lower right in top view, D9 cathode toward R5, LED1 cathode on −12 V, LED2 and LED3 anodes on +12 and +5 V, and every connector below. No legacy U1 offset. Confirm JLC3DP resin grade, support removal and tolerance for 1.2 mm rails, then test the cover on one assembly.

### Alternate population for process review only

Keep the complete 17-line BOM canonical. If connector processing is unavailable, separate all three connector purchasing lines from both service BOM and CPL. Leave 35 SMD placements on 14 lines. A qualified second operation must fit the following 14 parts after reflow, with documented process approval and independent inspection.

1. Fit P3–P6 TE C305825 in a seating fixture. Verify blade orientation, both tails per net, 5.08 mm pitch, nominal 8.89 mm installed height and cover clearance.
2. Confirm P1/P2 C8465 lead fit and solder fill with 1.30 mm drills versus 1.20 mm recommended. Check wire entry and pins 1/2 against GND/−12 V and +5/+12 V respectively.
3. Fit J101–J108 DEALON C4749189 with pin pair 1–2 at −12 V and verify key and stripe with a cable. Require a documented profile within 220 °C and 4 seconds. Do not assume hand soldering satisfies the drawing. If no process is qualified, hold assembly.

Run `python3 scripts/check-alternate-population.py <release-directory>` to reconcile this split against the full BOM, placement list and THT review. This verifies population coverage only. Require measured process evidence, joint inspection, continuity and isolation before energizing.

## Catalog snapshot cannot reserve stock

Public JLCPCB part pages retrieved 2026-12-11. Counts are raw page metadata (`overseasStockCount`), possibly cached. All 17 title MPNs match the purchasing file. Manufacturer labels vary in punctuation and abbreviation. Confirm exact manufacturer, package, stock, attrition, minimum quantity and assembly eligibility in the actual order. For example, C4749189 also reported 271 in `canPresaleNumber`. Neither count guarantees allocation.

| Part | BOM MPN | Per board | Catalog manufacturer | Catalog count | UTC |
| --- | --- | ---: | --- | ---: | --- |
| [C16072](https://jlcpcb.com/partdetail/C16072) | AO4407A | 1 | Alpha & Omega Semicon | 12673 | 23:22:16 |
| [C14663](https://jlcpcb.com/partdetail/C14663) | CC0603KRX7R9BB104 | 16 | YAGEO | 36236154 | 23:22:16 |
| [C2286](https://jlcpcb.com/partdetail/C2286) | KT-0603R | 1 | Hubei KENTO Elec | 9720073 | 23:22:16 |
| [C8465](https://jlcpcb.com/partdetail/C8465) | WJ500V-5.08-2P | 2 | Ningbo Kangnex Elec | 249189 | 23:22:17 |
| [C15850](https://jlcpcb.com/partdetail/C15850) | CL21A106KAYNNNE | 3 | Samsung Electro-Mechanics | 9025936 | 23:22:17 |
| [C17520](https://jlcpcb.com/partdetail/C17520) | 0805W8F2201T5E | 2 | UNI-ROYAL(Uniroyal Elec) | 2392087 | 23:22:17 |
| [C25804](https://jlcpcb.com/partdetail/C25804) | 0603WAF1002T5E | 3 | UNI-ROYAL(Uniroyal Elec) | 46258312 | 23:22:17 |
| [C305825](https://jlcpcb.com/partdetail/C305825) | 1217754-1 | 4 | TE Connectivity | 2376 | 23:22:18 |
| [C25623](https://jlcpcb.com/partdetail/C25623) | 0805W8J0102T5E | 1 | UNI-ROYAL(Uniroyal Elec) | 272726 | 23:22:18 |
| [C87410](https://jlcpcb.com/partdetail/C87410) | AO4468 | 1 | Alpha & Omega Semicon | 3342 | 23:22:18 |
| [C347462](https://jlcpcb.com/partdetail/C347462) | AO4409 | 1 | UMW(Youtai Semiconductor Co., Ltd.) | 10553 | 23:22:18 |
| [C353317](https://jlcpcb.com/partdetail/C353317) | SMF12CA | 2 | Shandong Jingdao Microelectronics | 42923 | 23:22:19 |
| [C260889](https://jlcpcb.com/partdetail/C260889) | BZT52C15S-7-F | 1 | Diodes Incorporated | 6216 | 23:22:20 |
| [C5382145](https://jlcpcb.com/partdetail/C5382145) | NCD1608A1 | 1 | Foshan NationStar Optoelectronics | 4454 | 23:22:20 |
| [C908214](https://jlcpcb.com/partdetail/C908214) | SMF5.0CA | 1 | FUXINSEMI | 191777 | 23:22:20 |
| [C4749189](https://jlcpcb.com/partdetail/C4749189) | DW254P-2X8-L0 | 8 | DEALON | 272 | 23:22:20 |
| [C19171392](https://jlcpcb.com/partdetail/C19171392) | YLED0603YG | 1 | YONGYUTAI | 34491 | 23:22:20 |

## Layout decision

At a 3 A screening current the 14 new parallel vias share unequally. The highest branch current is about 1.775 A. See the repository table `manufacturing/r4-via-sharing.tsv` for the selected header, input and both coordinates. A 0.4 mm +5 V detour produced a 28.8 K trace estimate and was rejected. The selected 0.65 mm neck and wider 1.2 mm sections reduce downstream +5 V resistance from 86.4 to 72.5 mΩ despite an increase from 64.5 to 67.2 mΩ in the FASTON input run. Two small single-header regressions remain within allocation at PD15. Screw J105 −12 V changes from 26.67 to 26.74 mV and FASTON J101 +5 V from 51.73 to 51.90 mV. The maximum for each rail and input improves.

Both fixing faces pass the covered-copper screen, down from 15 warnings. Retain insulating hardware due to the small margin. The 36 missing courtyards and 34 incomplete fabrication outlines limit automated body checks. Adding unsupported rectangular keepouts could conceal actual seating or clearance problems. Confirm populated samples and enclosure clearance against manufacturer drawings.
