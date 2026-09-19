---
name: component-c883150
description: Review BSMD1812-110-33V C883150 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# BSMD1812-110-33V (C883150)

F4 protects the selected 5 V distribution output after JP1.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- F4 is after source selection, not in the LDO input. TP5 is before F4 and does not directly measure the final distribution rail.
- Include F4 resistance in the already-reduced 5 V voltage budget.
- The existing shared F1812 land pattern differs from the 2025 drawing; see the C960026 record for the measured dimensions and assembly-review requirement.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
