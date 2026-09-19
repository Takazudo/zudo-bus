---
name: component-c25623
description: Review 0805W8J0102T5E C25623 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# 0805W8J0102T5E (C25623)

R1-R3 limit current through the rail indicator LEDs.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Correct the stale 0603 symbol identity in the human BOM while retaining the fitted 0805 footprint and C25623.
- At a nominal 12 V rail and 2 V LED drop, current is about 10 mA and resistor dissipation about 0.10 W; that is close enough to 0.125 W to require worst-case analysis.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
