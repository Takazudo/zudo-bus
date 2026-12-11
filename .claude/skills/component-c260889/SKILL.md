---
name: component-c260889
description: Review BZT52C15S-7-F C260889 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# BZT52C15S-7-F (C260889)

D9 clamps the Q2 gate-source voltage.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Cathode (pin 1) on Q2 gate, anode (pin 2) on the -12 V rail (Q2 source). Normal VGS (up to 12.37 V from PD15) stays below the minimum VZ.
- R5 limits zener current during transients; with a 19.9 V TVS clamp the current is below 1 mA.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
