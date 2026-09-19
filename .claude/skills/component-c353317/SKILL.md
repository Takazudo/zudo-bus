---
name: component-c353317
description: Review SMF12CA C353317 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SMF12CA (C353317)

D1 and D3 shunt transients on the positive and negative 12 V input protection nodes.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Retain the bidirectional CA variant on both rails and short shunt-current return paths.
- A 19.9 V clamp does not prove safety for loads rated only 15-18 V. Account for waveform, lead inductance, source impedance and downstream limits.
- The netlist places this TVS on the raw input side of the board PTC. That PTC cannot interrupt a short in this TVS; upstream supply protection must handle it.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
