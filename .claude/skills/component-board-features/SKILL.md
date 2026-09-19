---
name: component-board-features
description: Review zudo-bus PCB test points, mounting holes, probe access and mechanical-only BOM exclusions.
---

# Board features

Read [record.json](record.json) for the six test pads and ten board-only mounting holes. These are fabricated PCB features, not LCSC purchases. TP5 is before F4 and does not measure the final 5 V distribution rail. Retain unique H1-H10 references and board_only / BOM exclusions on mounting holes. Check M3 hardware and probe access with the assembled enclosure. Run scripts/components.py --check after edits.
