---
name: component-c960026
description: Review BSMD1812-200-30V C960026 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# BSMD1812-200-30V (C960026)

F1 is the positive 12 V input resettable fuse.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Use the exact 200-30V row, not a neighboring 200-16V or 200-33V part.
- Do not label the board as 2 A capable merely because F1 holds 2 A; D2 is a 1 A rectifier.
- The existing F1812 lands are 1.41 by 3.50 mm on 3.70 mm centres (2.29 mm inner gap). The 2025 drawing recommends 1.78 by 3.15 mm lands with a 3.45 mm inner gap; obtain assembly approval for the existing land pattern.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
