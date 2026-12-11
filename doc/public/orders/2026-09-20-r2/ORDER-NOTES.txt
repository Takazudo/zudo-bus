# Prototype order package — review before checkout

This package captures the current zudo-bus PCB, including the DEALON headers, updated board outline, corrected backside silkscreen and single-piece slide-on FASTON cover. It is for a prototype, not a qualified production design. No order has been placed.

## Upload the three PCB files separately

1. Upload `pcb/zudo-bus-gerbers.zip` for PCB fabrication. Do not upload the outer handoff ZIP as Gerbers.
2. For assembly, upload `pcb/bom.csv` and `pcb/cpl.csv`.
3. Request all 52 fitted components, including 15 through-hole parts. `pcb/through-hole-review.csv` lists those parts for vendor review. Six test pads and ten mounting holes are fabricated features, excluded from both BOM and CPL.
4. Review all part matches, stock, placement positions, rotations, pin 1 and polarity in JLCPCB's viewer. Do not automatically accept substitutions or drop unmatched parts. U1 includes a user-confirmed vendor rotation correction: native KiCad 270° plus 180° gives CPL **90°**. Do not rotate it another 180° after uploading this corrected file. Other components retain native KiCad rotations.

U1's corrected top-view orientation has three small leads toward C1/C2, the wide tab toward D7, and pin 1 at upper-right. The user confirmed the 180° correction in JLCPCB on 2026-09-20. It applies only to vendor placement data, not the PCB footprint. Future exports read `manufacturing/jlcpcb-rotation-corrections.json` and reject a changed part, footprint, side or native angle until the correction is reviewed again.

The board is **two copper layers, 203 × 39 mm, 1.6 mm thick**. The two right-edge open slots must remain. All components mount on the top side. Use the same origin for all uploads; CPL Y is already Cartesian Y-up and must not be negated again. Gerber previews include both sides; the bottom preview is viewed from below.

Quantity, soldermask colour, surface finish, copper weight, panelization/tooling rails and shipping have not been selected. The board file specifies thickness but no explicit copper stackup. Confirm those choices and assembly handling with the vendor. Do not infer a tested load rating from a copper-weight choice.

## Resolve these items with the assembler

- J101–J108: DEALON DW254P-2X8-L0, C4749189. Confirm the solder process against the drawing's **220 °C, 4 seconds maximum** specification. Catalog wave-solder availability does not approve an arbitrary process. Pin pairs 1–2 are -12 V; verify key orientation and the red-stripe end of an actual cable.
- P1/P2, P3–P6 and JP1: confirm through-hole assembly scope and orientation. Do not silently omit these connectors. The BOM contains JP1's C49257 header only. A compatible rated **2.54 mm mating shunt remains to be selected and purchased separately**; leave the selector unbridged until the intended supply mode is chosen.
- Existing land-pattern caveats: F1–F4 use 1.41 × 3.50 mm pads and a 2.29 mm inner gap, versus the saved fuse drawing's 1.78 × 3.15 mm pads and 3.45 mm gap. Obtain assembly acceptance before checkout. P1/P2 holes are 1.30 mm versus the drawing's 1.20 mm recommendation; JP1 holes are 1.20 mm versus 1.0 mm. D5's footprint name differs from its SOD-123 package naming; verify the actual geometry and solder joints. These were not redesigned for this export.
- Preserve the backside label orientation shown in the Gerber preview. Copper/mask openings have been subtracted from silkscreen for fabrication.
- Stock, price and part-specific assembly availability are not verified by this offline export.

## Order the cover separately from JLC3DP

Upload **`jlc3dp/faston-cover-v2.stl`**, one piece per covered board, at 100% scale in millimetres. Expected bounds: **24.5 × 34.2 × 15.0 mm**. Select SLA resin, not FDM. Exact resin grade and colour remain your order choices; ask the service to review the 1.2 mm rails/lips and preserve their mating surfaces during support removal. Do not add paint to the channels.

The hollow cover slides onto the PCB from its short edge using integral rails. It has no screws, separate plate, internal dividers or latch. The nominal PCB channel is 2.2 mm for a 1.6 mm PCB. The 1.2 mm guide webs fit the 2 mm slots with 0.4 mm side clearance. These are design allowances, not guaranteed resin tolerances. Print/test one prototype first.

The inward throat and underside are open. The cover can slide off freely and does not protect underside solder tails or provide a certified electrical barrier. Install/remove only with power disconnected. STEP and preview files are references, not additional pieces to order. The fitted STEP corrects the terminal model's seating height; the PCB's existing 3D model offsets remain unchanged.

## Passing file checks is not hardware qualification

Review `source/doc/docs/components/integration.md` before powering the prototype. Unresolved items include the 1 A series rectifiers versus higher-hold-current PTCs, TVS diodes ahead of those PTCs, unverified AMS1117/ceramic-output stability, regulator temperature, LED-resistor margin and delivered 5 V under load. No tested board current rating is claimed.

Start with a current-limited supply and no valuable modules. Verify rail isolation, polarity, unloaded voltages and selector behaviour before controlled load, thermal and fault testing. Cables, mating shunt, screws and standoffs are not supplied by this BOM.

## Provenance and format references

The release contains source snapshots, raw KiCad exports, ERC/DRC reports, independently parsed Gerber previews and file hashes. The working schematic and PCB are not modified by exporting; zones are refilled only in the snapshot. PCB 3D model files are omitted from the source snapshot because fabrication does not require them. Use the original repository for the full 3D PCB view.

Formats were checked against JLCPCB's [KiCad 10 BOM/CPL guide](https://jlcpcb.com/help/article/how-to-generate-the-bom-and-centroid-file-from-kicad) and [Gerber/drill guide](https://jlcpcb.com/help/article/how-to-generate-gerber-and-drill-files-in-kicad-7) on 2026-09-20. JLCPCB describes [mixed SMT/through-hole assembly](https://jlcpcb.com/capabilities/pcb-assembly-capabilities), but the exact quoted service and each connector's solder profile still require confirmation.
