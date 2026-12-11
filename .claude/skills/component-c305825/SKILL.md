---
name: component-c305825
description: Review 1217754-1 C305825 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# 1217754-1 (C305825)

P3-P6 are FASTON terminals for one protected supply as an alternative to P1/P2.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Retain the custom power-faston-pin footprint and reconcile schematic assignments with the actual board footprint.
- Both physical solder tails belong to the same electrical terminal. Use the pin map to distinguish raw input nets from protected module-output rails.
- Measured PCB geometry matches the drawing's 5.08 mm tail pitch and 1.40 mm drills; both tails are on the same intended raw supply net.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
