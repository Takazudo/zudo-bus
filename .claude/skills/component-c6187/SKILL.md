---
name: component-c6187
description: Review AMS1117-5.0 C6187 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# AMS1117-5.0 (C6187)

U1 generates the optional 5 V source from the positive supply.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Add missing C6187 purchasing metadata while retaining the standard SOT-223 symbol/footprint.
- Estimate dissipation from measured regulator input: P=(VIN-5)*IOUT. A direct 12-to-5 V drop at 0.3 A would be 2.1 W; 300 mA is not a validated continuous board rating.
- D7 is downstream of the regulator, so the distribution rail is below U1's nominal 5 V.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
