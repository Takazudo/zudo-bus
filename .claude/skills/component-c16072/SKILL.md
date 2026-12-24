---
name: component-c16072
description: Review AO4407A C16072 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# AO4407A (C16072)

Q1 is the +12 V reverse-polarity P-channel MOSFET between the +12 V input and the protected +12 V rail.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Power path (r3, 2026-12): input terminal -> reverse-polarity MOSFET -> protected rail, with the TVS and 10 uF bulk capacitor on the protected rail. The bus has no PTC: the zudo-pd source protects each rail (PD15 PTC 1.5/1.1/1.5 A hold, PD20 latched OC near 2.0/1.9/0.44 A), and a bus PTC (2 A hold, 4 A trip) would never act first while costing up to 0.1 ohm.
- Drain (pins 5-8) on +12V in, source (pins 1-3) on +12V rail, gate pin 4 to GND through R4 (10 kOhm). The body diode conducts input-to-rail at power-up, then VGS of about -12 V enhances the channel.
- With reversed input polarity the gate is at or above the source and the body diode is reverse biased, so the channel stays off.
- The enhanced channel conducts in both directions. A source with active output discharge (PD20) can therefore discharge module capacitance; the board does not block reverse current from a second source at the other input end or on a chained board.
- At 1.7 A and an assumed hot RDS(ON) of 20 mOhm, conduction loss is about 58 mW.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
