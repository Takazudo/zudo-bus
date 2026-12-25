---
name: component-c17630
description: Review 0805W8F3300T5E C17630 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# 0805W8F3300T5E (C17630)

R3 limits current through the +5 V rail indicator LED.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- The LTST-C230TBKT curve of intensity against current reaches zero near 3 mA, so the former 1 kohm part could leave a healthy +5 V rail looking dead.
- At 5.20 V maximum, an assumed 2.5 V LED voltage at low current and 327 ohm minimum resistance, LED current is at most 8.3 mA and dissipation at most 22 mW. At 5.0 V and 3.1 V typical the current is about 5.8 mA.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
