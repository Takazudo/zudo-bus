---
name: component-c883154
description: Review BSMD1812-150-33V C883154 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# BSMD1812-150-33V (C883154)

F2 protects the negative 12 V input; F3 protects the external 5 V input.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- F2 and F3 share a purchasing part but serve different rails; preserve their independent net maps.
- The 1.5 A hold rating exceeds the following SM4007PL's 1 A average-current rating.
- The existing shared F1812 land pattern differs from the 2025 drawing; see the C960026 record for the measured dimensions and assembly-review requirement.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
