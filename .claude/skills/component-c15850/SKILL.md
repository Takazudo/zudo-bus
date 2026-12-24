---
name: component-c15850
description: Review CL21A106KAYNNNE C15850 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# CL21A106KAYNNNE (C15850)

C1, C3 and C4 are 10 uF bulk capacitors on the protected +12 V, -12 V and +5 V rails.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Place each capacitor beside its rail TVS after the reverse-polarity MOSFET.
- A generic claim that all 25 V X5R capacitors retain 65% at 12 V is unsupported; use the exact part's bias curve.
- Board bulk capacitance per rail is 10 uF plus twelve 100 nF bypass capacitors on +/-12 V; PD20 B20 is sized for 150/150/100 uF total load capacitance, so module capacitance is the deciding term.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
