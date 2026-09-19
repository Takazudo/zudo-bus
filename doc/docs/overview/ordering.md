---
sidebar_position: 7
---

# Prototype order files

**Order placed; awaiting fabrication.** The user confirmed the JLCPCB order on 2026-09-20, after correcting U1 by 180° in the vendor preview. The hardware remains untested. Order number, quantity and delivery estimate have not been recorded; a separate resin-cover order has not been confirmed.

The **2026-09-20-r2 package** is the corrected reference for future orders. It captures the updated connectors, PCB outline, backside silkscreen, U1 placement correction and single-piece resin cover. It is not asserted to be the exact archive submitted for the placed order. Frozen package notes retain their preparation-time status.

[Download the complete order bundle](/orders/2026-09-20-r2/zudo-bus-order-2026-09-20-r2.zip)

This revision supersedes the original 2026-09-20 package, whose CPL did not include the U1 correction. PCB geometry, fabrication design, BOM and the resin cover design are unchanged. The correction is recorded in the manufacturing rotation registry and applied automatically on future exports.

## Upload to JLCPCB

| Upload             | File                                                               |
| ------------------ | ------------------------------------------------------------------ |
| PCB fabrication    | [Gerber and drill ZIP](/orders/2026-09-20-r2/zudo-bus-gerbers.zip) |
| Assembly parts     | [BOM CSV](/orders/2026-09-20-r2/bom.csv)                           |
| Assembly positions | [CPL CSV](/orders/2026-09-20-r2/cpl.csv)                           |

Upload these three files separately, not the complete handoff bundle. The board is **203 × 39 mm, two layers, 1.6 mm thick**, with all 52 fitted parts requested for top-side assembly: 37 SMD and 15 through-hole components across 19 purchasing lines. Six test pads and ten mounting holes are excluded from purchasing. Do not reuse the old order snapshot files.

Read the [full order notes](/orders/2026-09-20-r2/ORDER-NOTES.txt) before checkout. In particular:

- Confirm the through-hole assembly process, including the DEALON connector drawing's 220 °C / 4-second maximum soldering specification.
- Ask the assembler to review the existing fuse land-pattern and connector-drill differences documented in the notes.
- U1 now exports at **90°**, including the user-confirmed **+180° JLCPCB correction** from its native KiCad 270°. Do not rotate it another 180° after uploading this CPL. Its three small leads face C1/C2, its wide tab faces D7, and pin 1 is upper-right in the top view. Other parts retain native rotations; review all placements after each upload.
- Select and procure the JP1 mating shunt separately; the BOM includes only its header.
- Choose quantity, copper weight, finish, colour, assembly handling and shipping. Stock and pricing have not been checked.

## Review the exported Gerbers

These images are rendered by an independent parser from the actual fabrication ZIP, not from the PCB editor.

![Top fabrication preview](/orders/2026-09-20-r2/gerber-top.png)

![Bottom fabrication preview, viewed from below](/orders/2026-09-20-r2/gerber-bottom.png)

The package includes configured ERC/DRC and parity reports, raw exports, source snapshots, independent checks and SHA-256 checksums. Geometric and data checks do not replace the vendor's DFM/placement review or the [bench acceptance checks](../components/integration.md).

## Order the cover from JLC3DP separately

Upload one [slide-on cover STL](/models/faston-cover/faston-cover-v2.stl) at 100% scale in millimetres. Select SLA resin and confirm the exact grade with JLC3DP. Expected bounds are **24.5 × 34.2 × 15.0 mm**. There is only one printed part—no screws or retaining plate.

See [cover previews and fitting instructions](faston-cover.md). Test one prototype first; resin fit, retention strength and electrical/thermal suitability are unverified.
