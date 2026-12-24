---
name: component-c8465
description: Review WJ500V-5.08-2P C8465 in zudo-bus for selection, schematic pin mapping, PCB footprint, ratings, substitution, and unresolved integration checks.
---

# WJ500V-5.08-2P (C8465)

P1/P2 (left end) and P7/P8 (right end) are the two-pole screw-terminal power inputs. Feed one end only.

Read [record.json](record.json) before changing this part. It contains source hashes and page locators, exact fitted pin/net maps, footprint geometry, design decisions, related parts, and unresolved checks. Read the linked manufacturer PDF for ratings or mechanical changes. Treat facts, design decisions and open checks separately; hardware_tested remains false until bench evidence is recorded.

- P1 and P7 pin 1 is GND, pin 2 is -12 V input; P2 and P8 pin 1 is +5 V input, pin 2 is +12 V input. The two ends are the same raw input nets.
- P1/P7 face the top long edge and P2/P8 face the bottom long edge, so no wire leaves past the 220 mm board width. The wire entry is the 5.5 mm face of the section view, footprint -Y.
- The unused end may only continue the harness of the same supply. Never connect a second source to it.
- Preserve terminal-facing polarity labels and verify the assembled viewpoint.
- The footprint has the correct 5.08 mm pitch despite its P5.00 filename. Existing 1.30 mm drills are larger than the drawing's 1.20 mm recommendation; retain them pending assembly-process approval.

For interacting parts, load their component skills named in related_parts. Run the repository component validator after schematic, footprint or BOM changes. Edit components/review-notes.json for maintained research; scripts/components.py generates this bundle for the documentation runtime. Never accept a matching package name or a clean ERC/DRC as proof of physical fit or rated-load performance.
