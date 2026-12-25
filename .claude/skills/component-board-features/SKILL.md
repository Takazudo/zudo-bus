---
name: component-board-features
description: Review zudo-bus PCB test points, mounting holes, probe access and mechanical-only BOM exclusions.
---

# Board features

Read [record.json](record.json) for the four test pads and twelve board-only mounting holes. These are fabricated PCB features, not LCSC purchases. TP1-TP3 measure the protected rails after the MOSFETs and TP6 is GND. Retain unique H1-H12 references and board_only / BOM exclusions on mounting holes. The board hangs component side down, one printed leg per hole. The test pads face the case floor, so measure before mounting. Run scripts/components.py --check after edits.
