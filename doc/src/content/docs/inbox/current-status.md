---
title: "Current Status"
---

**r4 is under engineering review. Hold checkout.** Check the [order notes](/docs/overview/ordering/) for the current package and [physical acceptance issue](https://github.com/Takazudo/zudo-bus/issues/11) for supplier and bench evidence. The design takes regulated external +5 V only and supports eight IDC outputs. Use one protected source.

## Revision history

**2026-12-11: r3 prepared, not ordered.** The power path is redesigned for the regulated zudo-pd outputs: a reverse-polarity MOSFET per rail, TVS and bulk capacitance after it, overcurrent protection left to the zudo-pd source, and no local +5 V mode. The original r3 job file specifies 35 µm copper even though the order notes require 70 µm. Do not use the r3 archive to order r4.

**2026-09-20: r2 JLCPCB order placed; awaiting fabrication and delivery.** Physical inspection and the [bench acceptance](/docs/overview/bench-acceptance/) matrix are next when the boards arrive.

The [component catalog](/docs/components/) covers all 17 purchasing parts and 49 purchased placements. Four test points and ten mounting holes are tracked as board features.

No hardware has been bench tested. [Integration findings](/docs/overview/integration/) record the outstanding checks. See the [validation report](/docs/overview/validation/) for automated results and reproducible commands.

Historical JLCPCB order snapshots describe older hardware and are not manufacturing files for this revision.
