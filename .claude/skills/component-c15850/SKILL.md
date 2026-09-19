---
name: component-c15850
description: Review CL21A106KAYNNNE C15850 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# CL21A106KAYNNNE (C15850)

C1 is the regulator input bypass/bulk capacitor.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Keep close to U1 input and ground; the schematic and PCB use C0805.
- A generic claim that all 25 V X5R capacitors retain 65% at 12 V is unsupported; use the exact part's bias curve.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
