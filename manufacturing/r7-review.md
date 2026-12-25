# r7 is ready for a prototype order

Reviewed 2026-12-25 UTC. r7 keeps the circuit of r6 and changes the board shape, the LEDs, the labels and the mounting. It was not ordered, uploaded to a vendor, assembled or measured. [Physical acceptance #11](https://github.com/Takazudo/zudo-bus/issues/11) stays open.

## What changed from r6

- **Outline 212 × 46 mm**, 8 mm shorter. The MOSFET group moved into the empty space beside the left terminals. Everything from J107 and J101 to the right moved left as one block. Three LEDs between P1 and J107 and two MOSFETs between P2 and J101 now set the length.
- **Mounting: component side down** on twelve [printed legs](https://zudo-bus.zudolab.dev/docs/overview/mounting-legs/), 18 mm high. H2–H11 moved towards the board centre. The header plastic now starts 4.15 mm from the hole centre, so the Ø7 mm pole passes with 0.6 mm to spare. The holes stay 3.2 mm.
- **LED1–LED3 are reverse-mount parts** at the upper edge, Lite-On LTST-C230 in red, yellow-green and blue. They shine through 2.0 × 2.5 mm milled cutouts to the back. The nets are the same. LED2 has its cathode on pin 1, where the r6 part had its anode.
- **R3 is 330 Ω**, was 1 kΩ. The blue LED needs more current than the r6 part to be visible.
- **−12 V stripes on both faces of all twelve headers**, drawn from the netlist. The back stripe reads "-12V RED".
- **Back labels:** LED voltages, header numbers, "FEED ONE END ONLY" and the revision. The logo is slightly smaller and centred in the free area beside J101. The first package, `2026-12-25-r7`, had it 0.9 mm from the board edge. In `2026-12-25-r7b` the gap is 2.5 mm, and nothing else on the board differs.
- **Placement angles:** Q1–Q3 keep the +270° correction from r6. The LEDs have no correction: the footprint in JLCPCB's library has pin 1 and the cathode on the same side as ours at 0°. Neither has been seen in JLCPCB's preview.

## The LED cutouts need one relaxed rule

The cutouts are part of the board edge, where the project asks for 0.5 mm of copper clearance. `zudo-bus.kicad_dru` lowers this to 0.25 mm at the LED cutouts only. [JLCPCB](https://jlcpcb.com/capabilities/pcb-capabilities) asks for 0.2 mm between copper and a routed edge. The Lite-On drawing suggests pads 1.5 mm long. Ours are 1.4 mm, shortened on the cutout side.

The corners have a 0.5 mm radius, which a 1.0 mm router bit can cut. The 1.50 × 1.60 mm lens clears them by 0.24 mm at nominal size. An oval slot of the same size left only 0.07 mm.

## LED current stays below half of the rating

| LED | Part | Resistor | Highest current | Rating | Brightness at 20 mA |
| --- | --- | --- | ---: | ---: | --- |
| LED1, −12 V | [C125107](../components/sources/C125107.pdf) red | 2.2 kΩ | 4.9 mA | 30 mA | 54 mcd typical |
| LED2, +12 V | [C125106](../components/sources/C125106.pdf) yellow-green | 2.2 kΩ | 5.0 mA | 30 mA | 35 mcd typical |
| LED3, +5 V | [C125109](../components/sources/C125109.pdf) blue | 330 Ω | 8.3 mA | 20 mA | 28–112 mcd |

The blue LED's datasheet curve reaches zero light near 3 mA and about 0.15 of the table value at 6 mA. R3 therefore sets about 5.8 mA at 5.0 V. The visible brightness of all three will be lower than the table and has to be checked on a board.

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
| Size | Standard assembly needs 70 × 70 mm with rails. When the rails are "Added by JLCPCB", the quote form changes 212 × 46 mm to 212 × 70 mm, which is two 12 mm rails, and updates the price. The board inside stays 212 × 46 mm. |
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

Public JLCPCB part pages read at 09:09 UTC (`overseasStockCount`, possibly cached), the three LEDs and C17630 later the same day. The MPN matches on all sixteen lines. Stock is not reserved. C4749189 is the only scarce line.

| Part | BOM MPN | Per board | Catalog manufacturer | Catalog count |
| --- | --- | ---: | --- | ---: |
| [C16072](https://jlcpcb.com/partdetail/C16072) | AO4407A | 1 | Alpha & Omega Semicon | 29219 |
| [C14663](https://jlcpcb.com/partdetail/C14663) | CC0603KRX7R9BB104 | 24 | YAGEO | 31285347 |
| [C125107](https://jlcpcb.com/partdetail/C125107) | LTST-C230KRKT | 1 | Lite-On | 24521 |
| [C8465](https://jlcpcb.com/partdetail/C8465) | WJ500V-5.08-2P | 4 | Ningbo Kangnex Elec | 255051 |
| [C15850](https://jlcpcb.com/partdetail/C15850) | CL21A106KAYNNNE | 3 | Samsung Electro-Mechanics | 8837979 |
| [C17520](https://jlcpcb.com/partdetail/C17520) | 0805W8F2201T5E | 2 | UNI-ROYAL(Uniroyal Elec) | 2125790 |
| [C25804](https://jlcpcb.com/partdetail/C25804) | 0603WAF1002T5E | 3 | UNI-ROYAL(Uniroyal Elec) | 44246532 |
| [C17630](https://jlcpcb.com/partdetail/C17630) | 0805W8F3300T5E | 1 | UNI-ROYAL(Uniroyal Elec) | 1512173 |
| [C87410](https://jlcpcb.com/partdetail/C87410) | AO4468 | 1 | Alpha & Omega Semicon | 4360 |
| [C347462](https://jlcpcb.com/partdetail/C347462) | AO4409 | 1 | UMW(Youtai Semiconductor Co., Ltd.) | 6609 |
| [C353317](https://jlcpcb.com/partdetail/C353317) | SMF12CA | 2 | Shandong Jingdao Microelectronics | 86087 |
| [C260889](https://jlcpcb.com/partdetail/C260889) | BZT52C15S-7-F | 1 | Diodes Incorporated | 4686 |
| [C125109](https://jlcpcb.com/partdetail/C125109) | LTST-C230TBKT | 1 | Lite-On | 7819 |
| [C908214](https://jlcpcb.com/partdetail/C908214) | SMF5.0CA | 1 | FUXINSEMI | 189484 |
| [C4749189](https://jlcpcb.com/partdetail/C4749189) | DW254P-2X8-L0 | 12 | DEALON | 272 |
| [C125106](https://jlcpcb.com/partdetail/C125106) | LTST-C230KGKT | 1 | Lite-On | 9094 |

If C4749189 sells out, the fallback is BOOMELE [C9142](https://jlcpcb.com/partdetail/C9142) with 2693 listed. Pinout, pitch, body and key match by drawing. Its mouth sits 0.4 mm further out and its JLCPCB rotation is unverified.

## Layout decision

- Twelve headers fit as six per long edge at 30 mm pitch. The same C8465 terminal at both ends replaces the four C305825 FASTON tabs.
- Every power drop to a header uses four parallel vias. At a 3 A screen the highest barrel current is 0.88 A, estimated at 2.1 K. The r4 board reached 1.77 A and 16.7 K.
- The raw inputs run the full length of the board so that both ends reach the MOSFETs at the left. Feeding the right end therefore loses more: 63.4 mV against 54.6 mV on +12 V at PD15.
- H1 and H12 have a copper-free 4.15 mm radius on both faces, H2–H11 3.83 mm. `scripts/check-mechanical.py` reports no violations. Its warnings at the ten holes between headers come from the 7 mm washer, which is allowed only at H1 and H12.
