---
title: "Current Status"
---

**r5 is under engineering review. Hold checkout.** Check the [order notes](/docs/overview/ordering/) for the current package and [physical acceptance issue](https://github.com/Takazudo/zudo-bus/issues/11) for supplier and bench evidence. The design takes regulated external +5 V only and supports twelve IDC outputs. Use one protected source.

## Revision history

**2026-12-24: r5 prepared, not ordered.** Twelve headers on a 220 × 42 mm board for the 40HP zudo-case, with the same screw terminals at both ends. The FASTON tabs and their cover are gone.

**2026-12-11: r4 prepared, not ordered.** Same circuit as r3 with 2 oz copper in the job file and wider routing.

**2026-12-11: r3 prepared, not ordered.** The power path is redesigned for the regulated zudo-pd outputs: a reverse-polarity MOSFET per rail, TVS and bulk capacitance after it, overcurrent protection left to the zudo-pd source, and no local +5 V mode. The original r3 job file specifies 35 µm copper even though the order notes require 70 µm. Do not order from the r3 archive.

**2026-09-20: r2 JLCPCB order placed; awaiting fabrication and delivery.** Physical inspection and the [bench acceptance](/docs/overview/bench-acceptance/) matrix are next when the boards arrive.

The [component catalog](/docs/components/) covers all 16 purchasing parts and 59 purchased placements. Four test points and twelve mounting holes are tracked as board features.

No hardware has been bench tested. [Integration findings](/docs/overview/integration/) record the outstanding checks. See the [validation report](/docs/overview/validation/) for automated results and reproducible commands.

Historical JLCPCB order snapshots describe older hardware and are not manufacturing files for this revision.
