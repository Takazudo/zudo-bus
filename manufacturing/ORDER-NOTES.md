# Prototype order package r5 — review before checkout

This package captures the wide December 2026 revision (r5) of zudo-bus for the regulated zudo-pd outputs. It has twelve headers and the same screw terminals at both ends. The FASTON tabs, their resin cover and the edge slots of r2–r4 are gone. Each rail runs input terminal → reverse-polarity MOSFET → protected rail, with the TVS and 10 µF capacitor after the MOSFET. Overcurrent protection is the zudo-pd source (PD15 PTCs, PD20 latched trip); the bus has no fuse of its own. Only external regulated +5 V is supported. It is an untested prototype, not a qualified production design. **No r5 order has been placed.** The order disposition in the repository is a recommendation; purchasing is the owner's decision.

**Hold checkout.** Review the component and supplier assessment in `source/manufacturing/r5-review.md`. Confirm panel handling for the 220 × 42 mm board, guaranteed copper and barrel plating, stock of twelve C4749189 headers per board, and actual placement matches. The 70 µm nominal stack uses a 63 µm calculation allowance. See `checks/power-budget.json` for every header.

## Upload the three PCB files separately

1. Upload `pcb/zudo-bus-gerbers.zip` for PCB fabrication. Do not upload the outer handoff ZIP as Gerbers.
2. For assembly, upload `pcb/bom.csv` and `pcb/cpl.csv`.
3. Request all 59 fitted components (43 SMD and 16 through-hole) across 16 purchasing lines. `pcb/through-hole-review.csv` lists the through-hole parts. Four test pads (TP1, TP2, TP3, TP6) and twelve mounting holes are fabricated features, excluded from both BOM and CPL.
4. Review every part match, stock, position, rotation, pin 1 and polarity in JLCPCB's viewer. Do not accept substitutions or drop unmatched parts. No vendor rotation correction is recorded for r5; every row carries its native KiCad rotation. The September U1 correction does not apply because U1 no longer exists.

Check these new placements first in the preview:

- Q1 and Q3 (SOIC-8, native 270°): pin 1 is at the upper-right corner in the top view. Pins 1–4 face the board centre and the drain pins 5–8 face the bottom edge.
- Q2 (SOIC-8, native 90°): pin 1 is at the lower-left corner. Pins 1–4 face the board centre and the drain pins 5–8 face the top edge.
- On all three, pins 1–3 are the source (protected rail) and pin 4 is the gate.
- D9 (SOD-323, native 0°): cathode (pin 1) on the left.
- P1 and P7 wire entries face the top edge; P2 and P8 wire entries face the bottom edge.
- D1, D3 and D5 are bidirectional TVS diodes; their orientation is electrically free.
- LED1–LED3 polarity as in the earlier packages: LED1 cathode on −12 V, LED2 pin 1 (anode) on +12 V, LED3 anode on +5 V.

The board is **two copper layers, 220 × 42 mm, 1.6 mm thick**. Order **2 oz (70 µm) finished outer copper**: the voltage-drop and copper-rise budget in `source/doc/src/content/docs/overview/power-budget.md` assumes it. The outline is a plain rectangle without slots. All components mount on the top side. Use the same origin for all uploads; CPL Y is already Cartesian Y-up and must not be negated again.

Quantity, soldermask colour, surface finish, panelization and shipping are owner choices. Do not infer a tested load rating from the copper weight.

## Resolve these items with the assembler

- J101–J112: DEALON DW254P-2X8-L0, C4749189. Confirm the solder process against the drawing's **220 °C, 4 seconds maximum** specification. Pin pairs 1–2 are −12 V; check key orientation and the red-stripe end with an actual cable.
- P1, P2, P7 and P8: confirm through-hole assembly scope and orientation. Their holes stay 1.30 mm against the drawing's 1.20 mm recommendation; obtain acceptance.
- Panel rails: the header mouths overhang both long edges by about 0.5 mm.
- Stock, price and part-specific assembly availability are not verified by this offline export.

## Check the mounting hardware

Copper stays 4.15 mm from every hole centre on both faces, outside the 4.04 mm washer envelope in `source/scripts/check-mechanical.py`. Between headers the plastic body is only 4.05 mm from the centre, so a 7 mm washer has almost no margin there. Use insulating washers and check the actual fasteners, tolerances and alignment.

## Supported configurations are limited

- Supported for prototype testing: PD15 (P15 + Board B) on the left terminals P1/P2 or the right terminals P7/P8, one end only, with native external +5 V, at the claimed currents in the power budget.
- At low regulator limits, harness and board loss can put the module outside its allowed range. Verify at the loaded connector.
- Screened only: PD20 (Board P r3 + B20) on either end, continuous and 20 ms. OSC-specific sequencing is not claimed.
- A second board chained from the opposite terminals is a calculation only. At PD15 totals it stays inside 200 mV including a 0.3 m link; at PD20 totals it does not. Both boards then share one source protection.
- Not supported: chaining at PD20 loads, 1 oz copper, sources without their own overcurrent protection, the retired local +5 V mode, hot-plugging the bus input, an open GND conductor, a second source on the other end, and PD20 with total module capacitance above 180 µF per rail.

## Check the case before ordering

The board is sized for the 40HP zudo-case in its metal R15 and printed 5 mm versions. `checks/case-fit.json` holds the calculated clearances and `source/doc/src/content/docs/overview/case-fit.md` explains them. The closest case parts are the side walls at 3.2 mm. In the metal case the outer plug at the end furthest from the MOSFETs has only 17.4 mm between header mouth and floor bracket. Fit the board before the rail frame. Neither case has holes for it yet.

## Passing file checks is not hardware qualification

Follow `source/doc/src/content/docs/overview/bench-acceptance.md` before connecting modules. It lists the individual connector test matrix for continuity, isolation, backfeed, load steps, startup and shutdown, thermal rise and controlled faults. Every physical and supplier check is pending. This package supports prototype fabrication only; production qualification needs the bench evidence first.

Start with a current-limited supply and no valuable modules. Cables, screws, washers and standoffs are not supplied by this BOM.

## Provenance and format references

The release contains source snapshots, raw KiCad exports, ERC/DRC reports, independently parsed Gerber previews and file hashes. The working schematic and PCB are not modified by exporting; zones are refilled only in the snapshot. PCB 3D model files are omitted from the source snapshot because fabrication does not require them.

Formats follow JLCPCB's [KiCad 10 BOM/CPL guide](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) and [Gerber/drill guide](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-7), as checked for the September packages. JLCPCB describes [mixed SMT/through-hole assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), but the exact quoted service and each connector's solder profile still require confirmation.
