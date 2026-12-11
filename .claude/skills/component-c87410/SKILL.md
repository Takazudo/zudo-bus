---
name: component-c87410
description: Review AO4468 C87410 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# AO4468 (C87410)

Q2 is the -12 V reverse-polarity N-channel MOSFET between the -12 V input and the protected -12 V rail.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Power path (r3, 2026-12): input terminal -> reverse-polarity MOSFET -> protected rail, with the TVS and 10 uF bulk capacitor on the protected rail. The bus has no PTC: the zudo-pd source protects each rail (PD15 PTC 1.5/1.1/1.5 A hold, PD20 latched OC near 2.0/1.9/0.44 A), and a bus PTC (2 A hold, 4 A trip) would never act first while costing up to 0.1 ohm.
- Drain (pins 5-8) on -12V in, source (pins 1-3) on -12V rail, gate pin 4 to GND through R5. With -12 V applied the gate sits about 12 V above the source, so the channel is on; the body diode conducts rail-to-input, which is the normal -12 V current direction.
- D9 (BZT52C15S, 13.8-15.6 V) clamps gate-source so a transient on the -12 V input stays inside the +/-20 V VGS rating.
- Reversed input (+ on the -12 V terminal) leaves VGS at or below zero and reverse-biases the body diode.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
