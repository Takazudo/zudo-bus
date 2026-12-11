---
name: component-c960026
description: Review BSMD1812-200-30V C960026 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# BSMD1812-200-30V (C960026)

F1-F3 are the per-rail resettable fuses (+12 V, -12 V and +5 V) ahead of the reverse-polarity MOSFETs.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Use the exact 200-30V row, not a neighboring 200-16V or 200-33V part.
- F1-F3 use the 2025 drawing land: 1.78 by 3.15 mm pads with a 3.45 mm inner gap (footprint zudo-bus:F1812_BHFUSE).
- Ambient derating from the same table gives about 1.80 A hold at 40 C and 1.66 A at 50 C. The PD20 1.7 A continuous +12 V screen is therefore supported only up to 40 C ambient.
- The PTC precedes the TVS, so a shorted TVS on the protected rail trips the PTC; the upstream PD supply still limits fault energy.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
