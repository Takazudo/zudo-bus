---
title: Power budget
sidebar_position: 8
---

**r5 meets the PD15 and PD20 bus allocation in the model from either end.** The source and harness can still leave too little voltage at a module. PD20 remains a screen. No board measurements, supplier approvals or fault qualifications have been recorded.

## Claimed modes and acceptance criteria

Use one regulated supply with per-rail overcurrent protection. The targets in [issue #4](https://github.com/Takazudo/zudo-bus/issues/4) apply to the whole supply, including other loads. Wire J6.1 GND to P1.1, J6.2 −12 V to P1.2, J7.1 +5 V to P2.1 and J7.2 +12 V to P2.2 at the left end. P7 and P8 at the right end have the same pins and are the alternative. Feed one end only.

| Mode | Source | +12 V | −12 V | +5 V |
| --- | --- | ---: | ---: | ---: |
| M1 | PD15 P15 + Board B | 1.2 A | 0.8 A | 0.5 A |
| M2 | PD20 Board P r3 + B20, continuous screen | 1.7 A | 1.6 A | 0.3 A |
| M2-T | PD20, 20 ms electrical screen | 2.0 A | 1.9 A | 0.4 A |

**Limit each rail to 200 mV of bus loss**, including the return. Load all rails together at each of J101–J112 individually, then distribute the same totals equally. The conservative calculation sums rail current magnitudes on GND. The report also shows signed returns for the same distributions. Arbitrary combinations of different rail loads at different headers remain outside this screen.

## The left end loses less than the right end

The table shows the largest drop in mV across the thirteen load distributions. It assumes 2 oz outer copper at 60 °C, with nominal 70 µm reduced to 63 µm for tolerance. The r4 column is the archived eight-header board on its screw input.

| Mode | Rail | r5 left | r5 right | r4 screw |
| --- | --- | ---: | ---: | ---: |
| M1 | +12 V | 59.1 | 73.9 | 109.2 |
| M1 | −12 V | 48.6 | 48.7 | 78.1 |
| M1 | +5 V | 30.5 | 32.4 | 56.4 |
| M2 | +12 V | 83.9 | 104.8 | 154.9 |
| M2 | −12 V | 92.5 | 96.2 | 151.7 |
| M2 | +5 V | 24.9 | 23.7 | 40.6 |
| M2-T | +12 V | 98.9 | 123.3 | 182.4 |
| M2-T | −12 V | 110.0 | 114.3 | 180.2 |
| M2-T | +5 V | 31.7 | 30.1 | 52.6 |

The MOSFETs sit at the left end. Current fed from the right first crosses the whole board on the raw input copper. The longer path adds up to 24.4 mV on +12 V in M2-T.

With 1 oz copper the right end exceeds the allocation on +12 V in M2-T at 212.7 mV. Order 2 oz.

### Copper and the MOSFET share the M1 loss

Values are in mV at the worst M1 header. Copper includes the raw input run and the protected rail.

| Input | Rail | Header | Copper | MOSFET | Return |
| --- | --- | --- | ---: | ---: | ---: |
| left | +12 V | J106 | 30.9 | 19.9 | 8.3 |
| left | −12 V | J106 | 22.5 | 17.8 | 8.3 |
| left | +5 V | J112 | 14.1 | 8.4 | 7.9 |
| right | +12 V | J106 | 51.9 | 19.9 | 2.1 |
| right | −12 V | J106 | 28.8 | 17.8 | 2.1 |
| right | +5 V | J112 | 22.3 | 8.4 | 1.7 |

## A chained second board passes at PD15 and fails at PD20

The terminals at the unfed end can feed a second board. The screen puts the whole load on the second board, which is the worst split. "Boards" covers both PCBs. "With link" adds 0.3 m of 18 AWG wire and two screw clamps per conductor. Values are in mV against the same 200 mV.

| Mode | First board fed at | +12 V boards / with link | −12 V boards / with link | +5 V boards / with link |
| --- | --- | ---: | ---: | ---: |
| M1 | left | 89 / 153 | 64 / 121 | 49 / 101 |
| M1 | right | 104 / 168 | 64 / 121 | 51 / 102 |
| M2 | left | 126 / 218 | 119 / 209 | 43 / 111 |
| M2 | right | 147 / 239 | 123 / 213 | 42 / 109 |
| M2-T | left | 149 / 258 | 142 / 249 | 54 / 136 |
| M2-T | right | 174 / 282 | 146 / 253 | 53 / 134 |

- **PD15 totals:** the pair stays inside the allocation. The totals cover both boards together; a second board adds ports, not current.
- **PD20 totals:** the pair exceeds it on ±12 V once the link is included.
- Both boards share the one source protection, and startup capacitance doubles. Treat a chain as an unverified experiment until [bench acceptance](bench-acceptance.md) covers it.

## Copper heating stays low

The values are the highest steady-state rise estimates in K from IPC-2221 over both ends, all nets and all thirteen distributions. M1 has a 20 K target. The fault columns compare geometry under a hypothetical sustained load. IPC-2221 does not predict a measured transient temperature.

| Case | r5 track or plane | r5 limiting net | r5 via | r4 track or plane | r4 via |
| --- | ---: | --- | ---: | ---: | ---: |
| M1 | 0.5 | +12V rail | 0.3 | 1.6 | 2.1 |
| M2 | 1.1 | −12V rail | 0.6 | 3.6 | 4.6 |
| M2-T | 1.6 | −12V rail | 0.9 | 5.1 | 6.7 |
| 3.0 A | 4.4 | −12V rail | 2.2 | 12.9 | 16.7 |
| 2.1 A | 2.0 | −12V rail | 1.0 | 5.7 | 7.4 |
| 4.0 A | 8.5 | −12V rail | 4.3 | 24.8 | 32.2 |

Every power drop to a header uses four parallel vias. In the 3 A screen the busiest one carries 0.90 A. On r4 the busiest one carried 1.77 A.

### Protection timing remains a bench question

- The [PD15 output stage](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/doc/src/content/docs/overview/board-b-synth-power.md) includes regulator current limiting and PTCs. The 3 A screen corresponds to the ±12 V PTC trip specification. The +5 V PTC trips nominally at 2.2 A. The [−12 V PTC](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/doc/src/content/docs/components/records/ptc-bsmd1206-150-16v-c883133/index.mdx) specifies 0.30 s maximum at 8 A and 25 °C. That time cannot be assumed at 3 A. Current limiting may prevent tripping altogether.
- The [PD20 source simulation](https://github.com/Takazudo/zudo-pd/blob/01356b8397dfa374002388df7883791248eb1f6c/manufacturing/sim/board-b20-phase33/d3-let-through-20261114.md) gives 0.09–0.23 ms detection-to-off under its assumptions. Capacitor discharge can create much higher peaks. Neither the 2.1 A comparison nor the 4 A stress case bounds fault current. The 20 ms M2-T step is a load transient.
- Measure the current waveform, duration, I²t and recovery with the intended source, wiring, ambient and enclosure before accepting a fault case. Include TVS leakage at the maximum regulated input and the clamp residual against actual downstream limits. Follow [bench acceptance](bench-acceptance.md).

## End-to-end voltage remains source-dependent

M1 at the left end, 0.3 m of 18 AWG wire and 0.2 m of 28 AWG ribbon at 40 °C. The model uses 5 mΩ per screw clamp and 20 mΩ per IDC contact. This combines the worst bus drop with an equal-share ribbon for illustration. A single fully loaded ribbon will lose more. The assumed module limit is ±5 %. Check each actual module.

| Rail | Source minimum | Harness | Bus | Ribbon | Load end | Assumed minimum | Margin |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| +12V | 11.53 V | 44 mV | 59 mV | 7 mV | 11.42 V | 11.40 V | +20 mV |
| -12V | 11.74 V | 39 mV | 49 mV | 6 mV | 11.65 V | 11.40 V | +247 mV |
| +5V | 4.81 V | 35 mV | 30 mV | 5 mV | 4.74 V | 4.75 V | -11 mV |

**+5 V still falls 11 mV short in this worst case.** On r4 the shortfall was 39 mV, and +12 V was 34 mV short.

## Unsupported configurations

- External regulated +5 V only. No local regulator or selector is fitted.
- Use one protected source. Simultaneous sources, a second source on the other end, hot plugging and operation with an open return remain unsupported. The MOSFETs conduct both ways when on.
- Specify 2 oz finished outer copper on both sides. Exclude the 1 oz comparison from order options.
- Keep PD20 exploratory. Check the total capacitance on each rail against the actual source revision before assessing startup.

## September board (r2 package, base 9107a8a)

### Every mode fails by more than 1 V because of the series diodes

At M1, D2 exceeds its 1 A rating. A 5.00 V input at 0.5 A loses about 0.90 V in D6 and 0.37 V in D8 using typical 25 °C curves. About 3.45–3.50 V reaches the headers after F3, JP1, F4 and 2 oz copper. Keep the [original r2 and r3 reports](https://github.com/Takazudo/zudo-bus/blob/62f0ec6fe69fcb4ed1cad5ba3d4e449e2cb55f76/doc/docs/overview/power-budget.md) for history. Their endpoint-only heating estimates miss intermediate branches.

### The bus PTCs were removed because they could not protect and broke the budget

In the r3 draft a 0.100 Ω PTC added 120 mV at 1.2 A. Its 4 A trip specification offered no reliable coordination with the source. Every later revision depends on source protection.

## Method

KiCad 10 refills the zones. The model splits 1-D tracks at junctions and via centres, treats pads as equipotential, parallels matching connector pins and rasterises filled zones at 0.25 mm. It ignores track conduction over a zone. Each port is solved at unit current and the solutions are combined linearly. NumPy handles small dense systems. Large planes use SciPy sparse LU when available or Jacobi-preconditioned conjugate gradients.

## Assumptions and remaining risks

- Assume 18 µm of via plating. At the same drill and current, a 15 µm barrel would raise resistance by 20 % and multiply screened rise by about 1.35. Parallel sharing can also change. Confirm finished holes and plating with the fabricator.
- At 100 °C the model uses 16.5, 22.3 and 16.8 mΩ for Q1–Q3. The [UMW C347462 datasheet](https://datasheet.lcsc.com/datasheet/pdf/1a0561fed137f067d03d7cbe21ab64d6.pdf?productCode=C347462) gives 12 mΩ maximum at −4.5 V gate drive and 25 °C on page 2. Figure 4 shows typical temperature scaling only. The inherited 1.4 multiplier at 100 °C is an engineering assumption. An extra 5 mΩ at 0.5 A would add another 2.5 mV.
- Assume 125 °C/W junction-to-ambient on this layout. The M1 junction target is 100 °C with 40 °C ambient. The script also screens 50 °C. Verify startup gate drive, hot resistance, joints and case temperature on real boards.

## Generated reports

Run these commands in the repository with KiCad 10 Python and NumPy. The JSON includes every via branch in each screen, maximum copper and via locations, and the separate rail and return losses.

```sh
python3 scripts/test-power-budget.py
python3 scripts/power-budget.py --profile revised --json r5.json > r5.md
python3 scripts/power-budget.py --profile r4 --json r4.json > r4.md
python3 scripts/power-budget.py --profile r4 --board manufacturing/jlcpcb/2026-12-11-r3/source/zudo-bus.kicad_pcb --json r3.json > r3.md
python3 scripts/power-budget.py --profile base --json r2.json > r2.md
```
