---
title: 'KiCad project workflow'
description: 'Change the board and carry the change through to the order files and this site.'
sidebar_position: 1
---

Use this sequence to change the board and carry the change through to the order files and this site. You need KiCad 10.

## Open the project

Open `zudo-bus.kicad_pro` at the repository root. Relative library paths depend on that location.

| File                               | Contents                                            |
| ---------------------------------- | --------------------------------------------------- |
| `zudo-bus.kicad_sch`               | Top sheet                                           |
| `in-out.kicad_sch`                 | Inputs, protection, indicators and test points      |
| `rail.kicad_sch`                   | The twelve headers and their capacitors             |
| `zudo-bus.kicad_pcb`               | The board                                           |
| `symbols/`                         | Project symbol libraries, listed in `sym-lib-table` |
| `footprints/kicad/zudo-bus.pretty` | Project footprints, listed in `fp-lib-table`        |

## Change the design

1. Read the component record in `.claude/skills/component-cNNN/` for each part you touch.
2. For a new part, [download its symbol and footprint](./kicad-parts-download.md). Check both against the manufacturer drawing.
3. Edit the schematic in the KiCad GUI. Run ERC.
4. Update the PCB from the schematic. Refill zones, then run DRC with schematic parity.
5. If you moved parts or the outline, run `scripts/check-case-fit.py` and `scripts/check-mechanical.py`.

## Update records, preview and documentation

1. Edit `components/review-notes.json` for changed parts.
2. Run `scripts/components.py --write` with KiCad's Python, then `pnpm circuit:generate`. Never edit the generated pages by hand.
3. Run `pnpm previews:3d:generate`. Then run `pnpm build`, and refresh the pictures with `pnpm test:bus-preview:browser --capture`.
4. Update the [circuit diagrams](../design/circuit-diagrams.mdx) and other affected pages. Commit them with the design change.

## Check and export

Run the [validation commands](../verification/validation.md). Export a new dated package with the steps in the [manufacturing guide](https://github.com/Takazudo/zudo-bus/blob/main/manufacturing/README.md). Never change a released package. Then update the [order page](../build/ordering.md).
