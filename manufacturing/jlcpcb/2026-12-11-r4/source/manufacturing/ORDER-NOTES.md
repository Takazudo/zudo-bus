# Prototype order package r4 — review before checkout

This package captures the December 2026 revision (r4) of zudo-bus for the regulated zudo-pd outputs. Each rail now runs input terminal → reverse-polarity MOSFET → protected rail, with the TVS and 10 µF capacitor after the MOSFET. Overcurrent protection is the zudo-pd source (PD15 PTCs, PD20 latched trip); the bus has no fuse of its own. The 1 A series rectifiers, the D6+D8 external +5 V diodes, the local AMS1117 +5 V mode and its JP1 selector are removed. It is an untested prototype, not a qualified production design. **No r4 order has been placed.** The order disposition in the repository is a recommendation; purchasing is the owner's decision.

**Hold checkout.** Review the component and supplier assessment in `source/manufacturing/r4-review.md`. Confirm panel handling for the 39 mm board width, guaranteed copper and barrel plating, C305825 FASTON orientation and process, and actual placement matches. The 70 µm nominal stack uses a 63 µm calculation allowance. See `checks/power-budget.json` for every header.

## Upload the three PCB files separately

1. Upload `pcb/zudo-bus-gerbers.zip` for PCB fabrication. Do not upload the outer handoff ZIP as Gerbers.
2. For assembly, upload `pcb/bom.csv` and `pcb/cpl.csv`.
3. Request all 49 fitted components (35 SMD and 14 through-hole) across 17 purchasing lines. `pcb/through-hole-review.csv` lists the through-hole parts. Four test pads (TP1, TP2, TP3, TP6) and ten mounting holes are fabricated features, excluded from both BOM and CPL.
4. Review every part match, stock, position, rotation, pin 1 and polarity in JLCPCB's viewer. Do not accept substitutions or drop unmatched parts. No vendor rotation correction is recorded for r4; every row carries its native KiCad rotation. The September U1 correction does not apply because U1 no longer exists.

Check these new placements first in the preview:

- Q1–Q3 (SOIC-8, native 180°): pin 1 is at the lower-right corner in the top view, on the side facing the IDC headers. Pins 1–3 are the source (protected rail), pin 4 is the gate and pins 5–8 are the drain (raw input, facing the input terminals).
- D9 (SOD-323, native 0°): cathode (pin 1) on the left, toward R5.
- D1, D3 and D5 are bidirectional TVS diodes; their orientation is electrically free.
- LED1–LED3 polarity as in the earlier packages: LED1 cathode on −12 V, LED2 pin 1 (anode) on +12 V, LED3 anode on +5 V.

The board is **two copper layers, 203 × 39 mm, 1.6 mm thick**. Order **2 oz (70 µm) finished outer copper**: the voltage-drop and copper-rise budget in `source/doc/src/content/docs/overview/power-budget.md` assumes it. The two right-edge open slots must remain. All components mount on the top side. Use the same origin for all uploads; CPL Y is already Cartesian Y-up and must not be negated again.

Quantity, soldermask colour, surface finish, panelization and shipping are owner choices. Do not infer a tested load rating from the copper weight.

## Resolve these items with the assembler

- J101–J108: DEALON DW254P-2X8-L0, C4749189. Confirm the solder process against the drawing's **220 °C, 4 seconds maximum** specification. Pin pairs 1–2 are −12 V; check key orientation and the red-stripe end with an actual cable.
- P1/P2 and P3–P6: confirm through-hole assembly scope and orientation. P1/P2 holes stay 1.30 mm against the drawing's 1.20 mm recommendation; obtain acceptance.
- D5 now uses an SOD-123 land. The r3 draft's F1–F3 PTCs were removed before release; 2 mm bridging tracks replace their lands.
- Stock, price and part-specific assembly availability are not verified by this offline export.

## Check the mounting hardware

The r4 routing clears the 4.04 mm washer envelope on both faces in `source/scripts/check-mechanical.py`. The nearest covered tracks at H2, H3 and H5 are 4.13 mm from centre, at H6, H8 and H9 4.11 mm, and at H7 4.24 mm. The smallest margin is only about 0.07 mm. Use insulating washers and check the actual fasteners, tolerances and alignment.

## Supported configurations are limited

- Supported for prototype testing: PD15 (P15 + Board B) on P1/P2 or on the FASTON tabs, with native external +5 V, at the claimed currents in the power budget.
- At low regulator limits, harness and board loss can put the module outside its allowed range. Verify at the loaded connector.
- Screened only: PD20 (Board P r3 + B20) on the P1/P2 screw input, continuous and 20 ms. OSC-specific sequencing is not claimed.
- Daisy-chaining is unsupported. The downstream board would add loss and lacks independent overcurrent protection.
- Not supported: PD20 on the FASTON input (±12 V exceeds the 0.20 V drop allocation at the far headers), 1 oz copper, sources without their own overcurrent protection, the retired local +5 V mode, hot-plugging the bus input, an open GND conductor, two sources feeding one bus, and PD20 with total module capacitance above 180 µF per rail.

## Order the cover separately from JLC3DP

Upload **`jlc3dp/faston-cover-v2.stl`**, one piece per covered board, at 100% scale in millimetres. Expected bounds: **24.5 × 34.2 × 15.0 mm**. Select SLA resin, not FDM. Exact resin grade and colour remain order choices; ask the service to review the 1.2 mm rails/lips and preserve their mating surfaces during support removal. Do not add paint to the channels.

The hollow cover slides onto the PCB from its short edge using integral rails. It has no screws, separate plate, internal dividers or latch. The nominal PCB channel is 2.2 mm for a 1.6 mm PCB. The 1.2 mm guide webs fit the 2 mm slots with 0.4 mm side clearance. These are design allowances, not guaranteed resin tolerances. Print and test one prototype first. The cover design is unchanged from r2; its fit checks were re-run against the r4 board.

The inward throat and underside are open. The cover can slide off freely and does not protect underside solder tails or provide a certified electrical barrier. Install or remove only with power disconnected.

## Passing file checks is not hardware qualification

Follow `source/doc/src/content/docs/overview/bench-acceptance.md` before connecting modules. It lists the individual connector test matrix for continuity, isolation, backfeed, load steps, startup and shutdown, thermal rise and controlled faults. Every physical and supplier check is pending. This package supports prototype fabrication only; production qualification needs the bench evidence first.

Start with a current-limited supply and no valuable modules. Cables, screws, washers and standoffs are not supplied by this BOM.

## Provenance and format references

The release contains source snapshots, raw KiCad exports, ERC/DRC reports, independently parsed Gerber previews and file hashes. The working schematic and PCB are not modified by exporting; zones are refilled only in the snapshot. PCB 3D model files are omitted from the source snapshot because fabrication does not require them.

Formats follow JLCPCB's [KiCad 10 BOM/CPL guide](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) and [Gerber/drill guide](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-7), as checked for the September packages. JLCPCB describes [mixed SMT/through-hole assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), but the exact quoted service and each connector's solder profile still require confirmation.
