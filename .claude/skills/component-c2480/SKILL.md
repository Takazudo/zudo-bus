---
name: component-c2480
description: Review SS14 C2480 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SS14 (C2480)

D7 and D8 block backfeed between the selectable LDO and external 5 V sources.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- D7 anode receives U1 output, D8 anode receives the protected external 5 V path; cathodes feed the two outer selector contacts.
- The selected distribution voltage includes the Schottky drop; the external path additionally includes D6 and fuse resistance.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
