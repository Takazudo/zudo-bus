# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a hardware project for designing a Eurorack bus board for modular synthesizers. The bus board distributes power from the USB-PD power supply (zudo-pd) to multiple Eurorack modules via twelve 16-pin IDC connectors.

## Deployment

The standalone documentation is served by a Cloudflare Workers Static Assets
project at <https://zudo-bus.zudolab.dev/>. The site is built with zudo-circuit-doc
and ZFB, uses the zudo-doc default theme, and deploys on pushes to `main` via
`.github/workflows/main-deploy.yml`.

## Repository Structure

### Current Documentation (Use These)
- `/doc/src/content/docs/` - **Primary documentation** (zudo-doc/ZFB-based, organized)
  - `/doc/AUTHORING.md` says what each category contains. Read it before adding or moving a page, or changing what a page is for. Do not copy its category rules here
  - `components/` - Generated component records
  - `overview/current-status.md` - Current status
  - `overview/earlier-revisions.md` - The only page for r2–r6. Every other page describes the current revision
- `/doc/public/` - **Documentation assets** (images, PDFs, SVGs)
- `/__inbox/` - **Temporary files** (gitignored, use for working files)

## Technical Architecture

### Component records and validation

Load `.claude/skills/component-cNNN/SKILL.md` for the exact LCSC part being changed. Each bundle contains source evidence, fitted pin maps, design decisions and unresolved checks. Load related component records when changing a shared protection or regulator path. `components/review-notes.json` is maintained research; `scripts/components.py --write` generates skills, fitted data and the purchasing BOM. Run `pnpm circuit:generate` for public component pages. Run `--check` with KiCad's Python after changes, plus ERC and PCB DRC with zone refill and schematic parity. See `doc/src/content/docs/verification/validation.md` for commands.

Current schematic/netlist and source-backed records supersede historical planning notes. The board remains untested. In particular, TVS diodes follow the reverse-polarity MOSFETs, external regulated +5 V and per-rail source protection are required, and the C4749189 connector maps pins 1–2 to -12 V. The 212 × 46 mm board hangs component side down on twelve printed legs (`mechanical/adhesive-leg/`), so the back is the face people read. Run `scripts/check-case-fit.py` after moving parts, holes or the outline, `scripts/check-silkscreen.py` after touching labels, and `scripts/silk-stripes.py` after moving a header. `zudo-bus.kicad_dru` relaxes the edge clearance at the LED cutouts only. Do not infer a board current rating or ceramic-capacitor stability from nominal part ratings.

The bus board provides:

1. **Power Input**: The same screw terminals at both ends (P1/P2 left, P7/P8 right). Feed one end only
   - +12V rail
   - -12V rail
   - +5V rail
   - GND

2. **Power Distribution**: Multiple 16-pin IDC headers for Eurorack modules
   - Standard Eurorack pinout (keyed)
   - Proper decoupling capacitors per header
   - One reverse-mount indicator LED per rail, shining through the board

3. **Protection**: Per-rail protection components
   - Reverse polarity protection
   - Per-rail overcurrent protection required at the source

## Key Design Features

- **JLCPCB compatibility**: 43 SMD and 16 through-hole parts, Standard assembly, 2 oz copper. `manufacturing/jlcpcb-rotation-corrections.json` holds the CPL offsets for Q1-Q3
- **Screw terminal input**: Easy connection to USB-PD power supply
- **Multiple module support**: twelve module connections per board
- **Status LEDs**: Reverse-mount LEDs at the long edge, visible from the back, voltages printed on both faces
- **-12 V stripes**: Show the red cable wire of every header on both faces

## Documentation Language

**All documentation must be written in English.** This includes:
- Circuit diagrams and annotations
- Technical specifications
- README files
- Code comments
- Commit messages

Use English for all text to ensure international accessibility and collaboration.

## URL Reference Guidelines

Map local or production documentation URLs to their Markdown sources under
`doc/src/content/docs/`. The standalone site is served from `/`.

## File Types

- `.md` files contain technical specifications and circuit diagrams in text format
- Run the native checks in manufacturing/README.md and the site checks in doc/CLAUDE.md

## KiCad Schematic Workflow

### Recommended Approach

**DO NOT edit `.kicad_sch` files programmatically for complex changes.** Instead:

1. Use KiCad GUI for placing and connecting components
2. Update documentation to match schematic changes
3. Commit both schematic and documentation together

### Why GUI-First?

- Wire connections require exact coordinate matching with symbol pin positions
- Symbol rotation affects pin coordinate calculations (complex transformation)
- KiCad automatically handles UUID generation and wire routing
- Programmatic edits often break wire connections or create orphaned elements

### KiCad Schematic File Structure Reference

For simple reads/validation, the `.kicad_sch` file structure:

```
(kicad_sch
  (version ...)
  (generator "eeschema")
  (uuid "...")
  (paper "A4")
  (lib_symbols ...)        # Symbol definitions from libraries
  (wire ...)               # Wire connections (pts: start/end coordinates)
  (global_label ...)       # Net labels (name, shape, position)
  (symbol ...)             # Placed component instances
  (sheet_instances ...)    # Sheet metadata
)
```

**Symbol instance structure:**
```
(symbol
  (lib_id "library:SymbolName")
  (at X Y rotation)        # Position in mm, rotation in degrees
  (property "Reference" "P1" ...)
  (property "Value" "..." ...)
  (pin "1" (uuid "..."))   # Pin assignments
  (instances (project "..." ...))
)
```

**Wire structure:**
```
(wire
  (pts (xy X1 Y1) (xy X2 Y2))  # Start and end points
  (stroke ...)
  (uuid "...")
)
```

### Schematic-Documentation Sync

When updating schematic in KiCad:
1. Update `doc/src/content/docs/design/circuit-diagrams.mdx` with new connections
2. Regenerate `doc/src/content/docs/design/bom.md` with `scripts/components.py --write` if components change
3. Commit both files together with descriptive message

### KiCad Schematic Tweak Skill

**Location**: `~/.claude/skills/kicad-sch-tweak/`

This skill provides detailed guidance for programmatic KiCad schematic editing. **Improve this skill with each schematic editing session:**

1. After each diagram step, review what worked and what didn't
2. Update the skill's `SKILL.md` or `references/` with new learnings
3. Add examples of successful patterns (wire coordinates, label positioning, etc.)
4. Document any edge cases or gotchas discovered

The goal is to eventually enable reliable programmatic schematic generation for repetitive tasks (e.g., adding labels to 8 IDC headers).
