---
title: "Prototype order files"
---

# Prototype order files

**Hold checkout.** The r4 design specifies 70 µm finished copper on both faces. The archived [r3 package](/orders/2026-12-11-r3/zudo-bus-order-2026-12-11-r3.zip) specified 35 µm in the job file despite the 2 oz order notes. Do not use that archive for a new order.

[Open the interactive assembly](/assets/bus-preview/bus-3d.html)

[![Assembled r4 board with eight shrouded headers and both input options](/assets/bus-preview/assembled.png)](/assets/bus-preview/bus-3d.html)

Use the viewer to inspect both copper faces, find a reference or separate the parts. The models illustrate placement. Verify physical clearance on a sample.

[Download the complete r4 order bundle](/orders/2026-12-11-r4/zudo-bus-order-2026-12-11-r4.zip)

## What changed in r4

- Both copper layers now specify 70 µm in the board stack and fabrication job. The board retains the 203 × 39 mm outline, two open slots and 1.6 mm finished thickness.
- Fourteen added vias share branch current. Wider routing reduces the maximum modeled PD15 +12 V loss from 116.2 to 109.2 mV on screw input and from 167.0 to 157.7 mV on FASTON.
- Tracks clear both faces of the M3 washer envelopes. Check actual hardware before applying power.
- The r3 protection circuit remains in place. Each rail feeds a reverse-polarity MOSFET, then a TVS and 10 µF capacitor. The supply provides all three regulated rails and overcurrent protection. TP1–TP3 measure the protected rails and TP6 is ground.

## Supported configurations

- PD15 (P15 + Board B) on the screw terminals or the FASTON tabs, native external +5 V, 2 oz copper. Source tolerance and harness drop can still put the load outside its specification.
- PD20 is screened on the screw terminals only.
- Not supported: PD20 on the FASTON tabs, 1 oz copper, daisy-chaining another bus at any current, sources without per-rail overcurrent protection, two sources, hot-plugging. See the [power budget](/docs/overview/power-budget/).

## Upload to JLCPCB

| Upload             | File                                                               |
| ------------------ | ------------------------------------------------------------------ |
| PCB fabrication    | [Gerber and drill ZIP](/orders/2026-12-11-r4/zudo-bus-gerbers.zip) |
| Assembly parts     | [BOM CSV](/orders/2026-12-11-r4/bom.csv)                           |
| Assembly positions | [CPL CSV](/orders/2026-12-11-r4/cpl.csv)                           |

Upload these three files separately, not the complete handoff bundle. The board is **203 × 39 mm, two layers, 1.6 mm thick, 2 oz outer copper**, with all 49 fitted parts requested for top-side assembly: 35 SMD and 14 through-hole components across 17 purchasing lines. Four test pads and ten mounting holes are excluded from purchasing.

Read the [full order notes](/orders/2026-12-11-r4/ORDER-NOTES.txt) before checkout. In particular:

- No vendor rotation correction is recorded for r4. Check Q1–Q3 pin 1 (lower right in the top view, toward the headers) and every other placement in the JLCPCB preview.
- Confirm the through-hole assembly process, including the DEALON connector drawing's 220 °C / 4-second maximum soldering specification.
- Confirm P1/P2 drill acceptance, FASTON orientation and soldering, copper thickness and panel handling for the 39 mm board. Use insulating hardware.
- Choose quantity, finish, colour and shipping. Catalog counts do not reserve stock.

## Review the exported Gerbers

These images are rendered by an independent parser from the actual fabrication ZIP, not from the PCB editor.

![Top fabrication preview](/orders/2026-12-11-r4/gerber-top.png)

![Bottom fabrication preview, viewed from below](/orders/2026-12-11-r4/gerber-bottom.png)

The package includes ERC/DRC and parity reports, raw exports, source snapshots, independent checks and SHA-256 checksums. File checks do not replace the vendor's DFM and placement review or the [bench acceptance checks](/docs/overview/bench-acceptance/).

## Order the cover from JLC3DP separately

Upload one [slide-on cover STL](/models/faston-cover/faston-cover-v2.stl) at 100% scale in millimetres. Select SLA resin and confirm the exact grade with JLC3DP. Expected bounds are **24.5 × 34.2 × 15.0 mm**. The cover is unchanged from r2.

See [cover previews and fitting instructions](/docs/overview/faston-cover/). Resin fit, retention strength and electrical/thermal suitability are unverified.

## Earlier packages stay available

The September packages are kept unchanged for provenance. [2026-09-20-r2](/orders/2026-09-20-r2/zudo-bus-order-2026-09-20-r2.zip) is the corrected reference for the order placed on 2026-09-20 (U1 exported at 90° after a user-confirmed +180° correction). The original [2026-09-20](/orders/2026-09-20/zudo-bus-order-2026-09-20.zip) package is superseded. Neither should be used for a new order.
