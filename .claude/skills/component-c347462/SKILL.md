---
name: component-c347462
description: Review AO4409 C347462 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# AO4409 (C347462)

Q3 is the +5 V reverse-polarity P-channel MOSFET between F3 and the protected +5 V rail.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- Power path (r3, 2026-12): input terminal -> PTC -> reverse-polarity MOSFET -> protected rail, with the TVS and 10 uF bulk capacitor on the protected rail.
- Gate to GND through R6. At a 4.81 V minimum input, VGS is about -4.8 V, inside the 12 mOhm (-4.5 V) row with margin above the -2.7 V maximum threshold.
- Replaces the D6+D8 series-diode path; with native external +5 V only (local AMS1117 mode retired by the owner on 2026-12-11) there is no selector.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle and the human page. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
