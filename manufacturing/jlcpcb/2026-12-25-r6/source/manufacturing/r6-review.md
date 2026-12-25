# r6 is ready for a prototype order

Reviewed 2026-12-25 UTC. Two independent reviews of r5 found the netlist, pin maps, polarity, copper and land patterns correct. They also found the placement-angle error that r6 fixes. r6 moves no part and changes no net. It was not ordered, uploaded to a vendor, assembled or measured. [Physical acceptance #11](https://github.com/Takazudo/zudo-bus/issues/11) stays open.

## What changed from r5

- **CPL angle of Q1, Q2 and Q3: +270°.** The footprint is KiCad's stock SOIC-8. The [Fabrication-Toolkit](https://github.com/bennymeg/Fabrication-Toolkit) and [JLCKicadTools](https://github.com/matthewlai/JLCKicadTools) tables both list `^SOIC-` at 270. Their `^SOT-223` entry of 180 matches the correction that r2 needed. The value has not been seen in JLCPCB's preview. r3, r4 and r5 lack it.
- **Outline 220 × 46 mm.** Each long edge moved out by 2 mm for plain V-cut assembly rails.
- **Via pads 0.92 and 0.82 mm.** Every ring is now at least 0.26 mm. JLCPCB lists 0.254 mm for two layers at 2 oz. No via was left out.
- **Stricter project rules:** 0.16 mm track and gap, 0.254 mm ring, 0.15 mm silkscreen clearance, courtyards required.
- **Header body corrected.** The drawing's 13.5 mm runs to the outer edge of the rear pin. The plastic therefore starts 3.74 mm from the nearest hole centre, so heads and washers between headers must stay at 6 mm or less.
- **Silkscreen:** every fitted part and test point is labelled beside itself, clear of pads, holes and screw heads.
- **Back artwork:** the Takazudo logo and "Takazudo Modular" in one horizontal lockup. Thin strokes are widened to 0.15 mm.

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

## Supplier questions closed on paper

| Question | Answer |
| --- | --- |
| Copper | [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) offers 2 oz finished outer copper on two-layer FR-4. The model already derates 70 µm to 63 µm. |
| Service | 2 oz needs [Standard assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), 70 × 70 to 460 × 500 mm for a single board. Reflow and wave soldering are combined in one order. |
| Size | [Edge rails](https://jlcpcb.com/help/article/how-to-add-edge-rails-fiducials-for-pcb-assembly-order) of at least 5 mm on both long edges take the panel to at least 56 mm, below JLCPCB's 70 mm for V-cut. Its [assembly terms](https://jlcpcb.com/help/article/terms-and-conditions-of-jlcpcb-assembly-service) cover this: for boards under 70 × 70 mm JLCPCB chooses the rail method itself, for example wider rails or mouse bites. |
| V-cut | [JLCPCB](https://jlcpcb.com/blog/v-cut-panelization-standards) requires 0.4 mm to parts and recommends 1.0 mm, or 2.0 mm for tall ones. The terminals have 2.0 mm and the header mouths 1.8 mm. Header pins sit more than 9 mm from the cut. |
| Drills | Screw terminals use 1.30 mm against the drawing's 1.20 mm, and headers 1.02 mm as drawn. Both are accepted. |
| Header soldering | JLCPCB lists C4749189 for wave soldering, usually 240–260 °C. The drawing allows 220 °C for 4 s. Accept the listed process and inspect the housings on arrival. |
| Stock | Every line covers ten boards. See the table below. |

### Alternate population if through-hole assembly is refused

Keep the complete 16-line BOM canonical. Only if JLCPCB refuses the connectors, separate both connector purchasing lines from the service BOM and CPL. Leave 43 SMD placements on 14 lines. A qualified second operation must fit the following 16 parts after reflow, with documented process approval and independent inspection.

1. Fit P1, P2, P7 and P8 C8465. Confirm lead fit and solder fill with 1.30 mm drills versus 1.20 mm recommended. The wire entries of P1/P7 face the top long edge and those of P2/P8 the bottom long edge. Check pins 1/2 against GND/−12 V on P1/P7 and +5/+12 V on P2/P8.
2. Fit J101–J112 DEALON C4749189 with pin pair 1–2 at −12 V and verify key and stripe with a cable. Require a documented profile within 220 °C and 4 seconds. Do not assume hand soldering satisfies the drawing. If no process is qualified, hold assembly.

Run `python3 scripts/check-alternate-population.py <release-directory>` to reconcile this split against the full BOM, placement list and THT review. This verifies population coverage only. Require measured process evidence, joint inspection, continuity and isolation before energizing.

## Stock on 2026-12-25 covers ten boards

Public JLCPCB part pages read at 09:09 UTC (`overseasStockCount`, possibly cached). The MPN matches on all sixteen lines. Stock is not reserved. C4749189 is the only scarce line.

| Part | BOM MPN | Per board | Catalog manufacturer | Catalog count |
| --- | --- | ---: | --- | ---: |
| [C16072](https://jlcpcb.com/partdetail/C16072) | AO4407A | 1 | Alpha & Omega Semicon | 29219 |
| [C14663](https://jlcpcb.com/partdetail/C14663) | CC0603KRX7R9BB104 | 24 | YAGEO | 31285347 |
| [C2286](https://jlcpcb.com/partdetail/C2286) | KT-0603R | 1 | Hubei KENTO Elec | 8888190 |
| [C8465](https://jlcpcb.com/partdetail/C8465) | WJ500V-5.08-2P | 4 | Ningbo Kangnex Elec | 255051 |
| [C15850](https://jlcpcb.com/partdetail/C15850) | CL21A106KAYNNNE | 3 | Samsung Electro-Mechanics | 8837979 |
| [C17520](https://jlcpcb.com/partdetail/C17520) | 0805W8F2201T5E | 2 | UNI-ROYAL(Uniroyal Elec) | 2125790 |
| [C25804](https://jlcpcb.com/partdetail/C25804) | 0603WAF1002T5E | 3 | UNI-ROYAL(Uniroyal Elec) | 44246532 |
| [C25623](https://jlcpcb.com/partdetail/C25623) | 0805W8J0102T5E | 1 | UNI-ROYAL(Uniroyal Elec) | 254992 |
| [C87410](https://jlcpcb.com/partdetail/C87410) | AO4468 | 1 | Alpha & Omega Semicon | 4360 |
| [C347462](https://jlcpcb.com/partdetail/C347462) | AO4409 | 1 | UMW(Youtai Semiconductor Co., Ltd.) | 6609 |
| [C353317](https://jlcpcb.com/partdetail/C353317) | SMF12CA | 2 | Shandong Jingdao Microelectronics | 86087 |
| [C260889](https://jlcpcb.com/partdetail/C260889) | BZT52C15S-7-F | 1 | Diodes Incorporated | 4686 |
| [C5382145](https://jlcpcb.com/partdetail/C5382145) | NCD1608A1 | 1 | Foshan NationStar Optoelectronics | 4317 |
| [C908214](https://jlcpcb.com/partdetail/C908214) | SMF5.0CA | 1 | FUXINSEMI | 189484 |
| [C4749189](https://jlcpcb.com/partdetail/C4749189) | DW254P-2X8-L0 | 12 | DEALON | 272 |
| [C19171392](https://jlcpcb.com/partdetail/C19171392) | YLED0603YG | 1 | YONGYUTAI | 24033 |

If C4749189 sells out, the fallback is BOOMELE [C9142](https://jlcpcb.com/partdetail/C9142) with 2693 listed. Pinout, pitch, body and key match by drawing. Its mouth sits 0.4 mm further out and its JLCPCB rotation is unverified.

## Layout decision

- Twelve headers fit as six per long edge at 30 mm pitch. The same C8465 terminal at both ends replaces the four C305825 FASTON tabs.
- Every power drop to a header uses four parallel vias. At a 3 A screen the highest barrel current is 0.88 A, estimated at 2.1 K. The r4 board reached 1.77 A and 16.7 K.
- The raw inputs run the full length of the board so that both ends reach the MOSFETs at the left. Feeding the right end therefore loses more: 66.4 mV against 57.5 mV on +12 V at PD15.
- Each fixing has a copper-free 4.15 mm radius on both faces. `scripts/check-mechanical.py` reports no violations. It warns at the ten holes between headers because the header courtyards start 3.52 mm from the centre.
