---
name: component-c45783
description: Review CL21A226MAQNNNE C45783 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# CL21A226MAQNNNE (C45783)

C2 is the regulator output capacitor before D7.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Treat C2/U1 stability as unresolved: the AMS1117 stability guarantee cites solid tantalum, not this ceramic.
- C2 sees the regulator's approximately 5 V output, not the 12 V input; apply bias derating at its actual voltage.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
