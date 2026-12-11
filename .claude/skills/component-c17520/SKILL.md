---
name: component-c17520
description: Review 0805W8F2201T5E C17520 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# 0805W8F2201T5E (C17520)

R1 and R2 limit current through the -12 V and +12 V rail indicator LEDs.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Replaces the 1 kOhm C25623 on the 12 V rails: at 12.48 V maximum, 1.8 V minimum LED Vf and 2.178 kOhm minimum resistance, LED current is at most 4.9 mA and dissipation at most 53 mW, against about 120 mW with 1 kOhm.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
