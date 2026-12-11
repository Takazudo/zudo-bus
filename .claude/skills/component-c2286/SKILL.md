---
name: component-c2286
description: Review KT-0603R C2286 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# KT-0603R (C2286)

LED1 indicates the negative 12 V rail.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- The cathode faces the negative supply path and the anode faces ground through the circuit's series path; use the exported pin map to check the actual nets.
- Preserve LED1 as the electrical reference; descriptive rail text must not replace the reference with LED1/-12V.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
