---
sidebar_position: 7
---

# Prototype order files

**r3 is prepared and verified but not ordered.** The 2026-12-11-r3 package carries the protected MOSFET power path for the regulated zudo-pd outputs. Ordering it is the owner's decision. The r2 boards ordered on 2026-09-20 are still awaiting fabrication. No hardware of either revision has been tested.

[Download the complete r3 order bundle](/orders/2026-12-11-r3/zudo-bus-order-2026-12-11-r3.zip)

## What changed in r3

- Each rail runs input → reverse-polarity MOSFET (Q1 AO4407A, Q2 AO4468, Q3 AO4409) → protected rail with TVS and 10 µF. The 1 A SM4007PL rectifiers and the D6+D8 external +5 V diodes are gone. Overcurrent protection is the zudo-pd source; the bus carries no PTC because one sized above the claimed currents could never act first and its resistance broke the [drop budget](./power-budget.md).
- Rail trunks change layer through two vias wherever the layout allows (26 of 39).
- The local AMS1117 +5 V mode, JP1, F4, U1 and C2 are removed by the owner's decision of 2026-12-11. +5 V comes only from the external source.
- TP1–TP3 measure the protected rails; TP4/TP5 and the "USE +5V IN DIRECT" legends are removed.
- Parts moved out of the M3 washer envelopes at H1 and H4, and the copper pour is pulled back 4.25 mm from every hole.
- Legends are at least 1.0 mm high with a 0.15 mm stroke; the board legend reads "zudo-bus r3".

## Supported configurations

- PD15 (P15 + Board B) on the screw terminals or the FASTON tabs, native external +5 V, 2 oz copper. At the PD15 low regulator limit the calculated far-header load end is 41 mV below an assumed −5 % module minimum on +12 V and 46 mV below on +5 V; check module tolerance.
- PD20 is screened on the screw terminals only.
- Not supported: PD20 on the FASTON tabs, 1 oz copper, daisy-chaining another bus at any current, sources without per-rail overcurrent protection, two sources, hot-plugging. See the [power budget](./power-budget.md).

## Upload to JLCPCB

| Upload             | File                                                               |
| ------------------ | ------------------------------------------------------------------ |
| PCB fabrication    | [Gerber and drill ZIP](/orders/2026-12-11-r3/zudo-bus-gerbers.zip) |
| Assembly parts     | [BOM CSV](/orders/2026-12-11-r3/bom.csv)                           |
| Assembly positions | [CPL CSV](/orders/2026-12-11-r3/cpl.csv)                           |

Upload these three files separately, not the complete handoff bundle. The board is **203 × 39 mm, two layers, 1.6 mm thick, 2 oz outer copper**, with all 49 fitted parts requested for top-side assembly: 35 SMD and 14 through-hole components across 17 purchasing lines. Four test pads and ten mounting holes are excluded from purchasing.

Read the [full order notes](/orders/2026-12-11-r3/ORDER-NOTES.txt) before checkout. In particular:

- No vendor rotation correction is recorded for r3. Check Q1–Q3 pin 1 (lower right in the top view, toward the headers) and every other placement in the JLCPCB preview.
- Confirm the through-hole assembly process, including the DEALON connector drawing's 220 °C / 4-second maximum soldering specification.
- Use insulating washers at H2, H3 and H5–H9, where mask-covered tracks lie inside the washer envelope.
- Choose quantity, finish, colour and shipping. Stock and pricing have not been checked.

## Review the exported Gerbers

These images are rendered by an independent parser from the actual fabrication ZIP, not from the PCB editor.

![Top fabrication preview](/orders/2026-12-11-r3/gerber-top.png)

![Bottom fabrication preview, viewed from below](/orders/2026-12-11-r3/gerber-bottom.png)

The package includes ERC/DRC and parity reports, raw exports, source snapshots, independent checks and SHA-256 checksums. File checks do not replace the vendor's DFM and placement review or the [bench acceptance checks](bench-acceptance.md).

## Order the cover from JLC3DP separately

Upload one [slide-on cover STL](/models/faston-cover/faston-cover-v2.stl) at 100% scale in millimetres. Select SLA resin and confirm the exact grade with JLC3DP. Expected bounds are **24.5 × 34.2 × 15.0 mm**. The cover is unchanged from r2.

See [cover previews and fitting instructions](faston-cover.md). Resin fit, retention strength and electrical/thermal suitability are unverified.

## Earlier packages stay available

The September packages are kept unchanged for provenance. [2026-09-20-r2](/orders/2026-09-20-r2/zudo-bus-order-2026-09-20-r2.zip) is the corrected reference for the order placed on 2026-09-20 (U1 exported at 90° after a user-confirmed +180° correction). The original [2026-09-20](/orders/2026-09-20/zudo-bus-order-2026-09-20.zip) package is superseded. Neither should be used for a new order.
