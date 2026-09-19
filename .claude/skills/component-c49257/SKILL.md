---
name: component-c49257
description: Review 2.54-1*3P针 C49257 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# 2.54-1*3P针 (C49257)

JP1 selects the on-board or external 5 V source.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Bridge pins 1-2 for the LDO path and 2-3 for the external 5 V path; with no shunt the 5 V distribution is disconnected.
- Procure a compatible insulated 2.54 mm shunt with suitable current/contact ratings. Do not assume C49257 buys the shunt.
- The board footprint uses 1.20 mm drills rather than the drawing's 1.0 mm recommendation; assess through-hole solder fill and mechanical retention with the assembly process.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
