---
name: component-c908214
description: Review SMF5.0CA C908214 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SMF5.0CA (C908214)

D5 is the protected +5 V rail bidirectional transient suppressor.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Correct the previous 11.7 A pulse-current claim; use the exact manufacturer's table.
- A 9.2 V clamp cannot by itself protect every nominal 5 V load.
- D5 now uses the SOD-123 land zudo-bus:D_SOD-123 (KiCad D_SOD-123 geometry) instead of the SOD-123FL land.
- D5 is after Q3; the 5.20 V PD15 maximum is above the 5.0 V standoff but below the 6.40 V minimum breakdown, so leakage must be checked on the bench.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
