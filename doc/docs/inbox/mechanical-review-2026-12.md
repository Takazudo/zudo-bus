---
sidebar_position: 4
---

# Mechanical and Land-Pattern Review (December 2026)

Review of the board at `9107a8a` (identical geometry to both September 2026 packages) for M3 fixing clearance, retained land patterns and silkscreen. This page records findings only; the schematic, PCB and footprints were not changed here. The board remains untested, and every physical item below stays pending until a prototype is inspected.

Tooling: KiCad 10.0.8 (`pcbnew` from `/usr/bin/python3`), `kicad-cli` 10.0.8.

## Two fixings touch exposed copper: H1/D8 and H4/D2

`scripts/check-mechanical.py` checks all ten H1–H10 fixings on both faces. It exits 1 on the current board.

```sh
/usr/bin/python3 scripts/check-mechanical.py zudo-bus.kicad_pcb            # exit 1
/usr/bin/python3 scripts/check-mechanical.py BOARD --json out.json           # machine-readable
/usr/bin/python3 scripts/check-mechanical.py BOARD --strict-covered          # covered non-GND copper also fails
```

| Hole | Face  | Item                            | Distance from hole centre | Envelopes intruded               |
| ---- | ----- | ------------------------------- | ------------------------- | -------------------------------- |
| H1   | front | D8 pad 2 (`+5V PSU`) and body   | 2.84 mm                   | screw head, hex standoff, washer |
| H4   | front | D2 pad 1 (`+12V rail`) and body | 3.40 mm                   | hex standoff, washer             |

A metal screw head or standoff at H1 sits on D8's anode pad (the external +5 V input after D6). At H4, a standoff or washer reaches D2's +12 V pad. To clear the 4.04 mm washer radius, D8 pad 2 must move about 1.25 mm in +x, or D8 must be removed with the redesigned +5 V path. D2 needs about 0.65 mm. The checker passes a test copy with D8 moved +2.0 mm in x and D2 moved +1.0 mm in y. It still fails a copy with C105 placed 3 mm from H9.

### Envelope values and sources

The repository does not specify any fixing hardware, so the checker uses generic M3 envelopes. Each envelope's keep-out radius is half its diameter plus positional tolerance.

| Envelope     | Diameter | Tolerance | Keep-out radius | Source                                                                                                                |
| ------------ | -------- | --------- | --------------- | --------------------------------------------------------------------------------------------------------------------- |
| Screw head   | 6.00 mm  | 0.288 mm  | 3.29 mm         | Assumption covering ISO 7380-1 button head (5.7 mm max), ISO 7045 pan head (5.6 mm) and ISO 4762 socket head (5.5 mm) |
| Hex standoff | 6.35 mm  | 0.288 mm  | 3.46 mm         | 5.5 mm across flats (Würth 970100321), measured across corners, any rotation                                          |
| Plain washer | 7.00 mm  | 0.541 mm  | 4.04 mm         | ISO 7089 M3: outside diameter 7.00 mm, bore 3.38 mm max                                                               |

The tolerance is the sum of three terms:

- Hole position ±0.075 mm, from JLCPCB capabilities.
- Screw float of (3.30 − 2.874)/2 mm. The 2.874 mm is the M3 6g minimum major diameter. The 3.30 mm assumes +0.10 mm on the 3.20 mm NPTH, because JLCPCB lists no tolerance for round non-plated holes.
- For the washer only, bore float of (3.38 − 2.874)/2 mm.

Washers and standoffs are checked on both faces, because neither the enclosure nor the cover defines which face carries them.

### Covered copper sits under every fixing

These are warnings because solder mask is the only insulation. Mask is not rated insulation under a clamped metal fixing.

- **Back GND zone at 1.85 mm on all ten holes.** The pour stops 0.25 mm outside the 3.2 mm drill. A metal standoff on the back clamps onto mask over GND. That is acceptable only if the chassis is meant to be bonded to GND, or if insulating washers are used. Either enlarge the zone keep-out to 4.1 mm or use a deliberate plated GND pad. This is a design decision.
- **H1 front:** `+5V PSU` track at 2.79 mm and `+5V in` track at 3.00 mm, both inside the screw-head radius.
- **H4 front and back:** `+12V rail` tracks at 3.04–3.25 mm and a `+12V rail` via at 3.31 mm.
- **Washer radius only:** `-12V in`, `CV rail`, `GATE rail` and `+5V rail` trunks at 3.55–3.97 mm on H2, H3, H5, H6, H7, H8 and H9.

Component bodies, including the FASTON tabs at H7 and H10 (4.19–4.52 mm), are clear of every envelope. The checker also reports where the KiCad courtyard check is blind.

### Courtyard DRC could not catch the D8 overlap

43 of 66 footprints have no courtyard, including every passive, diode, PTC, P1–P6 and JP1. The project sets `missing_courtyard` to `ignore`. H1's 7.0 mm courtyard therefore had nothing to collide with. The same 43 footprints (and TP1–TP6) have only a pin-1 dot on Fab, so the checker bounds their bodies by their pads. Recommended CAD follow-up for the manager:

- Add courtyards to the project footprints and set `missing_courtyard` to `error`.
- Alternatively, give each H footprint a rule-area keep-out of 4.1 mm radius on both copper layers and for footprints.

## Land patterns: F1812 and SOD-123 lands deviate; SS14 and DEALON match

Dimensions are measured from the board footprints and compared with the PDFs in `components/sources/`. "Along" is the component axis.

| Parts                                     | Board land (along × across, centre spacing, inner gap) | Manufacturer recommendation                                                      | Verdict                                                                                                                                                                                                                                                                                                 |
| ----------------------------------------- | ------------------------------------------------------ | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F1–F4 BSMD1812 (C883150 PDF p.7–8)        | 1.41 × 3.50 mm, 3.70 mm, gap 2.29 mm, outer 5.11 mm    | 1.78 × 3.15 mm, gap 3.45 mm, outer 7.01 mm; body 4.37–4.73 mm, terminal ≥0.30 mm | **Deviates.** Lands sit under the body and extend only 0.19–0.37 mm past it. The recommended layout places 1.78 mm lands mostly outside the body. Replace with the drawing's layout, or get JLCPCB assembly acceptance. This applies to all three ratings (110/150/200), which share one drawing.       |
| D2, D4, D6 SM4007PL (C64898 p.3)          | 1.00 × 1.20 mm, 3.30 mm, gap 2.30 mm, outer 4.30 mm    | 1.20 × 1.20 mm, 3.20 mm, gap 2.00 mm, outer 4.40 mm                              | Minor deviation: lands 0.2 mm short with a 0.3 mm wider gap. Moot if workstream B replaces these diodes.                                                                                                                                                                                                |
| D5 SMF5.0CA (C908214 p.4)                 | 1.20 × 1.40 mm, 3.40 mm, gap 2.20 mm, outer 4.60 mm    | SOD-123 (not SOD-123FL): 1.00 × 1.10 mm, gap 2.00 mm, outer 4.00 mm              | **Deviates.** The footprint is named SOD-123FL, but FUXINSEMI ships this part in SOD-123. Lands are 0.3 mm longer per side. Check solder-joint acceptance or use a SOD-123 land.                                                                                                                        |
| D1, D3 SMF12CA (C353317 p.4)              | same footprint as D5                                   | SOD-123FL: 1.20 × 1.20 mm, gap 2.00 mm, outer 4.40 mm                            | Minor: 0.2 mm larger gap and 0.2 mm wider lands.                                                                                                                                                                                                                                                        |
| D7, D8 SS14 (C2480 p.3)                   | 1.52 × 1.68 mm, 3.92 mm, gap 2.40 mm                   | 1.52 × 1.68 mm, 3.93 mm, gap 2.41 mm                                             | Matches. D8 fails on placement only (see above).                                                                                                                                                                                                                                                        |
| P1, P2 WJ500V-5.08-2P (C8465)             | 2.00 mm round pad, 1.30 mm drill, 5.08 mm pitch        | 1.20 ±0.05 mm hole, 5.08 mm pitch; pin 0.90 × 0.80 mm                            | Pitch matches (the `P5.00` footprint name is cosmetic). Keep the 1.30 mm drill. The pin diagonal is about 1.20 mm nominal and up to 1.27 mm at tolerance. A 1.20 mm drill finishes as small as 1.12 mm under JLCPCB's −0.08 mm PTH tolerance, so it may not fit. Terminal solder limit: 250 °C for 5 s. |
| JP1 C49257 header                         | 1.57 × 1.80 / 1.80 mm pads, 1.20 mm drill              | 1.0 mm hole; 0.64 mm square pin                                                  | Larger drill (0.905 mm pin diagonal) eases fit; check hole fill. Solder limit 220 °C, 10 s.                                                                                                                                                                                                             |
| J101–J108 DEALON DW254P-2X8-L0 (C4749189) | 1.80 mm round pads, 1.02 mm drill, 2.54 × 2.54 mm grid | φ1.02 mm holes, 2.54 mm grid, 0.64 mm square pins                                | Drill matches. Fit is tight: JLCPCB finishes a 1.02 mm drill at 0.94 mm minimum, which leaves 0.035 mm over the 0.905 mm pin diagonal. The drawing gives no pin tolerance.                                                                                                                              |
| P3–P6 FASTON (C305825)                    | 1.40 mm drill                                          | 1.40 ±0.05 mm                                                                    | Matches.                                                                                                                                                                                                                                                                                                |

### DEALON connector key, stripe and solder limit

DW254P-2X8-L0 is a right-angle shrouded header. Its title is "简牛2.54 nP 90度". The drawing gives:

- 16-pin body: A 27.94 mm, B 17.78 mm, C 25.64 mm.
- Body depth 9.0 mm and overall height 13.5 mm.
- A 4.5 mm key opening in the long wall.
- A moulded triangle at pin 1.
- Gold-flash brass contacts rated 3 A each.

What the board shows:

- **Pin 1 and stripe end.** The silkscreen triangle on all eight headers sits at pad 1. Pad 1 is `-12V rail` (pins 1–2), so the red stripe belongs at the triangle end.
- **Row numbering is pending.** The drawing does not number the two tail rows, so it cannot confirm which physical row is odd. Before soldering a whole board, put one purchased header on the board and check, against the drawing, that the moulded triangle lands at pad 1. Then check that the red-stripe conductor of a keyed cable has continuity to the `-12V` net.
- **Solder limit pending.** The drawing allows 220 °C for 4 s maximum. That is below normal lead-free wave or selective soldering, typically 250–265 °C. JLCPCB must confirm its THT process for C4749189 before the order. A catalogue listing does not approve the profile.

## Silkscreen: legends are wrong, overlapping and undersized

Renders are 1:1 (96 dpi) and 10–20 px/mm plots from `kicad-cli pcb export svg`. They are attached to the review thread, not committed. Limits from JLCPCB capabilities: line width at least 0.15 mm and text height at least 1.0 mm.

| Legend                                                                | Problem                                                                                                                                                                                      |
| --------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| "USE +5V IN DIRECT" (JP1 2–3)                                         | Not direct. The path is P2 → D6 → `+5V PSU` → D8 → JP1.3, two series diodes (about 3.69 V at 0.5 A in the baseline estimate). Rename it to match the redesigned path, for example "EXT +5V". |
| "+5V Rail" beside TP5                                                 | TP5 is `Net-(F4-Pad1)`, the selector common before F4. It is not the protected `+5V rail`. Relabel it, for example "+5V pre-F4", and add a test point on `+5V rail` after F4.                |
| TP3 "+5V IN"                                                          | TP3 is `+5V PSU`, after reverse-polarity diode D6 and not at the terminal. The label should say so.                                                                                          |
| J101, F4, TP5 and "+5V Rail" around (31–35, 26–27) mm                 | Four legends overlap into an unreadable cluster.                                                                                                                                             |
| R1 reference                                                          | Printed at (14.5, 13.5) beside D2. R1 is at (27.5, 8.25), so it reads as a label for D2.                                                                                                     |
| D2 reference                                                          | Printed below D2, between D2 and D1, so it is ambiguous.                                                                                                                                     |
| "USE LDO FOR +5V"                                                     | Rotated 180°, upside down relative to every other legend.                                                                                                                                    |
| All 12 board legends (TP rail names, JP1 modes, "+5V IN", "+5V Rail") | 0.7 mm high with a 0.10 mm stroke, both below JLCPCB's minimums. They will print broken or blurred. Use at least 1.0 mm height and 0.15 mm stroke.                                           |
| TP6 reference                                                         | 0.125 mm stroke, below 0.15 mm.                                                                                                                                                              |
| J105–J108 references                                                  | About 3 mm from H6–H9 centres, partly under a 7 mm washer.                                                                                                                                   |
| "zudo-bus-v2" board legend                                            | Must change with the new revision.                                                                                                                                                           |

These legends are correct: the edge legends "-12V | GND | +12V | +5V" (front) and the mirrored back legend match P1.2, P1.1, P2.2 and P2.1. The JP1 mode legends sit at the correct ends (pins 1–2 select the LDO and pins 2–3 select external +5 V).

## Remaining risks

- Envelope sizes are assumptions until fixing hardware and an enclosure are chosen. Re-run the checker with the selected parts.
- The body check uses the pad hull for the 43 footprints that lack Fab bodies, so body overhang beyond the pads (for example the SMA body width) is not counted.
- The checker reads copper and mask from the board, not from Gerbers. Compare the generated Gerbers separately.
- Fit of a purchased DEALON header and keyed cable, terminal and FASTON drill fit, and the solder process are still physical checks.
