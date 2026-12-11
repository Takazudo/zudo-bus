---
title: Power budget
sidebar_position: 8
---

**r4 meets the PD15 bus allocation in the model on both input types.** The source and harness can still leave too little voltage at a module. PD20 remains a screen. No board measurements, supplier approvals or fault qualifications have been recorded.

## Claimed modes and acceptance criteria

Use one regulated supply with per-rail overcurrent protection. The targets in [issue #4](https://github.com/Takazudo/zudo-bus/issues/4) apply to the whole supply, including other loads. For screw input wire J6.1 GND to P1.1, J6.2 −12 V to P1.2, J7.1 +5 V to P2.1 and J7.2 +12 V to P2.2. FASTON P3–P6 is the alternative.

| Mode | Source | +12 V | −12 V | +5 V |
| --- | --- | ---: | ---: | ---: |
| M1 | PD15 P15 + Board B | 1.2 A | 0.8 A | 0.5 A |
| M2 | PD20 Board P r3 + B20, continuous screen | 1.7 A | 1.6 A | 0.3 A |
| M2-T | PD20, 20 ms electrical screen | 2.0 A | 1.9 A | 0.4 A |

**Limit each rail to 200 mV of bus loss**, including the return. Load all rails together at each of J101–J108 individually, then distribute the same totals equally. The conservative calculation sums rail current magnitudes on GND. The report also shows signed returns for the same distributions. Arbitrary combinations of different rail loads at different headers remain outside this screen.

## r4 reduces the ±12 V losses

The table shows the largest drop in mV across the nine distributions. Each pair reads r3 → r4. Both calculations assume 2 oz outer copper at 60 °C, with nominal 70 µm reduced to 63 µm for tolerance. r3's archived job actually specifies 35 µm on both faces despite the 2 oz notes. Its calculated 2 oz performance therefore depends on the fabrication choice. The 1 oz comparison uses 31.5 µm.

| Mode | Input | +12 V | −12 V | +5 V |
| --- | --- | ---: | ---: | ---: |
| M1 | screw | 116.2 → 109.2 | 85.9 → 78.1 | 63.3 → 56.4 |
| M1 | faston | 167.0 → 157.7 | 129.5 → 119.3 | 85.7 → 79.8 |
| M2 | screw | 164.8 → 154.9 | 167.3 → 151.7 | 44.8 → 40.6 |
| M2 | faston | 236.6 → 223.4 | 258.1 → 237.8 | 53.4 → 49.8 |
| M2-T | screw | 194.1 → 182.4 | 198.7 → 180.2 | 58.1 → 52.6 |
| M2-T | faston | 278.4 → 262.8 | 306.6 → 282.4 | 70.7 → 66.0 |

PD20 exceeds the allocation through FASTON on both 12 V rails. The smaller loss on the screw input gives more margin for measurement uncertainty, but any PD20 use still depends on startup, protection and thermal evidence. The 1 oz M1 +12 V comparison for screw / FASTON is 200.6 / 302.1 mV → 187.5 / 284.4 mV.

### Far-header copper dominates what is left

At the worst M1 header for each path the loss breaks down as follows, in mV. Copper includes the raw input run and the protected rail. The component term covers Q1, Q2 or Q3.

| Input | Rail | Header | r3 copper | r4 copper | r4 MOSFET | r4 return |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| screw | +12V | J104 | 88.3 | 81.2 | 19.9 | 8.1 |
| screw | -12V | J104 | 60.1 | 52.2 | 17.8 | 8.1 |
| screw | +5V | J104 | 46.9 | 40.0 | 8.4 | 8.1 |
| faston | +12V | J104 | 145.7 | 136.4 | 19.9 | 1.4 |
| faston | -12V | J104 | 110.2 | 100.1 | 17.8 | 1.4 |
| faston | +5V | J108 | 75.0 | 69.1 | 8.4 | 2.3 |

## Intermediate headers determine the hottest vias

The old r3 check sampled the nearest and farthest headers by resistance. On −12 V it reported 11.4 K at J104 in a 3 A fault screen. J101, J102 and J103 each drove a single via at 3 A for a **55.2 K** screen. The archived-board regression now loads all eight headers and verifies the 13 original full-current rail vias.

The values below are the largest individual barrel currents and corresponding IPC-2221 external-conductor rise estimates under a sustained 3 A single-rail load. Coordinates are in KiCad millimetres. Parallel vias share current according to the network geometry. For tied rises within 1e-9 K, the report lists the first element in board order and the first matching load case.

| Protected rail | r3 A / K | r4 A / K | r4 location | r4 case |
| --- | ---: | ---: | --- | --- |
| +12V | 3.00 / 55.2 | 1.77 / 16.7 | 79.75, 23.7 | J102 |
| -12V | 3.00 / 55.2 | 1.55 / 12.3 | 56.4, 18.55 | J101 |
| +5V | 3.00 / 55.2 | 1.77 / 16.7 | 41.782675, 16.20302 | J102 |

### Check trace necks and input transitions separately

Peak screens in K over both input types, all nets and all nine distributions. M1 has a 20 K continuous copper-rise target. The pulse and fault columns compare geometry under a hypothetical sustained load. IPC-2221 does not predict a measured transient temperature.

| Case | r3 track or plane | r4 track or plane | r4 limiting net | r4 via | r4 limiting via net |
| --- | ---: | ---: | --- | ---: | --- |
| M1 | 1.4 | 1.6 | +12V rail | 2.1 | +12V rail |
| M2 | 3.1 | 3.6 | +12V rail | 4.6 | +12V rail |
| M2-T | 4.6 | 5.1 | +12V rail | 6.7 | +12V rail |
| 3.0 A | 11.4 | 12.9 | +12V rail | 16.7 | +12V rail |
| 2.1 A | 5.1 | 5.7 | +12V rail | 7.4 | +12V rail |
| 4.0 A | 22.0 | 24.8 | +12V rail | 32.2 | +12V rail |

The r4 layout pairs all 13 flagged transitions and the −12 V FASTON input transition. Wider ±12 V trunks reduce loss, while local necks around fixings raise the peak trace screen slightly. A rejected 0.40 mm +5 V detour reached 28.8 K at 3 A. A 0.65 mm clearance section and wider branch sections reduce that risk. At 4 A both the hottest trace and barrel still exceed the 20 K continuous target.

### Protection timing remains a bench question

- The [PD15 output stage](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/doc/src/content/docs/overview/board-b-synth-power.md) includes regulator current limiting and PTCs. The 3 A screen corresponds to the ±12 V PTC trip specification. The +5 V PTC trips nominally at 2.2 A. The [−12 V PTC](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/doc/src/content/docs/components/records/ptc-bsmd1206-150-16v-c883133/index.mdx) specifies 0.30 s maximum at 8 A and 25 °C. That time cannot be assumed at 3 A. Current limiting may prevent tripping altogether.
- The [PD20 source simulation](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/manufacturing/sim/board-b20-phase33/d3-let-through-20261114.md) gives 0.09–0.23 ms detection-to-off under its assumptions. Capacitor discharge can create much higher peaks. Neither the 2.1 A comparison nor the 4 A stress case bounds fault current. The 20 ms M2-T step is a load transient.
- Measure the current waveform, duration, I²t and recovery with the intended source, wiring, ambient and enclosure before accepting a fault case. Include TVS leakage at the maximum regulated input and the clamp residual against actual downstream limits. Follow [bench acceptance](bench-acceptance.md).

## End-to-end voltage remains source-dependent

M1 screw input, 0.3 m of 18 AWG wire and 0.2 m of 28 AWG ribbon at 40 °C. The model uses 5 mΩ per screw clamp and 20 mΩ per IDC contact. This combines the worst bus drop with an equal-share ribbon for illustration. A single fully loaded ribbon will lose more. The assumed module limit is ±5 %. Check each actual module.

| Rail | Source minimum | Harness | Bus | Ribbon | Load end | Assumed minimum | Margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| +12V | 11.53 V | 44 mV | 109 mV | 11 mV | 11.37 V | 11.40 V | -34 mV |
| -12V | 11.74 V | 39 mV | 78 mV | 9 mV | 11.61 V | 11.40 V | +214 mV |
| +5V | 4.81 V | 35 mV | 56 mV | 7 mV | 4.71 V | 4.75 V | -39 mV |

## Unsupported configurations

- External regulated +5 V only. No local regulator or selector is fitted.
- Use one protected source. Daisy chains, simultaneous sources, hot plugging and operation with an open return remain unsupported. The MOSFETs conduct both ways when on.
- Specify 2 oz finished outer copper on both sides. Exclude the 1 oz comparison from order options.
- Keep PD20 exploratory. Check the total capacitance on each rail against the actual source revision before assessing startup.

## September board (r2 package, base 9107a8a)

### Every mode fails by more than 1 V because of the series diodes

At M1, D2 exceeds its 1 A rating. A 5.00 V input at 0.5 A loses about 0.90 V in D6 and 0.37 V in D8 using typical 25 °C curves. About 3.45–3.50 V reaches the headers after F3, JP1, F4 and 2 oz copper. Keep the [original r2 and r3 reports](https://github.com/Takazudo/zudo-bus/blob/62f0ec6fe69fcb4ed1cad5ba3d4e449e2cb55f76/doc/docs/overview/power-budget.md) for history. Their endpoint-only heating estimates miss intermediate branches.

### The bus PTCs were removed because they could not protect and broke the budget

In the r3 draft a 0.100 Ω PTC added 120 mV at 1.2 A. Its 4 A trip specification offered no reliable coordination with the source. Both r3 and r4 depend on source protection.

## Method

KiCad 10 refills the zones. The model splits 1-D tracks at junctions and via centres, treats pads as equipotential, parallels matching connector pins and rasterises filled zones at 0.25 mm. It ignores track conduction over a zone. Each port is solved at unit current and the solutions are combined linearly. NumPy handles small dense systems. Large planes use SciPy sparse LU when available or Jacobi-preconditioned conjugate gradients.

## Assumptions and remaining risks

- Assume 18 µm of via plating. At the same drill and current, a 15 µm barrel would raise resistance by 20 % and multiply screened rise by about 1.35. Parallel sharing can also change. Confirm finished holes and plating with the fabricator.
- At 100 °C the model uses 16.5, 22.3 and 16.8 mΩ for Q1–Q3. The [UMW C347462 datasheet](https://datasheet.lcsc.com/datasheet/pdf/1a0561fed137f067d03d7cbe21ab64d6.pdf?productCode=C347462) gives 12 mΩ maximum at −4.5 V gate drive and 25 °C on page 2. Figure 4 shows typical temperature scaling only. The inherited 1.4 multiplier at 100 °C is an engineering assumption. An extra 5 mΩ at 0.5 A would add another 2.5 mV.
- Assume 125 °C/W junction-to-ambient on this layout. The M1 junction target is 100 °C with 40 °C ambient. The script also screens 50 °C. Verify startup gate drive, hot resistance, joints and cover temperature on real boards.

## Generated reports

Run these commands in the repository with KiCad 10 Python and NumPy. The JSON includes every via branch in each screen, maximum copper and via locations, and the separate rail and return losses.

```sh
python3 scripts/test-power-budget.py
python3 scripts/power-budget.py --profile revised --json r4.json > r4.md
python3 scripts/power-budget.py --profile revised --board manufacturing/jlcpcb/2026-12-11-r3/source/zudo-bus.kicad_pcb --json r3.json > r3.md
python3 scripts/power-budget.py --profile base --json r2.json > r2.md
```
