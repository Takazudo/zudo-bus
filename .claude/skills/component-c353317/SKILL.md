---
name: component-c353317
description: Review SMF12CA C353317 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# SMF12CA (C353317)

D1 and D3 shunt transients on the protected +12 V and -12 V rails.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Retain the bidirectional CA variant on both rails and short shunt-current return paths.
- A 19.9 V clamp does not prove safety for loads rated only 15-18 V. Account for waveform, lead inductance, source impedance and downstream limits.
- The TVS sits on the protected rail after the MOSFET. A shorted TVS is a rail short: the zudo-pd source overcurrent protection must clear it; the bus has no fuse.
- The 12 V standoff is below the PD15 Board B maximum of 12.48 V; breakdown starts at 13.3 V. Accept with a bench leakage check at the highest supply voltage.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
