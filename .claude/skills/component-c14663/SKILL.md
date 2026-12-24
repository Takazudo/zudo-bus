---
name: component-c14663
description: Review CC0603KRX7R9BB104 C14663 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# CC0603KRX7R9BB104 (C14663)

C101-C112 and C201-C212 bypass each connector's negative and positive 12 V rails.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Retain all twenty-four capacitors and short local rail-to-ground loops.
- 100 nF bypass capacitors do not replace bulk capacitance at a module or guarantee the source/cable impedance.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
