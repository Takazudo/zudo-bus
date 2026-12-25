---
name: component-c4749189
description: Review DW254P-2X8-L0 C4749189 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# DW254P-2X8-L0 (C4749189)

Twelve shrouded right-angle Eurorack module outputs; replaces custom printed shrouds.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Use the manufacturer hole size and a project footprint with full pin-and-body courtyard. Circular pads retain routing clearance; the silkscreen triangle identifies pin 1.
- New pin n occupies old pad 17-n. Both schematic pin numbers and board pad assignments were changed, preserving the physical rail locations.
- Pins 1-2: -12V; 3-8: GND; 9-10: +12V; 11-12: +5V; 13-14: CV; 15-16: GATE.
- The board has six headers per long edge at 30 mm pitch, mouths facing outward (J101-J106 bottom edge, J107-J112 top edge). The mouths stay 1.8 mm inside the 46 mm deep outline.
- Fallback if stock runs out: BOOMELE C9142. Pinout, pitch, body and key match by drawing; its mouth sits 0.4 mm further out and its JLCPCB rotation is unverified.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
