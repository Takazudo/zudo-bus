---
sidebar_position: 8
---

# Power budget

**The r3 board meets the 0.20 V bus allocation for PD15 (M1) on both input types at every header, and for the PD20 screen (M2, M2-T) on the screw input. PD20 on the FASTON input fails on ±12 V at the far headers.** The September board fails every mode by more than 1 V because of its series diodes. Nothing on this page is measured; it is a calculation from the board copper and datasheet limits.

The figures come from `scripts/power-budget.py`, which extracts each power net's copper from the KiCad board as a resistor network and adds the series parts from a parameter table. The full generated reports are at the end of this page.

## Claimed modes and acceptance criteria

These are the manager decisions recorded on [issue #4](https://github.com/Takazudo/zudo-bus/issues/4).

| Mode | Source                                  | +12 V | −12 V |  +5 V | Status                           |
| ---- | --------------------------------------- | ----: | ----: | ----: | -------------------------------- |
| M1   | PD15 = P15 + Board B, screw input P1/P2 | 1.2 A | 0.8 A | 0.5 A | primary claim                    |
| M1-F | M1 with input on FASTON P3–P6           | 1.2 A | 0.8 A | 0.5 A | primary claim, second input type |
| M2   | PD20 = Board P r3 + B20, continuous     | 1.7 A | 1.6 A | 0.3 A | screen only                      |
| M2-T | PD20, 20 ms                             | 2.0 A | 1.9 A | 0.4 A | screen only, electrical          |

Currents are whole-supply targets shared with any daisy-chained bus and other loads. Input wiring uses the regulated zudo-pd terminals: J6.1 GND → P1.1, J6.2 −12 V → P1.2, J7.1 +5 V → P2.1, J7.2 +12 V → P2.2. OSC-specific limits and sequencing are not claimed here.

- **Bus allocation:** rail loss plus return loss, from the bus input pins to the IDC pins, at most 0.20 V per rail at the claimed current. Loads: all current at the nearest header, all at the farthest header, and equal shares across the eight headers. The return carries the sum of rail magnitudes; the signed-balanced case is also reported.
- **Parts at their limits:** any PTC at R1max (r2 only; r3 has none); MOSFET RDS(on) maximum scaled linearly to Tj = 100 °C using the datasheet 125 °C/25 °C ratio; diodes at their maximum forward voltage.
- **Copper:** resistance at 60 °C. Outer copper 2 oz nominal minus 10 % (63 µm), as stated in the r3 order notes; 1 oz (31.5 µm) reported for comparison.
- **Thermal, 40 °C ambient (50 °C reported):** copper rise at most 20 K at the claimed current (IPC-2221 external formula, screen only); MOSFET Tj at most 100 °C; where a PTC is fitted (r2), claimed current at most 0.8 × Ihold at the ambient from the BHFUSE derating table.
- **Faults:** copper, vias and MOSFETs must carry the source let-through until the source acts: PD15's per-rail PTCs (3 A trip) and PD20's latched trip (about 2.1 A). A 4 A case is reported as a screen for sources outside M1/M2. r3 has no bus fuse, so the source protection is the only overcurrent protection.

## r3 board (branch `claude/project-thread-x9fx9j`)

Power path per rail: input → AO4407A / AO4468 / AO4409 (Q1–Q3) → protected rail on the 0.70 mm trunks. The local +5 V mode is retired. The r3 draft had BSMD1812-200-30V PTCs (F1–F3) before the MOSFETs; this budget removed them (see below). Rail trunks change layer through two vias at 26 of 39 layer changes.

### PD15 passes on both inputs; PD20 passes on the screw input only

Total bus loss in mV (2 oz copper), nearest / farthest / equal shares, against 200 mV:

| Mode | Input  | +12 V               | −12 V               | +5 V         |
| ---- | ------ | ------------------- | ------------------- | ------------ |
| M1   | screw  | 43 / 116 / 73       | 27 / 86 / 55        | 21 / 63 / 43 |
| M1-F | FASTON | 104 / 167 / 127     | 80 / 129 / 101      | 52 / 85 / 68 |
| M2   | screw  | 61 / 165 / 104      | 52 / 167 / 107      | 16 / 45 / 30 |
| M2   | FASTON | 147 / **237** / 180 | 156 / **258 / 201** | 36 / 52 / 42 |
| M2-T | screw  | 72 / 194 / 123      | 61 / 199 / 127      | 20 / 58 / 39 |
| M2-T | FASTON | 173 / **278 / 212** | 186 / **307 / 239** | 47 / 70 / 56 |

Bold entries fail. M2-T on the screw input passes with 1–6 mV to spare at the farthest header, which is inside the uncertainty of this calculation. With 1 oz copper, M1 screw +12 V at the farthest header (201 mV), M1-F +12 V far and equal and −12 V far, and every PD20 far case also fail, so 1 oz is unsupported.

### The bus PTCs were removed because they could not protect and broke the budget

In the r3 draft, F1 at R1max (0.100 Ω) contributed 120 mV of the 200 mV +12 V allowance at M1 and 170 mV at M2, and the budget failed M1 +12 V at the farthest header (247 mV) and every PD20 ±12 V case. A 2 A hold / 4 A trip PTC also cannot act before the source: PD15 Board B has 1.5/1.1/1.5 A hold PTCs per rail and PD20 B20 latches at about 2.0/1.9/0.4 A. The manager removed F1–F3 on 2026-12-11 and replaced their lands with 2 mm copper. Overcurrent protection is now the zudo-pd source only, and a source without per-rail protection is unsupported.

### Far-header copper dominates what is left

Copper-only resistance from the input pins to the header (2 oz, 60 °C, mΩ):

| Path                             |       +12 V |       −12 V |        +5 V | GND return |
| -------------------------------- | ----------: | ----------: | ----------: | ---------: |
| Screw input to protected rail    |         5.1 |         5.0 |         7.4 |          – |
| FASTON raw run to protected rail |        52.9 |        67.8 |        64.5 |          – |
| Protected rail, nearest header   | 11.8 (J105) |  2.1 (J105) | 10.7 (J101) |    1.2–3.2 |
| Protected rail, farthest header  | 68.5 (J104) | 70.0 (J104) | 86.4 (J104) |    0.6–3.2 |
| Chain-through, screw ↔ FASTON    |        54.7 |        62.7 |        64.6 |        3.4 |

The MOSFETs add 20 mV (+12 V), 18 mV (−12 V) and 8 mV (+5 V) at M1. The GND return is a plane and contributes at most 14 mV in any claimed case.

### Copper and MOSFET temperatures pass; one J104 via stays single

- Worst trace rise at the claimed current is 1.4 K (M1) and 4.6 K (M2-T) on the 0.70 mm +12 V trunk with 2 oz copper. At the PD15 3 A fault it is 11.4 K. All pass the 20 K screen.
- The +12 V via that feeds J104 alone, at (151.3, 23.9), could not be doubled without breaking clearance. Screened as an 18 µm barrel it rises about 7 K at M1, 22 K at M2-T and 55 K if a 3 A fault is held at J104 until PD15's PTC trips. This is a crude screen; check it in the controlled-short bench row.
- With RθJA = 125 °C/W assumed, MOSFET Tj stays at or below 60 °C in every claimed mode at 50 °C ambient, and at or below 84 °C at a 4 A fault.

### End-to-end, PD15 +12 V and +5 V sit just below an assumed ±5 % module minimum

Information only, M1 screw input, 2 oz, from the low end of the zudo-pd regulator band, with 0.3 m of 18 AWG, screw contacts, and 0.2 m of 28 AWG ribbon with DEALON contacts at both ends:

| Rail  | Source min | Harness | Bus (worst) | Ribbon | Load end | Assumed module min |  Margin |
| ----- | ---------: | ------: | ----------: | -----: | -------: | -----------------: | ------: |
| +12 V |    11.53 V |   44 mV |      116 mV |  11 mV |  11.36 V |            11.40 V |  −41 mV |
| −12 V |    11.74 V |   39 mV |       86 mV |   9 mV |  11.61 V |            11.40 V | +206 mV |
| +5 V  |     4.81 V |   35 mV |       63 mV |   7 mV |   4.70 V |             4.75 V |  −46 mV |

Both shortfalls are set by the source's low limit: from 11.53 V and 4.81 V, the harness and ribbon alone use most of the margin. The ±5 % module tolerance is an assumption; there is no binding Eurorack supply standard.

## September board (r2 package, base 9107a8a)

### Every mode fails by more than 1 V because of the series diodes

- M1 totals are 1.25–1.41 V on ±12 V and 1.88–1.96 V on +5 V. D2 carries 1.2 A at M1, above the SM4007PL's 1 A rating.
- External +5 V at 5.00 V input and 0.5 A, using the datasheet typical curves at 25 °C: D6 0.90 V and D8 0.37 V leave **3.73 V** before resistive losses, which agrees with the ~3.69 V baseline within curve-reading accuracy. After F3, the JP1 shunt, F4 and copper, **3.45–3.50 V reaches the headers**.
- D6 dissipates about 0.55 W at 0.5 A; with the datasheet 180 °C/W it would run near 139 °C at 40 °C ambient.
- The base copper is slightly worse than the revised board's (for example +12 V to J104 is 93 mΩ).

## Unsupported configurations

| Configuration                                               | Reason                                                                                                                                                                                    |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PD20 (M2, M2-T) on the FASTON input                         | ±12 V exceeds the 0.20 V allocation at the far headers; the raw FASTON runs add 53–68 mΩ.                                                                                                 |
| Sources without per-rail overcurrent protection             | r3 has no bus fuse; PD15's PTCs or PD20's latch are the only overcurrent protection.                                                                                                      |
| 1 oz copper                                                 | M1 +12 V at the farthest header fails on the screw input, and several FASTON cases fail.                                                                                                  |
| Daisy-chained buses                                         | The downstream bus adds the chain-through drop (55–65 mΩ rail, 3.4 mΩ GND) on top of its own loss, and the whole-supply limits are shared. No chain is supported at the claimed currents. |
| Two sources on one bus, hot-plugging, an open GND conductor | The MOSFETs conduct in both directions once on; none of these is screened.                                                                                                                |
| PD20 with more than 180 µF of module capacitance per rail   | PD20 B20 is sized for 150/150/100 µF of load capacitance.                                                                                                                                 |
| September board in any mode                                 | Series diodes exceed the allocation; D2 is over its rating at M1.                                                                                                                         |

## Method

The script reads the board with KiCad's `pcbnew` and solves each net with numpy:

- **Tracks** are exact 1-D segments, split wherever another track end or a via centre lands on them (T-junctions).
- **Pads** are equipotential nodes; THT pads join both layers. A port joins all the pads it lists, for example both FASTON tails or a header's two rail pins (the ribbon parallels them).
- **Vias** join the layers through the plated barrel (18 µm plating assumed).
- **Zones** are rasterised from the filled polygons at 0.25 mm after a zone refill; cells within one cell of a pad or via join it. A track's own conduction over a zone is ignored.
- **Series parts** come from the profile table in the script. The `revised` profile is the r3 board at the repository root; `base` is the September r2 package; `base-copper-revised-parts` is a preview of the planned parts on the old copper.
- Each net is solved once per port with a unit current, so every load case is a linear combination. Small nets use a dense solve; the GND plane uses Jacobi-preconditioned conjugate gradients.

Run it with KiCad 10's Python (the same interpreter as `scripts/components.py`):

```sh
python3 scripts/power-budget.py                       # September r2 board
python3 scripts/power-budget.py --profile revised     # revised board at the repository root
python3 scripts/power-budget.py --profile revised --board path/to/zudo-bus.kicad_pcb --json __inbox/budget.json
python3 scripts/test-power-budget.py                  # synthetic-geometry tests
```

A full run takes about four minutes, mostly in the GND plane solve. The test file checks a straight track, a T-junction, an unjoined track, a via between layers, parallel tracks, a rasterised sheet against the sheet-resistance formula, a polygon hole, and the part models.

## Assumptions and remaining risks

- **Copper weight** is 2 oz in the order notes; the verdicts above assume 2 oz finished copper at nominal minus 10 %.
- **IPC-2221 is a screen**, not a thermal model of this board, enclosure or cover. Via rise uses the barrel cross-section in the same formula.
- **MOSFET RDS(on)** is the datasheet maximum scaled to 100 °C; measured drop on fitted parts is not available.
- **MOSFET RθJA of 125 °C/W** is an assumption for the fitted pad area.
- **Harness:** 18 AWG and 28 AWG resistance at 40 °C, 5 mΩ per screw clamp (assumed), 20 mΩ per DEALON contact (datasheet maximum). Module tolerance ±5 % is an assumption.
- **Typical diode curves** were read from the datasheet plots to about ±0.02 V.
- The board remains untested. Bench measurements at the near and far headers are needed before any of these figures are treated as a rating.

## Generated reports

Output of `scripts/power-budget.py` for the r3 board in this commit and for the September r2 board. Regenerate after any copper or part change.

<details>
<summary>r3 board, profile revised</summary>

Profile `revised`: Revised board r3: AO4407A / AO4468 / AO4409 reverse-polarity MOSFET per rail, no bus PTC; local +5 V mode retired.

#### Copper 2oz (63.0 um finished, 60 C)

Copper-only resistance, input terminal to header (rail path, mOhm), with GND return:

| Input  | Rail | Series nets | Nearest header | Farthest header | GND nearest–farthest | Chain-through rail / GND |
| ------ | ---- | ----------: | -------------- | --------------- | -------------------- | ------------------------ |
| screw  | +12V |         5.1 | J105 11.8      | J104 68.5       | 1.2–3.2              | 54.7 / 3.4               |
| screw  | -12V |         5.0 | J105 2.1       | J104 70.0       | 1.2–3.2              | 62.7 / 3.4               |
| screw  | +5V  |         7.4 | J101 10.7      | J104 86.4       | 1.2–3.2              | 64.6 / 3.4               |
| faston | +12V |        52.9 | J105 11.8      | J104 68.5       | 0.6–2.5              | 54.7 / 3.4               |
| faston | -12V |        67.8 | J105 2.1       | J104 70.0       | 0.6–2.5              | 62.7 / 3.4               |
| faston | +5V  |        64.5 | J101 10.7      | J104 86.4       | 0.6–2.5              | 64.6 / 3.4               |

Bus loss (mV) against the 200 mV rail+return allocation, worst header of each case, return as the sum of rail magnitudes (signed-balanced in brackets). Parts use datasheet maxima.

| Mode | Input  | Rail | Case            | Copper | Parts |  Return |     Total | Result |
| ---- | ------ | ---- | --------------- | -----: | ----: | ------: | --------: | ------ |
| M1   | screw  | +12V | nearest (J105)  |     20 |    20 |   3 (1) |   43 (41) | pass   |
| M1   | screw  | +12V | farthest (J104) |     88 |    20 |   8 (3) | 116 (111) | pass   |
| M1   | screw  | +12V | equal (J104)    |     48 |    20 |   5 (2) |   73 (70) | pass   |
| M1   | screw  | -12V | nearest (J105)  |      6 |    18 |  3 (-1) |   27 (22) | pass   |
| M1   | screw  | -12V | farthest (J104) |     60 |    18 |  8 (-3) |   86 (75) | pass   |
| M1   | screw  | -12V | equal (J104)    |     32 |    18 |  5 (-2) |   55 (48) | pass   |
| M1   | screw  | +5V  | nearest (J101)  |      9 |     8 |   4 (1) |   21 (19) | pass   |
| M1   | screw  | +5V  | farthest (J104) |     47 |     8 |   8 (3) |   63 (58) | pass   |
| M1   | screw  | +5V  | equal (J104)    |     29 |     8 |   5 (2) |   43 (39) | pass   |
| M1   | faston | +12V | nearest (J105)  |     78 |    20 |   6 (2) | 104 (100) | pass   |
| M1   | faston | +12V | farthest (J104) |    146 |    20 |   1 (1) | 167 (166) | pass   |
| M1   | faston | +12V | equal (J108)    |    105 |    20 |   2 (0) | 127 (126) | pass   |
| M1   | faston | -12V | nearest (J105)  |     56 |    18 |  6 (-2) |   80 (72) | pass   |
| M1   | faston | -12V | farthest (J104) |    110 |    18 |  1 (-1) | 129 (128) | pass   |
| M1   | faston | -12V | equal (J104)    |     82 |    18 |  1 (-0) |  101 (99) | pass   |
| M1   | faston | +5V  | nearest (J101)  |     38 |     8 |   6 (2) |   52 (48) | pass   |
| M1   | faston | +5V  | farthest (J104) |     75 |     8 |   1 (1) |   85 (84) | pass   |
| M1   | faston | +5V  | equal (J108)    |     58 |     8 |   2 (1) |   68 (67) | pass   |
| M2   | screw  | +12V | nearest (J105)  |     29 |    28 |   4 (0) |   61 (57) | pass   |
| M2   | screw  | +12V | farthest (J104) |    125 |    28 |  12 (1) | 165 (155) | pass   |
| M2   | screw  | +12V | equal (J104)    |     69 |    28 |   7 (1) |  104 (97) | pass   |
| M2   | screw  | -12V | nearest (J105)  |     12 |    36 |  4 (-0) |   52 (47) | pass   |
| M2   | screw  | -12V | farthest (J104) |    120 |    36 | 12 (-1) | 167 (154) | pass   |
| M2   | screw  | -12V | equal (J104)    |     64 |    36 |  7 (-1) |  107 (98) | pass   |
| M2   | screw  | +5V  | nearest (J101)  |      5 |     5 |   5 (1) |   16 (11) | pass   |
| M2   | screw  | +5V  | farthest (J104) |     28 |     5 |  12 (1) |   45 (34) | pass   |
| M2   | screw  | +5V  | equal (J104)    |     17 |     5 |   7 (1) |   30 (23) | pass   |
| M2   | faston | +12V | nearest (J105)  |    110 |    28 |   9 (1) | 147 (139) | pass   |
| M2   | faston | +12V | farthest (J104) |    206 |    28 |   2 (0) | 237 (235) | FAIL   |
| M2   | faston | +12V | equal (J108)    |    149 |    28 |   3 (0) | 180 (178) | pass   |
| M2   | faston | -12V | nearest (J105)  |    112 |    36 |  9 (-1) | 156 (147) | pass   |
| M2   | faston | -12V | farthest (J104) |    220 |    36 |  2 (-0) | 258 (256) | FAIL   |
| M2   | faston | -12V | equal (J104)    |    164 |    36 |  1 (-0) | 201 (200) | FAIL   |
| M2   | faston | +5V  | nearest (J101)  |     23 |     5 |   8 (1) |   36 (29) | pass   |
| M2   | faston | +5V  | farthest (J104) |     45 |     5 |   2 (0) |   52 (51) | pass   |
| M2   | faston | +5V  | equal (J108)    |     35 |     5 |   3 (0) |   42 (40) | pass   |
| M2-T | screw  | +12V | nearest (J105)  |     34 |    33 |   5 (1) |   72 (68) | pass   |
| M2-T | screw  | +12V | farthest (J104) |    147 |    33 |  14 (2) | 194 (182) | pass   |
| M2-T | screw  | +12V | equal (J104)    |     81 |    33 |   9 (1) | 123 (115) | pass   |
| M2-T | screw  | -12V | nearest (J105)  |     14 |    42 |  5 (-1) |   61 (55) | pass   |
| M2-T | screw  | -12V | farthest (J104) |    143 |    42 | 14 (-2) | 199 (183) | pass   |
| M2-T | screw  | -12V | equal (J104)    |     76 |    42 |  9 (-1) | 127 (117) | pass   |
| M2-T | screw  | +5V  | nearest (J101)  |      7 |     7 |   6 (1) |   20 (15) | pass   |
| M2-T | screw  | +5V  | farthest (J104) |     38 |     7 |  14 (2) |   58 (46) | pass   |
| M2-T | screw  | +5V  | equal (J104)    |     23 |     7 |   9 (1) |   39 (31) | pass   |
| M2-T | faston | +12V | nearest (J105)  |    130 |    33 |  11 (1) | 173 (164) | pass   |
| M2-T | faston | +12V | farthest (J104) |    243 |    33 |   2 (0) | 278 (276) | FAIL   |
| M2-T | faston | +12V | equal (J108)    |    175 |    33 |   3 (0) | 212 (210) | FAIL   |
| M2-T | faston | -12V | nearest (J105)  |    133 |    42 | 11 (-1) | 186 (174) | pass   |
| M2-T | faston | -12V | farthest (J104) |    262 |    42 |  2 (-0) | 307 (304) | FAIL   |
| M2-T | faston | -12V | equal (J104)    |    195 |    42 |  2 (-0) | 239 (237) | FAIL   |
| M2-T | faston | +5V  | nearest (J101)  |     30 |     7 |  10 (1) |   47 (38) | pass   |
| M2-T | faston | +5V  | farthest (J104) |     60 |     7 |   2 (0) |   70 (67) | pass   |
| M2-T | faston | +5V  | equal (J108)    |     46 |     7 |   3 (0) |   56 (53) | pass   |

Worst copper element per net (IPC-2221 external screen, rise in K at the element with the highest rise; all claimed current at the nearest or farthest header, both input types; faults are one rail at a time with its return):

| Net       |    M1 (1.2/0.8/0.5 A) |    M2 (1.7/1.6/0.3 A) |    M2-T (2/1.9/0.4 A) |              3 A fault |           2.1 A fault |              4 A fault |
| --------- | --------------------: | --------------------: | --------------------: | ---------------------: | --------------------: | ---------------------: |
| +12V in   | 0.8 (1.00 mm, 1.20 A) | 1.7 (1.00 mm, 1.70 A) | 2.5 (1.00 mm, 2.00 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| +12V rail | 1.4 (0.70 mm, 1.20 A) | 3.1 (0.70 mm, 1.70 A) | 4.6 (0.70 mm, 2.00 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| +5V in    | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| +5V rail  | 0.2 (0.70 mm, 0.50 A) | 0.1 (0.70 mm, 0.30 A) | 0.1 (0.70 mm, 0.40 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| -12V in   | 0.3 (1.00 mm, 0.80 A) | 1.5 (1.00 mm, 1.60 A) | 2.3 (1.00 mm, 1.90 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| -12V rail | 0.6 (0.70 mm, 0.80 A) | 2.7 (0.70 mm, 1.60 A) | 4.1 (0.70 mm, 1.90 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| GND       | 0.7 (0.25 mm, 0.42 A) | 1.7 (0.25 mm, 0.61 A) | 2.5 (0.25 mm, 0.73 A) |  1.1 (0.25 mm, 0.51 A) | 0.5 (0.25 mm, 0.36 A) |  2.1 (0.25 mm, 0.68 A) |

Hottest via per net (single via, barrel screened as a 18 um conductor of equal area; current A / rise K):

| Net       |        M1 (1.2/0.8/0.5 A) |         M2 (1.7/1.6/0.3 A) |         M2-T (2/1.9/0.4 A) |                  3 A fault |                2.1 A fault |                   4 A fault |
| --------- | ------------------------: | -------------------------: | -------------------------: | -------------------------: | -------------------------: | --------------------------: |
| +12V in   |                         – |                          – |                          – |                          – |                          – |                           – |
| +12V rail | 1.20 / 7 at (151.3, 23.9) | 1.70 / 15 at (151.3, 23.9) | 2.00 / 22 at (151.3, 23.9) | 3.00 / 55 at (151.3, 23.9) | 2.10 / 25 at (151.3, 23.9) | 4.00 / 106 at (151.3, 23.9) |
| +5V in    |                         – |                          – |                          – |                          – |                          – |                           – |
| +5V rail  | 0.50 / 1 at (146.4, 16.4) |  0.30 / 0 at (146.4, 16.4) |  0.40 / 1 at (146.4, 16.4) | 3.00 / 55 at (146.4, 16.4) | 2.10 / 25 at (146.4, 16.4) | 4.00 / 106 at (146.4, 16.4) |
| -12V in   |  0.80 / 1 at (32.5, 22.4) |   1.60 / 6 at (32.5, 22.4) |   1.90 / 8 at (32.5, 22.4) |  3.00 / 24 at (32.5, 22.4) |  2.10 / 11 at (32.5, 22.4) |   4.00 / 46 at (32.5, 22.4) |
| -12V rail | 0.40 / 1 at (164.2, 23.8) |  0.80 / 3 at (164.2, 23.8) |  0.95 / 4 at (165.2, 23.8) | 1.50 / 11 at (164.2, 23.8) |  1.05 / 5 at (164.2, 23.8) |  2.00 / 22 at (164.2, 23.8) |
| GND       |  0.04 / 0 at (40.6, 15.4) |   0.06 / 0 at (40.6, 15.4) |   0.07 / 0 at (40.6, 15.4) |   0.05 / 0 at (40.6, 15.4) |   0.04 / 0 at (40.6, 15.4) |    0.07 / 0 at (40.6, 15.4) |

External +5 V delivered at 5.00 V input, 0.5 A, datasheet typical diode curves at 25 C, any PTC at R1max, copper, return as above:

| Input  | Nearest | Farthest | Equal shares |
| ------ | ------: | -------: | -----------: |
| screw  |  4.98 V |   4.94 V |       4.96 V |
| faston |  4.95 V |   4.91 V |       4.93 V |

#### Copper 1oz (31.5 um finished, 60 C)

Copper-only resistance, input terminal to header (rail path, mOhm), with GND return:

| Input  | Rail | Series nets | Nearest header | Farthest header | GND nearest–farthest | Chain-through rail / GND |
| ------ | ---- | ----------: | -------------- | --------------- | -------------------- | ------------------------ |
| screw  | +12V |        10.2 | J105 22.2      | J104 127.0      | 2.5–6.4              | 109.4 / 6.9              |
| screw  | -12V |        10.1 | J105 4.3       | J104 138.2      | 2.5–6.4              | 124.4 / 6.9              |
| screw  | +5V  |        14.8 | J101 21.3      | J104 154.0      | 2.5–6.4              | 129.2 / 6.9              |
| faston | +12V |       105.9 | J105 22.2      | J104 127.0      | 1.1–4.9              | 109.4 / 6.9              |
| faston | -12V |       134.4 | J105 4.3       | J104 138.2      | 1.1–4.9              | 124.4 / 6.9              |
| faston | +5V  |       129.0 | J101 21.3      | J104 154.0      | 1.1–4.9              | 129.2 / 6.9              |

Bus loss (mV) against the 200 mV rail+return allocation, worst header of each case, return as the sum of rail magnitudes (signed-balanced in brackets). Parts use datasheet maxima.

| Mode | Input  | Rail | Case            | Copper | Parts |  Return |     Total | Result |
| ---- | ------ | ---- | --------------- | -----: | ----: | ------: | --------: | ------ |
| M1   | screw  | +12V | nearest (J105)  |     39 |    20 |   6 (2) |   65 (61) | pass   |
| M1   | screw  | +12V | farthest (J104) |    165 |    20 |  16 (6) | 201 (190) | FAIL   |
| M1   | screw  | +12V | equal (J104)    |     91 |    20 |  10 (4) | 121 (115) | pass   |
| M1   | screw  | -12V | nearest (J105)  |     12 |    18 |  6 (-2) |   36 (27) | pass   |
| M1   | screw  | -12V | farthest (J104) |    119 |    18 | 16 (-6) | 152 (131) | pass   |
| M1   | screw  | -12V | equal (J104)    |     64 |    18 | 10 (-4) |   92 (78) | pass   |
| M1   | screw  | +5V  | nearest (J101)  |     18 |     8 |   7 (3) |   34 (29) | pass   |
| M1   | screw  | +5V  | farthest (J104) |     84 |     8 |  16 (6) |  109 (99) | pass   |
| M1   | screw  | +5V  | equal (J104)    |     52 |     8 |  10 (4) |   71 (64) | pass   |
| M1   | faston | +12V | nearest (J105)  |    154 |    20 |  12 (4) | 186 (178) | pass   |
| M1   | faston | +12V | farthest (J104) |    279 |    20 |   3 (1) | 302 (300) | FAIL   |
| M1   | faston | +12V | equal (J108)    |    205 |    20 |   4 (1) | 229 (226) | FAIL   |
| M1   | faston | -12V | nearest (J105)  |    111 |    18 | 12 (-4) | 141 (124) | pass   |
| M1   | faston | -12V | farthest (J104) |    218 |    18 |  3 (-1) | 239 (235) | FAIL   |
| M1   | faston | -12V | equal (J104)    |    163 |    18 |  2 (-1) | 183 (180) | pass   |
| M1   | faston | +5V  | nearest (J101)  |     75 |     8 |  11 (4) |   95 (88) | pass   |
| M1   | faston | +5V  | farthest (J104) |    141 |     8 |   3 (1) | 153 (151) | pass   |
| M1   | faston | +5V  | equal (J108)    |    109 |     8 |   4 (1) | 121 (119) | pass   |
| M2   | screw  | +12V | nearest (J105)  |     55 |    28 |   9 (1) |   92 (84) | pass   |
| M2   | screw  | +12V | farthest (J104) |    233 |    28 |  23 (3) | 285 (264) | FAIL   |
| M2   | screw  | +12V | equal (J104)    |    129 |    28 |  15 (2) | 172 (159) | pass   |
| M2   | screw  | -12V | nearest (J105)  |     23 |    36 |  9 (-1) |   68 (58) | pass   |
| M2   | screw  | -12V | farthest (J104) |    237 |    36 | 23 (-3) | 296 (270) | FAIL   |
| M2   | screw  | -12V | equal (J104)    |    127 |    36 | 15 (-2) | 177 (161) | pass   |
| M2   | screw  | +5V  | nearest (J101)  |     11 |     5 |  10 (1) |   26 (17) | pass   |
| M2   | screw  | +5V  | farthest (J104) |     51 |     5 |  23 (3) |   79 (58) | pass   |
| M2   | screw  | +5V  | equal (J104)    |     31 |     5 |  15 (2) |   51 (38) | pass   |
| M2   | faston | +12V | nearest (J105)  |    218 |    28 |  18 (2) | 264 (248) | FAIL   |
| M2   | faston | +12V | farthest (J104) |    396 |    28 |   4 (0) | 428 (424) | FAIL   |
| M2   | faston | +12V | equal (J108)    |    291 |    28 |   5 (0) | 324 (320) | FAIL   |
| M2   | faston | -12V | nearest (J105)  |    222 |    36 | 18 (-2) | 275 (256) | FAIL   |
| M2   | faston | -12V | farthest (J104) |    436 |    36 |  4 (-0) | 476 (471) | FAIL   |
| M2   | faston | -12V | equal (J104)    |    326 |    36 |  3 (-0) | 365 (361) | FAIL   |
| M2   | faston | +5V  | nearest (J101)  |     45 |     5 |  17 (2) |   67 (52) | pass   |
| M2   | faston | +5V  | farthest (J104) |     85 |     5 |   4 (0) |   94 (90) | pass   |
| M2   | faston | +5V  | equal (J107)    |     63 |     5 |   8 (1) |   76 (71) | pass   |
| M2-T | screw  | +12V | nearest (J105)  |     65 |    33 |  11 (1) |  109 (99) | pass   |
| M2-T | screw  | +12V | farthest (J104) |    274 |    33 |  28 (3) | 335 (311) | FAIL   |
| M2-T | screw  | +12V | equal (J104)    |    152 |    33 |  18 (2) | 203 (187) | FAIL   |
| M2-T | screw  | -12V | nearest (J105)  |     27 |    42 | 11 (-1) |   80 (68) | pass   |
| M2-T | screw  | -12V | farthest (J104) |    282 |    42 | 28 (-3) | 352 (321) | FAIL   |
| M2-T | screw  | -12V | equal (J104)    |    151 |    42 | 18 (-2) | 211 (191) | FAIL   |
| M2-T | screw  | +5V  | nearest (J101)  |     14 |     7 |  12 (1) |   34 (23) | pass   |
| M2-T | screw  | +5V  | farthest (J104) |     67 |     7 |  28 (3) |  102 (77) | pass   |
| M2-T | screw  | +5V  | equal (J104)    |     42 |     7 |  18 (2) |   66 (51) | pass   |
| M2-T | faston | +12V | nearest (J105)  |    256 |    33 |  21 (2) | 310 (292) | FAIL   |
| M2-T | faston | +12V | farthest (J104) |    466 |    33 |   5 (1) | 504 (499) | FAIL   |
| M2-T | faston | +12V | equal (J108)    |    342 |    33 |   6 (0) | 381 (377) | FAIL   |
| M2-T | faston | -12V | nearest (J105)  |    264 |    42 | 21 (-2) | 327 (303) | FAIL   |
| M2-T | faston | -12V | farthest (J104) |    518 |    42 |  5 (-1) | 565 (560) | FAIL   |
| M2-T | faston | -12V | equal (J104)    |    387 |    42 |  4 (-0) | 433 (429) | FAIL   |
| M2-T | faston | +5V  | nearest (J101)  |     60 |     7 |  20 (2) |   87 (69) | pass   |
| M2-T | faston | +5V  | farthest (J104) |    113 |     7 |   5 (1) | 125 (120) | pass   |
| M2-T | faston | +5V  | equal (J108)    |     87 |     7 |   6 (1) |  100 (95) | pass   |

Worst copper element per net (IPC-2221 external screen, rise in K at the element with the highest rise; all claimed current at the nearest or farthest header, both input types; faults are one rail at a time with its return):

| Net       |    M1 (1.2/0.8/0.5 A) |    M2 (1.7/1.6/0.3 A) |     M2-T (2/1.9/0.4 A) |              3 A fault |            2.1 A fault |              4 A fault |
| --------- | --------------------: | --------------------: | ---------------------: | ---------------------: | ---------------------: | ---------------------: |
| +12V in   | 2.5 (1.00 mm, 1.20 A) | 5.5 (1.00 mm, 1.70 A) |  7.9 (1.00 mm, 2.00 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| +12V rail | 4.5 (0.70 mm, 1.20 A) | 9.9 (0.70 mm, 1.70 A) | 14.3 (0.70 mm, 2.00 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| +5V in    | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| +5V rail  | 0.6 (0.70 mm, 0.50 A) | 0.2 (0.70 mm, 0.30 A) |  0.4 (0.70 mm, 0.40 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| -12V in   | 1.0 (1.00 mm, 0.80 A) | 4.8 (1.00 mm, 1.60 A) |  7.1 (1.00 mm, 1.90 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| -12V rail | 1.8 (0.70 mm, 0.80 A) | 8.6 (0.70 mm, 1.60 A) | 12.7 (0.70 mm, 1.90 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| GND       | 2.3 (0.25 mm, 0.42 A) | 5.2 (0.25 mm, 0.61 A) |  7.8 (0.25 mm, 0.73 A) |  3.4 (0.25 mm, 0.51 A) |  1.5 (0.25 mm, 0.36 A) |  6.6 (0.25 mm, 0.68 A) |

Hottest via per net (single via, barrel screened as a 18 um conductor of equal area; current A / rise K):

| Net       |        M1 (1.2/0.8/0.5 A) |         M2 (1.7/1.6/0.3 A) |         M2-T (2/1.9/0.4 A) |                  3 A fault |                2.1 A fault |                   4 A fault |
| --------- | ------------------------: | -------------------------: | -------------------------: | -------------------------: | -------------------------: | --------------------------: |
| +12V in   |                         – |                          – |                          – |                          – |                          – |                           – |
| +12V rail | 1.20 / 7 at (151.3, 23.9) | 1.70 / 15 at (151.3, 23.9) | 2.00 / 22 at (151.3, 23.9) | 3.00 / 55 at (151.3, 23.9) | 2.10 / 25 at (151.3, 23.9) | 4.00 / 106 at (151.3, 23.9) |
| +5V in    |                         – |                          – |                          – |                          – |                          – |                           – |
| +5V rail  |  0.50 / 1 at (41.8, 16.2) |   0.30 / 0 at (41.8, 16.2) |   0.40 / 1 at (50.3, 16.4) |  3.00 / 55 at (41.8, 16.2) |  2.10 / 25 at (41.8, 16.2) |  4.00 / 106 at (41.8, 16.2) |
| -12V in   |  0.80 / 1 at (32.5, 22.4) |   1.60 / 6 at (32.5, 22.4) |   1.90 / 8 at (32.5, 22.4) |  3.00 / 24 at (32.5, 22.4) |  2.10 / 11 at (32.5, 22.4) |   4.00 / 46 at (32.5, 22.4) |
| -12V rail | 0.40 / 1 at (164.2, 18.3) |  0.80 / 3 at (164.2, 18.3) |  0.95 / 4 at (164.2, 18.3) | 1.50 / 11 at (164.2, 18.3) |  1.05 / 5 at (164.2, 18.3) |  2.00 / 22 at (164.2, 18.3) |
| GND       |  0.06 / 0 at (40.6, 15.4) |   0.08 / 0 at (40.6, 15.4) |   0.10 / 0 at (40.6, 15.4) |   0.07 / 0 at (40.6, 15.4) |   0.05 / 0 at (40.6, 15.4) |    0.09 / 0 at (40.6, 15.4) |

External +5 V delivered at 5.00 V input, 0.5 A, datasheet typical diode curves at 25 C, any PTC at R1max, copper, return as above:

| Input  | Nearest | Farthest | Equal shares |
| ------ | ------: | -------: | -----------: |
| screw  |  4.97 V |   4.89 V |       4.93 V |
| faston |  4.90 V |   4.85 V |       4.88 V |

#### Series semiconductor screen

| Rail | Ref | Part    | Mode                                                                 | Ambient | Current | R or rating |  Power | Tj / result |
| ---- | --- | ------- | -------------------------------------------------------------------- | ------: | ------: | ----------- | -----: | ----------- |
| +12V | Q1  | AO4407A | M1                                                                   |    40 C |    1.20 | 16.5 mOhm   |  24 mW | 43 C pass   |
| +12V | Q1  | AO4407A | M1                                                                   |    50 C |    1.20 | 16.5 mOhm   |  24 mW | 53 C pass   |
| +12V | Q1  | AO4407A | M2                                                                   |    40 C |    1.70 | 16.5 mOhm   |  48 mW | 46 C pass   |
| +12V | Q1  | AO4407A | M2                                                                   |    50 C |    1.70 | 16.5 mOhm   |  48 mW | 56 C pass   |
| +12V | Q1  | AO4407A | M2-T                                                                 |    40 C |    2.00 | 16.5 mOhm   |  66 mW | 48 C pass   |
| +12V | Q1  | AO4407A | M2-T                                                                 |    50 C |    2.00 | 16.5 mOhm   |  66 mW | 58 C pass   |
| +12V | Q1  | AO4407A | fault: PD15 per-rail PTC (3 A trip)                                  |    40 C |    3.00 | 16.5 mOhm   | 149 mW | 59 C pass   |
| +12V | Q1  | AO4407A | fault: PD20 latched trip (~2.1 A)                                    |    40 C |    2.10 | 16.5 mOhm   |  73 mW | 49 C pass   |
| +12V | Q1  | AO4407A | fault: 4 A screen (sources outside M1/M2, or a bus PTC trip at 25 C) |    40 C |    4.00 | 16.5 mOhm   | 265 mW | 73 C pass   |
| -12V | Q2  | AO4468  | M1                                                                   |    40 C |    0.80 | 22.3 mOhm   |  14 mW | 42 C pass   |
| -12V | Q2  | AO4468  | M1                                                                   |    50 C |    0.80 | 22.3 mOhm   |  14 mW | 52 C pass   |
| -12V | Q2  | AO4468  | M2                                                                   |    40 C |    1.60 | 22.3 mOhm   |  57 mW | 47 C pass   |
| -12V | Q2  | AO4468  | M2                                                                   |    50 C |    1.60 | 22.3 mOhm   |  57 mW | 57 C pass   |
| -12V | Q2  | AO4468  | M2-T                                                                 |    40 C |    1.90 | 22.3 mOhm   |  80 mW | 50 C pass   |
| -12V | Q2  | AO4468  | M2-T                                                                 |    50 C |    1.90 | 22.3 mOhm   |  80 mW | 60 C pass   |
| -12V | Q2  | AO4468  | fault: PD15 per-rail PTC (3 A trip)                                  |    40 C |    3.00 | 22.3 mOhm   | 200 mW | 65 C pass   |
| -12V | Q2  | AO4468  | fault: PD20 latched trip (~2.1 A)                                    |    40 C |    2.10 | 22.3 mOhm   |  98 mW | 52 C pass   |
| -12V | Q2  | AO4468  | fault: 4 A screen (sources outside M1/M2, or a bus PTC trip at 25 C) |    40 C |    4.00 | 22.3 mOhm   | 356 mW | 84 C pass   |
| +5V  | Q3  | AO4409  | M1                                                                   |    40 C |    0.50 | 16.8 mOhm   |   4 mW | 41 C pass   |
| +5V  | Q3  | AO4409  | M1                                                                   |    50 C |    0.50 | 16.8 mOhm   |   4 mW | 51 C pass   |
| +5V  | Q3  | AO4409  | M2                                                                   |    40 C |    0.30 | 16.8 mOhm   |   2 mW | 40 C pass   |
| +5V  | Q3  | AO4409  | M2                                                                   |    50 C |    0.30 | 16.8 mOhm   |   2 mW | 50 C pass   |
| +5V  | Q3  | AO4409  | M2-T                                                                 |    40 C |    0.40 | 16.8 mOhm   |   3 mW | 40 C pass   |
| +5V  | Q3  | AO4409  | M2-T                                                                 |    50 C |    0.40 | 16.8 mOhm   |   3 mW | 50 C pass   |
| +5V  | Q3  | AO4409  | fault: PD15 per-rail PTC (3 A trip)                                  |    40 C |    3.00 | 16.8 mOhm   | 151 mW | 59 C pass   |
| +5V  | Q3  | AO4409  | fault: PD20 latched trip (~2.1 A)                                    |    40 C |    2.10 | 16.8 mOhm   |  74 mW | 49 C pass   |
| +5V  | Q3  | AO4409  | fault: 4 A screen (sources outside M1/M2, or a bus PTC trip at 25 C) |    40 C |    4.00 | 16.8 mOhm   | 269 mW | 74 C pass   |

#### End-to-end screen, information only (2 oz, screw input, M1)

| Rail | Source min | Harness |    Bus | Ribbon (equal shares) | Load end | Module min (assumed) |  Margin |
| ---- | ---------: | ------: | -----: | --------------------: | -------: | -------------------: | ------: |
| +12V |      11.53 |   44 mV | 116 mV |                 11 mV |    11.36 |                11.40 |  -41 mV |
| -12V |      11.74 |   39 mV |  86 mV |                  9 mV |    11.61 |                11.40 | +206 mV |
| +5V  |       4.81 |   35 mV |  63 mV |                  7 mV |     4.70 |                 4.75 |  -46 mV |

</details>

<details>
<summary>September r2 board, profile base</summary>

Profile `base`: September r2 package board (copper as base 9107a8a): SM4007PL series diodes, D8 SS14, JP1 shunt on external +5 V, F4.

#### Copper 2oz (63.0 um finished, 60 C)

Copper-only resistance, input terminal to header (rail path, mOhm), with GND return:

| Input  | Rail | Series nets | Nearest header | Farthest header | GND nearest–farthest | Chain-through rail / GND |
| ------ | ---- | ----------: | -------------- | --------------- | -------------------- | ------------------------ |
| screw  | +12V |         6.3 | J105 28.7      | J104 93.4       | 1.5–3.3              | 60.4 / 3.5               |
| screw  | -12V |         5.0 | J105 15.9      | J104 81.9       | 1.5–3.3              | 65.7 / 3.5               |
| screw  | +5V  |        12.0 | J101 14.2      | J104 101.3      | 1.5–3.3              | 67.3 / 3.5               |
| faston | +12V |        66.7 | J105 28.7      | J104 93.4       | 0.5–2.3              | 60.4 / 3.5               |
| faston | -12V |        70.7 | J105 15.9      | J104 81.9       | 0.5–2.3              | 65.7 / 3.5               |
| faston | +5V  |        79.3 | J101 14.2      | J104 101.3      | 0.5–2.3              | 67.3 / 3.5               |

Bus loss (mV) against the 200 mV rail+return allocation, worst header of each case, return as the sum of rail magnitudes (signed-balanced in brackets). Parts use datasheet maxima.

| Mode | Input  | Rail | Case            | Copper | Parts |  Return |       Total | Result |
| ---- | ------ | ---- | --------------- | -----: | ----: | ------: | ----------: | ------ |
| M1   | screw  | +12V | nearest (J105)  |     42 |  1220 |   4 (1) | 1266 (1263) | FAIL   |
| M1   | screw  | +12V | farthest (J104) |    120 |  1220 |   8 (3) | 1348 (1343) | FAIL   |
| M1   | screw  | +12V | equal (J104)    |     74 |  1220 |   6 (2) | 1300 (1296) | FAIL   |
| M1   | screw  | -12V | nearest (J105)  |     17 |  1228 |  4 (-1) | 1248 (1243) | FAIL   |
| M1   | screw  | -12V | farthest (J104) |     69 |  1228 |  8 (-3) | 1306 (1295) | FAIL   |
| M1   | screw  | -12V | equal (J104)    |     40 |  1228 |  6 (-2) | 1273 (1266) | FAIL   |
| M1   | screw  | +5V  | nearest (J101)  |     13 |  1865 |   4 (1) | 1882 (1880) | FAIL   |
| M1   | screw  | +5V  | farthest (J104) |     57 |  1865 |   8 (3) | 1930 (1925) | FAIL   |
| M1   | screw  | +5V  | equal (J104)    |     36 |  1865 |   6 (2) | 1907 (1903) | FAIL   |
| M1   | faston | +12V | nearest (J105)  |    114 |  1220 |   6 (2) | 1340 (1337) | FAIL   |
| M1   | faston | +12V | farthest (J104) |    192 |  1220 |   1 (0) | 1413 (1413) | FAIL   |
| M1   | faston | +12V | equal (J108)    |    146 |  1220 |   2 (0) | 1368 (1367) | FAIL   |
| M1   | faston | -12V | nearest (J105)  |     69 |  1228 |  6 (-2) | 1303 (1295) | FAIL   |
| M1   | faston | -12V | farthest (J104) |    122 |  1228 |  1 (-0) | 1351 (1350) | FAIL   |
| M1   | faston | -12V | equal (J104)    |     92 |  1228 |  1 (-0) | 1321 (1320) | FAIL   |
| M1   | faston | +5V  | nearest (J101)  |     47 |  1865 |   5 (2) | 1917 (1914) | FAIL   |
| M1   | faston | +5V  | farthest (J104) |     90 |  1865 |   1 (0) | 1957 (1956) | FAIL   |
| M1   | faston | +5V  | equal (J108)    |     70 |  1865 |   2 (1) | 1936 (1935) | FAIL   |
| M2   | screw  | +12V | nearest (J105)  |     60 |  1270 |   5 (1) | 1335 (1330) | FAIL   |
| M2   | screw  | +12V | farthest (J104) |    170 |  1270 |  12 (1) | 1451 (1441) | FAIL   |
| M2   | screw  | +12V | equal (J104)    |    105 |  1270 |   8 (1) | 1383 (1376) | FAIL   |
| M2   | screw  | -12V | nearest (J105)  |     33 |  1356 |  5 (-1) | 1395 (1389) | FAIL   |
| M2   | screw  | -12V | farthest (J104) |    139 |  1356 | 12 (-1) | 1507 (1494) | FAIL   |
| M2   | screw  | -12V | equal (J104)    |     80 |  1356 |  8 (-1) | 1444 (1435) | FAIL   |
| M2   | screw  | +5V  | nearest (J101)  |      8 |  1779 |   6 (1) | 1793 (1788) | FAIL   |
| M2   | screw  | +5V  | farthest (J104) |     34 |  1779 |  12 (1) | 1825 (1814) | FAIL   |
| M2   | screw  | +5V  | equal (J104)    |     22 |  1779 |   8 (1) | 1809 (1801) | FAIL   |
| M2   | faston | +12V | nearest (J105)  |    162 |  1270 |   8 (1) | 1440 (1433) | FAIL   |
| M2   | faston | +12V | farthest (J104) |    272 |  1270 |   2 (0) | 1544 (1542) | FAIL   |
| M2   | faston | +12V | equal (J108)    |    207 |  1270 |   2 (0) | 1479 (1478) | FAIL   |
| M2   | faston | -12V | nearest (J105)  |    139 |  1356 |  8 (-1) | 1503 (1494) | FAIL   |
| M2   | faston | -12V | farthest (J104) |    244 |  1356 |  2 (-0) | 1602 (1600) | FAIL   |
| M2   | faston | -12V | equal (J104)    |    185 |  1356 |  1 (-0) | 1542 (1541) | FAIL   |
| M2   | faston | +5V  | nearest (J101)  |     28 |  1779 |   8 (1) | 1815 (1808) | FAIL   |
| M2   | faston | +5V  | farthest (J104) |     54 |  1779 |   2 (0) | 1835 (1833) | FAIL   |
| M2   | faston | +5V  | equal (J108)    |     42 |  1779 |   2 (0) | 1823 (1821) | FAIL   |
| M2-T | screw  | +12V | nearest (J105)  |     70 |  1300 |   7 (1) | 1377 (1371) | FAIL   |
| M2-T | screw  | +12V | farthest (J104) |    199 |  1300 |  14 (2) | 1514 (1501) | FAIL   |
| M2-T | screw  | +12V | equal (J104)    |    124 |  1300 |  10 (1) | 1434 (1425) | FAIL   |
| M2-T | screw  | -12V | nearest (J105)  |     40 |  1404 |  7 (-1) | 1450 (1443) | FAIL   |
| M2-T | screw  | -12V | farthest (J104) |    165 |  1404 | 14 (-2) | 1583 (1567) | FAIL   |
| M2-T | screw  | -12V | equal (J104)    |     95 |  1404 | 10 (-1) | 1508 (1498) | FAIL   |
| M2-T | screw  | +5V  | nearest (J101)  |     10 |  1822 |   7 (1) | 1840 (1833) | FAIL   |
| M2-T | screw  | +5V  | farthest (J104) |     45 |  1822 |  14 (2) | 1882 (1869) | FAIL   |
| M2-T | screw  | +5V  | equal (J104)    |     29 |  1822 |  10 (1) | 1860 (1852) | FAIL   |
| M2-T | faston | +12V | nearest (J105)  |    191 |  1300 |  10 (1) | 1501 (1492) | FAIL   |
| M2-T | faston | +12V | farthest (J104) |    320 |  1300 |   2 (0) | 1622 (1620) | FAIL   |
| M2-T | faston | +12V | equal (J108)    |    244 |  1300 |   3 (0) | 1546 (1545) | FAIL   |
| M2-T | faston | -12V | nearest (J105)  |    164 |  1404 | 10 (-1) | 1578 (1567) | FAIL   |
| M2-T | faston | -12V | farthest (J104) |    290 |  1404 |  2 (-0) | 1696 (1694) | FAIL   |
| M2-T | faston | -12V | equal (J104)    |    220 |  1404 |  2 (-0) | 1625 (1623) | FAIL   |
| M2-T | faston | +5V  | nearest (J101)  |     37 |  1822 |   9 (1) | 1868 (1860) | FAIL   |
| M2-T | faston | +5V  | farthest (J104) |     72 |  1822 |   2 (0) | 1896 (1895) | FAIL   |
| M2-T | faston | +5V  | equal (J108)    |     56 |  1822 |   3 (0) | 1880 (1878) | FAIL   |

Worst copper element per net (IPC-2221 external screen, rise in K at the element with the highest rise; all claimed current at the nearest or farthest header, both input types; faults are one rail at a time with its return):

| Net           |    M1 (1.2/0.8/0.5 A) |    M2 (1.7/1.6/0.3 A) |    M2-T (2/1.9/0.4 A) |              3 A fault |           2.1 A fault |              4 A fault |
| ------------- | --------------------: | --------------------: | --------------------: | ---------------------: | --------------------: | ---------------------: |
| +12V in       | 0.8 (1.00 mm, 1.20 A) | 1.7 (1.00 mm, 1.70 A) | 2.5 (1.00 mm, 2.00 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| +12V rail     | 1.4 (0.70 mm, 1.20 A) | 3.1 (0.70 mm, 1.70 A) | 4.6 (0.70 mm, 2.00 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| +5V PSU       | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| +5V in        | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| +5V rail      | 0.2 (0.70 mm, 0.50 A) | 0.1 (0.70 mm, 0.30 A) | 0.1 (0.70 mm, 0.40 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| -12V in       | 0.3 (1.00 mm, 0.80 A) | 1.5 (1.00 mm, 1.60 A) | 2.3 (1.00 mm, 1.90 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| -12V rail     | 0.6 (0.70 mm, 0.80 A) | 2.7 (0.70 mm, 1.60 A) | 4.1 (0.70 mm, 1.90 A) | 11.4 (0.70 mm, 3.00 A) | 5.1 (0.70 mm, 2.10 A) | 22.0 (0.70 mm, 4.00 A) |
| GND           | 0.7 (0.25 mm, 0.42 A) | 1.7 (0.25 mm, 0.61 A) | 2.5 (0.25 mm, 0.73 A) |  1.2 (0.25 mm, 0.52 A) | 0.5 (0.25 mm, 0.36 A) |  2.2 (0.25 mm, 0.69 A) |
| Net-(D2-A)    | 0.8 (1.00 mm, 1.20 A) | 1.7 (1.00 mm, 1.70 A) | 2.5 (1.00 mm, 2.00 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| Net-(D4-C)    | 0.3 (1.00 mm, 0.80 A) | 1.5 (1.00 mm, 1.60 A) | 2.3 (1.00 mm, 1.90 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| Net-(D6-A)    | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| Net-(D8-K)    | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |
| Net-(F4-Pad1) | 0.1 (1.00 mm, 0.50 A) | 0.0 (1.00 mm, 0.30 A) | 0.1 (1.00 mm, 0.40 A) |  6.4 (1.00 mm, 3.00 A) | 2.8 (1.00 mm, 2.10 A) | 12.2 (1.00 mm, 4.00 A) |

Hottest via per net (single via, barrel screened as a 18 um conductor of equal area; current A / rise K):

| Net           |        M1 (1.2/0.8/0.5 A) |         M2 (1.7/1.6/0.3 A) |         M2-T (2/1.9/0.4 A) |                  3 A fault |                2.1 A fault |                   4 A fault |
| ------------- | ------------------------: | -------------------------: | -------------------------: | -------------------------: | -------------------------: | --------------------------: |
| +12V in       |  1.20 / 7 at (29.8, 19.9) |  1.70 / 15 at (29.8, 19.9) |  2.00 / 22 at (29.8, 19.9) |  3.00 / 55 at (29.8, 19.9) |  2.10 / 25 at (29.8, 19.9) |  4.00 / 106 at (29.8, 19.9) |
| +12V rail     | 1.20 / 7 at (151.3, 23.9) | 1.70 / 15 at (151.3, 23.9) | 2.00 / 22 at (151.3, 23.9) | 3.00 / 55 at (151.3, 23.9) | 2.10 / 25 at (151.3, 23.9) | 4.00 / 106 at (151.3, 23.9) |
| +5V PSU       |                         – |                          – |                          – |                          – |                          – |                           – |
| +5V in        |                         – |                          – |                          – |                          – |                          – |                           – |
| +5V rail      | 0.50 / 1 at (122.3, 16.4) |  0.30 / 0 at (122.3, 16.4) |  0.40 / 1 at (122.3, 16.4) | 3.00 / 55 at (144.5, 16.4) | 2.10 / 25 at (122.3, 16.4) | 4.00 / 106 at (122.3, 16.4) |
| -12V in       |  0.80 / 3 at (32.5, 22.4) |  1.60 / 13 at (32.5, 22.4) |  1.90 / 20 at (32.5, 22.4) |  3.00 / 55 at (32.5, 22.4) |  2.10 / 25 at (32.5, 22.4) |  4.00 / 106 at (32.5, 22.4) |
| -12V rail     |   0.80 / 3 at (24.8, 8.8) |   1.60 / 13 at (24.8, 8.8) |  1.90 / 20 at (33.9, 17.9) |  3.00 / 55 at (33.9, 17.9) |  2.10 / 25 at (33.9, 17.9) |  4.00 / 106 at (33.9, 17.9) |
| GND           |  0.05 / 0 at (40.6, 15.4) |   0.07 / 0 at (40.6, 15.4) |   0.08 / 0 at (40.6, 15.4) |   0.06 / 0 at (40.6, 15.4) |   0.04 / 0 at (40.6, 15.4) |    0.08 / 0 at (40.6, 15.4) |
| Net-(D2-A)    |                         – |                          – |                          – |                          – |                          – |                           – |
| Net-(D4-C)    |                         – |                          – |                          – |                          – |                          – |                           – |
| Net-(D6-A)    |                         – |                          – |                          – |                          – |                          – |                           – |
| Net-(D8-K)    |                         – |                          – |                          – |                          – |                          – |                           – |
| Net-(F4-Pad1) |                         – |                          – |                          – |                          – |                          – |                           – |

External +5 V delivered at 5.00 V input, 0.5 A, datasheet typical diode curves at 25 C, any PTC at R1max, copper, return as above:

| Input  | Nearest | Farthest | Equal shares |
| ------ | ------: | -------: | -----------: |
| screw  |  3.50 V |   3.45 V |       3.47 V |
| faston |  3.46 V |   3.42 V |       3.44 V |

#### Copper 1oz (31.5 um finished, 60 C)

Copper-only resistance, input terminal to header (rail path, mOhm), with GND return:

| Input  | Rail | Series nets | Nearest header | Farthest header | GND nearest–farthest | Chain-through rail / GND |
| ------ | ---- | ----------: | -------------- | --------------- | -------------------- | ------------------------ |
| screw  | +12V |        12.7 | J105 53.6      | J104 167.9      | 3.1–6.6              | 118.8 / 6.9              |
| screw  | -12V |         9.9 | J105 28.0      | J104 156.2      | 3.1–6.6              | 129.6 / 6.9              |
| screw  | +5V  |        24.1 | J101 24.6      | J104 170.6      | 3.1–6.6              | 134.6 / 6.9              |
| faston | +12V |       131.5 | J105 53.6      | J104 167.9      | 1.0–4.6              | 118.8 / 6.9              |
| faston | -12V |       139.5 | J105 28.0      | J104 156.2      | 1.0–4.6              | 129.6 / 6.9              |
| faston | +5V  |       158.7 | J101 24.6      | J104 170.6      | 1.0–4.6              | 134.6 / 6.9              |

Bus loss (mV) against the 200 mV rail+return allocation, worst header of each case, return as the sum of rail magnitudes (signed-balanced in brackets). Parts use datasheet maxima.

| Mode | Input  | Rail | Case            | Copper | Parts |  Return |       Total | Result |
| ---- | ------ | ---- | --------------- | -----: | ----: | ------: | ----------: | ------ |
| M1   | screw  | +12V | nearest (J105)  |     80 |  1220 |   8 (3) | 1307 (1302) | FAIL   |
| M1   | screw  | +12V | farthest (J104) |    217 |  1220 |  17 (6) | 1453 (1443) | FAIL   |
| M1   | screw  | +12V | equal (J104)    |    137 |  1220 |  11 (4) | 1368 (1361) | FAIL   |
| M1   | screw  | -12V | nearest (J105)  |     30 |  1228 |  8 (-3) | 1266 (1256) | FAIL   |
| M1   | screw  | -12V | farthest (J104) |    133 |  1228 | 17 (-6) | 1377 (1355) | FAIL   |
| M1   | screw  | -12V | equal (J104)    |     76 |  1228 | 11 (-4) | 1315 (1300) | FAIL   |
| M1   | screw  | +5V  | nearest (J101)  |     24 |  1865 |   8 (3) | 1898 (1892) | FAIL   |
| M1   | screw  | +5V  | farthest (J104) |     97 |  1865 |  17 (6) | 1979 (1968) | FAIL   |
| M1   | screw  | +5V  | equal (J104)    |     62 |  1865 |  11 (4) | 1938 (1931) | FAIL   |
| M1   | faston | +12V | nearest (J105)  |    222 |  1220 |  11 (4) | 1454 (1446) | FAIL   |
| M1   | faston | +12V | farthest (J104) |    359 |  1220 |   2 (1) | 1582 (1580) | FAIL   |
| M1   | faston | +12V | equal (J108)    |    279 |  1220 |   3 (1) | 1502 (1500) | FAIL   |
| M1   | faston | -12V | nearest (J105)  |    134 |  1228 | 11 (-4) | 1373 (1358) | FAIL   |
| M1   | faston | -12V | farthest (J104) |    237 |  1228 |  2 (-1) | 1467 (1464) | FAIL   |
| M1   | faston | -12V | equal (J104)    |    180 |  1228 |  2 (-1) | 1410 (1407) | FAIL   |
| M1   | faston | +5V  | nearest (J101)  |     92 |  1865 |  10 (4) | 1967 (1960) | FAIL   |
| M1   | faston | +5V  | farthest (J104) |    165 |  1865 |   2 (1) | 2032 (2031) | FAIL   |
| M1   | faston | +5V  | equal (J108)    |    129 |  1865 |   3 (1) | 1997 (1995) | FAIL   |
| M2   | screw  | +12V | nearest (J105)  |    113 |  1270 |  11 (1) | 1394 (1384) | FAIL   |
| M2   | screw  | +12V | farthest (J104) |    307 |  1270 |  24 (3) | 1601 (1580) | FAIL   |
| M2   | screw  | +12V | equal (J104)    |    194 |  1270 |  16 (2) | 1480 (1466) | FAIL   |
| M2   | screw  | -12V | nearest (J105)  |     61 |  1356 | 11 (-1) | 1428 (1415) | FAIL   |
| M2   | screw  | -12V | farthest (J104) |    266 |  1356 | 24 (-3) | 1646 (1619) | FAIL   |
| M2   | screw  | -12V | equal (J104)    |    153 |  1356 | 16 (-2) | 1525 (1507) | FAIL   |
| M2   | screw  | +5V  | nearest (J101)  |     15 |  1779 |  12 (1) | 1806 (1795) | FAIL   |
| M2   | screw  | +5V  | farthest (J104) |     58 |  1779 |  24 (3) | 1861 (1840) | FAIL   |
| M2   | screw  | +5V  | equal (J104)    |     37 |  1779 |  16 (2) | 1832 (1818) | FAIL   |
| M2   | faston | +12V | nearest (J105)  |    315 |  1270 |  16 (2) | 1601 (1587) | FAIL   |
| M2   | faston | +12V | farthest (J104) |    509 |  1270 |   4 (0) | 1783 (1780) | FAIL   |
| M2   | faston | +12V | equal (J108)    |    395 |  1270 |   5 (0) | 1670 (1666) | FAIL   |
| M2   | faston | -12V | nearest (J105)  |    268 |  1356 | 16 (-2) | 1640 (1622) | FAIL   |
| M2   | faston | -12V | farthest (J104) |    473 |  1356 |  4 (-0) | 1833 (1829) | FAIL   |
| M2   | faston | -12V | equal (J104)    |    360 |  1356 |  3 (-0) | 1719 (1716) | FAIL   |
| M2   | faston | +5V  | nearest (J101)  |     55 |  1779 |  15 (2) | 1849 (1836) | FAIL   |
| M2   | faston | +5V  | farthest (J104) |     99 |  1779 |   4 (0) | 1881 (1878) | FAIL   |
| M2   | faston | +5V  | equal (J108)    |     78 |  1779 |   5 (1) | 1861 (1857) | FAIL   |
| M2-T | screw  | +12V | nearest (J105)  |    133 |  1300 |  13 (2) | 1446 (1434) | FAIL   |
| M2-T | screw  | +12V | farthest (J104) |    361 |  1300 |  28 (3) | 1690 (1665) | FAIL   |
| M2-T | screw  | +12V | equal (J104)    |    228 |  1300 |  19 (2) | 1547 (1531) | FAIL   |
| M2-T | screw  | -12V | nearest (J105)  |     72 |  1404 | 13 (-2) | 1489 (1475) | FAIL   |
| M2-T | screw  | -12V | farthest (J104) |    316 |  1404 | 28 (-3) | 1748 (1716) | FAIL   |
| M2-T | screw  | -12V | equal (J104)    |    181 |  1404 | 19 (-2) | 1604 (1583) | FAIL   |
| M2-T | screw  | +5V  | nearest (J101)  |     19 |  1822 |  14 (2) | 1856 (1843) | FAIL   |
| M2-T | screw  | +5V  | farthest (J104) |     78 |  1822 |  28 (3) | 1928 (1903) | FAIL   |
| M2-T | screw  | +5V  | equal (J104)    |     50 |  1822 |  19 (2) | 1891 (1874) | FAIL   |
| M2-T | faston | +12V | nearest (J105)  |    370 |  1300 |  20 (2) | 1690 (1673) | FAIL   |
| M2-T | faston | +12V | farthest (J104) |    599 |  1300 |   4 (0) | 1903 (1899) | FAIL   |
| M2-T | faston | +12V | equal (J108)    |    465 |  1300 |   5 (0) | 1770 (1766) | FAIL   |
| M2-T | faston | -12V | nearest (J105)  |    318 |  1404 | 20 (-2) | 1742 (1720) | FAIL   |
| M2-T | faston | -12V | farthest (J104) |    562 |  1404 |  4 (-0) | 1970 (1965) | FAIL   |
| M2-T | faston | -12V | equal (J104)    |    428 |  1404 |  3 (-0) | 1835 (1831) | FAIL   |
| M2-T | faston | +5V  | nearest (J101)  |     73 |  1822 |  18 (2) | 1913 (1897) | FAIL   |
| M2-T | faston | +5V  | farthest (J104) |    132 |  1822 |   4 (0) | 1958 (1954) | FAIL   |
| M2-T | faston | +5V  | equal (J108)    |    103 |  1822 |   5 (1) | 1931 (1926) | FAIL   |

Worst copper element per net (IPC-2221 external screen, rise in K at the element with the highest rise; all claimed current at the nearest or farthest header, both input types; faults are one rail at a time with its return):

| Net           |    M1 (1.2/0.8/0.5 A) |    M2 (1.7/1.6/0.3 A) |     M2-T (2/1.9/0.4 A) |              3 A fault |            2.1 A fault |              4 A fault |
| ------------- | --------------------: | --------------------: | ---------------------: | ---------------------: | ---------------------: | ---------------------: |
| +12V in       | 2.5 (1.00 mm, 1.20 A) | 5.5 (1.00 mm, 1.70 A) |  7.9 (1.00 mm, 2.00 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| +12V rail     | 4.5 (0.70 mm, 1.20 A) | 9.9 (0.70 mm, 1.70 A) | 14.3 (0.70 mm, 2.00 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| +5V PSU       | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| +5V in        | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| +5V rail      | 0.6 (0.70 mm, 0.50 A) | 0.2 (0.70 mm, 0.30 A) |  0.4 (0.70 mm, 0.40 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| -12V in       | 1.0 (1.00 mm, 0.80 A) | 4.8 (1.00 mm, 1.60 A) |  7.1 (1.00 mm, 1.90 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| -12V rail     | 1.8 (0.70 mm, 0.80 A) | 8.6 (0.70 mm, 1.60 A) | 12.7 (0.70 mm, 1.90 A) | 35.8 (0.70 mm, 3.00 A) | 15.9 (0.70 mm, 2.10 A) | 68.9 (0.70 mm, 4.00 A) |
| GND           | 2.3 (0.25 mm, 0.42 A) | 5.2 (0.25 mm, 0.61 A) |  7.8 (0.25 mm, 0.73 A) |  3.6 (0.25 mm, 0.52 A) |  1.6 (0.25 mm, 0.36 A) |  6.9 (0.25 mm, 0.69 A) |
| Net-(D2-A)    | 2.5 (1.00 mm, 1.20 A) | 5.5 (1.00 mm, 1.70 A) |  7.9 (1.00 mm, 2.00 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| Net-(D4-C)    | 1.0 (1.00 mm, 0.80 A) | 4.8 (1.00 mm, 1.60 A) |  7.1 (1.00 mm, 1.90 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| Net-(D6-A)    | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| Net-(D8-K)    | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |
| Net-(F4-Pad1) | 0.3 (1.00 mm, 0.50 A) | 0.1 (1.00 mm, 0.30 A) |  0.2 (1.00 mm, 0.40 A) | 19.9 (1.00 mm, 3.00 A) |  8.9 (1.00 mm, 2.10 A) | 38.3 (1.00 mm, 4.00 A) |

Hottest via per net (single via, barrel screened as a 18 um conductor of equal area; current A / rise K):

| Net           |        M1 (1.2/0.8/0.5 A) |        M2 (1.7/1.6/0.3 A) |         M2-T (2/1.9/0.4 A) |                  3 A fault |                2.1 A fault |                   4 A fault |
| ------------- | ------------------------: | ------------------------: | -------------------------: | -------------------------: | -------------------------: | --------------------------: |
| +12V in       |  1.20 / 7 at (29.8, 19.9) | 1.70 / 15 at (29.8, 19.9) |  2.00 / 22 at (29.8, 19.9) |  3.00 / 55 at (29.8, 19.9) |  2.10 / 25 at (29.8, 19.9) |  4.00 / 106 at (29.8, 19.9) |
| +12V rail     | 1.20 / 7 at (146.5, 17.4) | 1.70 / 15 at (38.5, 17.4) | 2.00 / 22 at (146.5, 17.4) | 3.00 / 55 at (146.5, 17.4) |  2.10 / 25 at (72.5, 17.4) | 4.00 / 106 at (146.5, 17.4) |
| +5V PSU       |                         – |                         – |                          – |                          – |                          – |                           – |
| +5V in        |                         – |                         – |                          – |                          – |                          – |                           – |
| +5V rail      | 0.50 / 1 at (144.5, 16.4) | 0.30 / 0 at (144.5, 16.4) |  0.40 / 1 at (122.3, 16.4) | 3.00 / 55 at (122.3, 16.4) | 2.10 / 25 at (144.5, 16.4) | 4.00 / 106 at (144.5, 16.4) |
| -12V in       |  0.80 / 3 at (32.5, 22.4) | 1.60 / 13 at (32.5, 22.4) |  1.90 / 20 at (32.5, 22.4) |  3.00 / 55 at (32.5, 22.4) |  2.10 / 25 at (32.5, 22.4) |  4.00 / 106 at (32.5, 22.4) |
| -12V rail     |  0.80 / 3 at (33.9, 17.9) | 1.60 / 13 at (33.9, 17.9) |  1.90 / 20 at (33.9, 17.9) |   3.00 / 55 at (24.8, 8.8) |  2.10 / 25 at (33.9, 17.9) |  4.00 / 106 at (33.9, 17.9) |
| GND           |  0.06 / 0 at (40.6, 15.4) |  0.09 / 0 at (40.6, 15.4) |   0.11 / 0 at (40.6, 15.4) |   0.07 / 0 at (40.6, 15.4) |   0.05 / 0 at (40.6, 15.4) |    0.10 / 0 at (40.6, 15.4) |
| Net-(D2-A)    |                         – |                         – |                          – |                          – |                          – |                           – |
| Net-(D4-C)    |                         – |                         – |                          – |                          – |                          – |                           – |
| Net-(D6-A)    |                         – |                         – |                          – |                          – |                          – |                           – |
| Net-(D8-K)    |                         – |                         – |                          – |                          – |                          – |                           – |
| Net-(F4-Pad1) |                         – |                         – |                          – |                          – |                          – |                           – |

External +5 V delivered at 5.00 V input, 0.5 A, datasheet typical diode curves at 25 C, any PTC at R1max, copper, return as above:

| Input  | Nearest | Farthest | Equal shares |
| ------ | ------: | -------: | -----------: |
| screw  |  3.48 V |   3.40 V |       3.44 V |
| faston |  3.41 V |   3.35 V |       3.38 V |

#### PTC hold screen (claimed current ≤ 0.8 × Ihold)

| Rail | Ref | Part             | Mode | Current | Limit 40 C | Limit 50 C | Result |
| ---- | --- | ---------------- | ---- | ------: | ---------: | ---------: | ------ |
| +12V | F1  | BSMD1812-200-30V | M1   |    1.20 |       1.44 |       1.33 | pass   |
| +12V | F1  | BSMD1812-200-30V | M2   |    1.70 |       1.44 |       1.33 | FAIL   |
| -12V | F2  | BSMD1812-150-33V | M1   |    0.80 |       0.98 |       0.87 | pass   |
| -12V | F2  | BSMD1812-150-33V | M2   |    1.60 |       0.98 |       0.87 | FAIL   |
| +5V  | F3  | BSMD1812-150-33V | M1   |    0.50 |       0.98 |       0.87 | pass   |
| +5V  | F3  | BSMD1812-150-33V | M2   |    0.30 |       0.98 |       0.87 | pass   |
| +5V  | F4  | BSMD1812-110-33V | M1   |    0.50 |       0.74 |       0.66 | pass   |
| +5V  | F4  | BSMD1812-110-33V | M2   |    0.30 |       0.74 |       0.66 | pass   |

#### Series semiconductor screen

| Rail | Ref | Part     | Mode | Ambient | Current | R or rating |   Power | Tj / result                                        |
| ---- | --- | -------- | ---- | ------: | ------: | ----------- | ------: | -------------------------------------------------- |
| +12V | D2  | SM4007PL | M1   |       – |    1.20 | 1.0 A rated | 1320 mW | OVER RATING, Tj ≈ 278 C at 40 C (datasheet RθJA)   |
| +12V | D2  | SM4007PL | M2   |       – |    1.70 | 1.0 A rated | 1870 mW | OVER RATING, Tj ≈ 377 C at 40 C (datasheet RθJA)   |
| +12V | D2  | SM4007PL | M2-T |       – |    2.00 | 1.0 A rated | 2200 mW | OVER RATING, Tj ≈ 436 C at 40 C (datasheet RθJA)   |
| -12V | D4  | SM4007PL | M1   |       – |    0.80 | 1.0 A rated |  880 mW | within rating, Tj ≈ 198 C at 40 C (datasheet RθJA) |
| -12V | D4  | SM4007PL | M2   |       – |    1.60 | 1.0 A rated | 1760 mW | OVER RATING, Tj ≈ 357 C at 40 C (datasheet RθJA)   |
| -12V | D4  | SM4007PL | M2-T |       – |    1.90 | 1.0 A rated | 2090 mW | OVER RATING, Tj ≈ 416 C at 40 C (datasheet RθJA)   |
| +5V  | D6  | SM4007PL | M1   |       – |    0.50 | 1.0 A rated |  550 mW | within rating, Tj ≈ 139 C at 40 C (datasheet RθJA) |
| +5V  | D6  | SM4007PL | M2   |       – |    0.30 | 1.0 A rated |  330 mW | within rating, Tj ≈ 99 C at 40 C (datasheet RθJA)  |
| +5V  | D6  | SM4007PL | M2-T |       – |    0.40 | 1.0 A rated |  440 mW | within rating, Tj ≈ 119 C at 40 C (datasheet RθJA) |
| +5V  | D8  | SS14     | M1   |       – |    0.50 | 1.0 A rated |  275 mW | within rating                                      |
| +5V  | D8  | SS14     | M2   |       – |    0.30 | 1.0 A rated |  165 mW | within rating                                      |
| +5V  | D8  | SS14     | M2-T |       – |    0.40 | 1.0 A rated |  220 mW | within rating                                      |

#### External +5 V at 5.00 V / 0.5 A, datasheet typical curves

- typ25: D6 0.900 V, D8 0.369 V; 3.73 V after the diodes, before resistive losses.
- typ100: D6 0.830 V, D8 0.369 V; 3.80 V after the diodes, before resistive losses.
- Resistive parts at R1max/shunt: 215 mV more, plus copper.

#### End-to-end screen, information only (2 oz, screw input, M1)

| Rail | Source min | Harness |     Bus | Ribbon (equal shares) | Load end | Module min (assumed) |   Margin |
| ---- | ---------: | ------: | ------: | --------------------: | -------: | -------------------: | -------: |
| +12V |      11.53 |   44 mV | 1348 mV |                 11 mV |    10.13 |                11.40 | -1272 mV |
| -12V |      11.74 |   39 mV | 1306 mV |                  9 mV |    10.39 |                11.40 | -1013 mV |
| +5V  |       4.81 |   35 mV | 1930 mV |                  7 mV |     2.84 |                 4.75 | -1912 mV |

</details>
