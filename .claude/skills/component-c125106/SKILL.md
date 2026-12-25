---
name: component-c125106
description: Review LTST-C230KGKT C125106 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# LTST-C230KGKT (C125106)

LED2 indicates the positive 12 V rail. Its light leaves through the back of the board.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- The board hangs component side down, so a reverse-mount part shines towards the user.
- The project footprint has a 2.0 x 2.5 mm slot without plating and 1.4 x 1.6 mm pads. The datasheet pads are 1.5 x 1.6 mm; they are shortened to keep the copper 0.25 mm from the slot.
- Pin 1 is the cathode and pin 2 the anode in symbol, footprint and supplier library. The silkscreen bar marks the cathode end.
- The replaced C19171392 numbered its anode 1. The symbol pins changed with the part, so the electrical direction stays the same.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
