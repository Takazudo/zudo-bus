---
title: "Prototype order files"
---

**Hold checkout.** The r5 files are ready for a quotation and placement review. No r5 order has been placed.

[Open the interactive assembly](/assets/bus-preview/bus-3d.html)

[![Assembled r5 board with twelve shrouded headers and screw terminals at both ends](/assets/bus-preview/assembled.png)](/assets/bus-preview/bus-3d.html)

Use the viewer to inspect both copper faces, find a reference or separate the parts. The models illustrate placement. Verify physical clearance on a sample.

[Download the complete r5 order bundle](/orders/2026-12-24-r5/zudo-bus-order-2026-12-24-r5.zip)

## What changed in r5

- **Twelve headers instead of eight**, six facing each long edge.
- **The same screw terminals at both ends.** The FASTON tabs are gone, and with them the resin cover and the two edge slots.
- **220 × 42 mm instead of 203 × 39 mm**, sized to lie across the 40HP zudo-case. See [case fit](/docs/overview/case-fit/).
- The highest modeled PD15 loss on +12 V falls from 109.2 to 59.1 mV at the left end. It is 73.9 mV at the right end.
- The protection circuit is unchanged. Each rail feeds a reverse-polarity MOSFET, then a TVS and 10 µF capacitor. The supply provides all three regulated rails and overcurrent protection.

## Supported configurations

- PD15 (P15 + Board B) on the left or the right terminals, one end only, with native external +5 V and 2 oz copper. Source tolerance and harness drop can still put the load outside its specification.
- PD20 is a calculation only, from either end.
- A second board chained from the unfed end is a calculation only. It passes at PD15 totals and fails at PD20 totals.
- Not supported: 1 oz copper, sources without per-rail overcurrent protection, two sources, hot-plugging. See the [power budget](/docs/overview/power-budget/).

## Upload to JLCPCB

| Upload             | File                                                               |
| ------------------ | ------------------------------------------------------------------ |
| PCB fabrication    | [Gerber and drill ZIP](/orders/2026-12-24-r5/zudo-bus-gerbers.zip) |
| Assembly parts     | [BOM CSV](/orders/2026-12-24-r5/bom.csv)                           |
| Assembly positions | [CPL CSV](/orders/2026-12-24-r5/cpl.csv)                           |

Upload these three files separately, not the complete handoff bundle. The board is **220 × 42 mm, two layers, 1.6 mm thick, 2 oz (70 µm) outer copper**, with all 59 fitted parts requested for top-side assembly: 43 SMD and 16 through-hole components across 16 purchasing lines. Four test pads and twelve mounting holes are excluded from purchasing.

Read the [full order notes](/orders/2026-12-24-r5/ORDER-NOTES.txt) before checkout. In particular:

- No vendor rotation correction is recorded for r5. Check pin 1 of Q1 and Q3 (upper right in the top view), pin 1 of Q2 (lower left) and every other placement in the JLCPCB preview.
- Confirm the through-hole assembly process, including the DEALON connector drawing's 220 °C / 4-second maximum soldering specification.
- Confirm screw-terminal drill acceptance, copper thickness and panel handling for the 220 × 42 mm board. Use insulating hardware.
- Check stock of the C4749189 header first. Each board needs twelve, and the JLCPCB page listed only 272 on 2026-12-11.
- Choose quantity, finish, colour and shipping. Catalog counts do not reserve stock.

## Review the exported Gerbers

These images are rendered by an independent parser from the actual fabrication ZIP, not from the PCB editor.

![Top fabrication preview](/orders/2026-12-24-r5/gerber-top.png)

![Bottom fabrication preview, viewed from below](/orders/2026-12-24-r5/gerber-bottom.png)

The package includes ERC/DRC and parity reports, raw exports, source snapshots, independent checks and SHA-256 checksums. File checks do not replace the vendor's DFM and placement review or the [bench acceptance checks](/docs/overview/bench-acceptance/).

## Earlier packages stay available

The eight-header [r4 package](/orders/2026-12-11-r4/zudo-bus-order-2026-12-11-r4.zip) was never ordered. The [r3 package](/orders/2026-12-11-r3/zudo-bus-order-2026-12-11-r3.zip) specified 35 µm copper in its job file despite the 2 oz order notes, so do not order it. Both use the FASTON tabs and the [resin cover](/docs/overview/faston-cover/).

The September packages are kept unchanged for provenance. [2026-09-20-r2](/orders/2026-09-20-r2/zudo-bus-order-2026-09-20-r2.zip) is the corrected reference for the order placed on 2026-09-20 (U1 exported at 90° after a user-confirmed +180° correction). The original [2026-09-20](/orders/2026-09-20/zudo-bus-order-2026-09-20.zip) package is superseded. Neither should be used for a new order.
