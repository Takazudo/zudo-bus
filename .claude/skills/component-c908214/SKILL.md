---
name: component-c908214
description: Review SMF5.0CA C908214 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SMF5.0CA (C908214)

D5 is the external 5 V input's bidirectional transient suppressor.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Correct the previous 11.7 A pulse-current claim; use the exact manufacturer's table.
- The existing design uses the project's SOD-123FL-named footprint. Similar package names are not proof of land-pattern compatibility.
- A 9.2 V clamp cannot by itself protect every nominal 5 V load.
- Measured pad centres are 3.40 mm apart with 1.20 by 1.40 mm lands. These overlap the nominal SOD-123 terminal envelope; this dimensional check does not establish assembly tolerance or solder-joint acceptance.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
