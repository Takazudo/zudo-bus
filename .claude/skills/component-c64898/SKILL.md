---
name: component-c64898
description: Review SM4007PL C64898 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SM4007PL (C64898)

D2, D4 and D6 provide series reverse-polarity blocking.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Positive rails use anode toward input and cathode toward output. The negative rail's diode direction is reversed relative to the positive rails.
- These are series blocking diodes, not shunt clamps. Include their loss in rail-voltage and heat budgets.
- F1's 2 A and F2/F3's 1.5 A hold ratings exceed this diode's 1 A rating; PTC hold current is not a permitted continuous system load.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
