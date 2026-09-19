# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a hardware project for designing a Eurorack bus board for modular synthesizers. The bus board distributes power from the USB-PD power supply (zudo-pd) to multiple Eurorack modules via 16-pin/10-pin IDC connectors.

## Deployment

The documentation is automatically deployed to Netlify:

- **Production URL**: https://takazudomodular.com/pj/zudo-bus/
- **Netlify URL**: https://zudobus.netlify.app/pj/zudo-bus/ (rewritten to production URL)
- **Base Path**: `/pj/zudo-bus/`
- **Deployment**: Automatic on every push to `main` branch
- **Technology**: Docusaurus static site deployed via Netlify CLI on GitHub Actions
- **Configuration**: See `.github/workflows/main-deploy.yml` for deployment workflow

## Repository Structure

### Current Documentation (Use These)
- `/doc/docs/` - **Primary documentation** (Docusaurus-based, organized)
  - `overview/` - Project overview and specifications
  - `components/` - Individual component datasheets and specifications
  - `learning/` - Design learning notes
  - `how-to/` - How-to guides
  - `inbox/` - Working documentation and current status
- `/doc/static/` - **Documentation assets** (images, PDFs, SVGs)
- `/__inbox/` - **Temporary files** (gitignored, use for working files)

## Technical Architecture

### Component records and validation

Load `.claude/skills/component-cNNN/SKILL.md` for the exact LCSC part being changed. Each bundle contains source evidence, fitted pin maps, design decisions and unresolved checks. Load related component records when changing a shared protection or regulator path. `components/review-notes.json` is maintained research; `scripts/components.py --write` generates skills, human pages and the purchasing BOM. Run `--check` with KiCad's Python after changes, plus ERC and PCB DRC with zone refill and schematic parity. See `doc/docs/components/validation.md` for commands.

Current schematic/netlist and source-backed records supersede historical planning notes. The board remains untested. In particular, TVS diodes are on raw input nets before the PTCs, F4 is after JP1, and the new C4749189 connector maps pins 1–2 to -12 V. Do not infer a board current rating or ceramic-capacitor stability from nominal part ratings.

The bus board provides:

1. **Power Input**: Screw terminal connection from USB-PD power supply
   - +12V rail
   - -12V rail
   - +5V rail
   - GND

2. **Power Distribution**: Multiple 16-pin IDC headers for Eurorack modules
   - Standard Eurorack pinout (keyed)
   - Proper decoupling capacitors per header
   - LED indicators for each rail

3. **Protection**: Per-rail protection components
   - Reverse polarity protection
   - Overcurrent indication

## Key Design Features

- **JLCPCB compatibility**: All parts selected for JLCPCB SMT assembly
- **Screw terminal input**: Easy connection to USB-PD power supply
- **Multiple module support**: 8-12 module connections per board
- **Status LEDs**: Visual confirmation of power status

## Documentation Language

**All documentation must be written in English.** This includes:
- Circuit diagrams and annotations
- Technical specifications
- README files
- Code comments
- Commit messages

Use English for all text to ensure international accessibility and collaboration.

## URL Reference Guidelines

When the user provides URLs starting with `http://localhost:3333/pj/zudo-bus/` or `http://zudobus.localhost:3333/pj/zudo-bus/` in the conversation:

- **DO NOT fetch the URL** - These are local documentation URLs served by Docusaurus
- **Instead, find and read the corresponding markdown file** in the `/doc/` directory
- Map URLs to file paths following Docusaurus routing (note: `/pj/zudo-bus/` is the base path)
- Use the Read tool to access the actual markdown source files

## File Types

- `.md` files contain technical specifications and circuit diagrams in text format
- No code compilation or testing is required - this is a hardware design project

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
1. Update `doc/docs/overview/circuit-diagrams.mdx` with new connections
2. Update `doc/docs/overview/bom.md` if components change
3. Commit both files together with descriptive message

### KiCad Schematic Tweak Skill

**Location**: `~/.claude/skills/kicad-sch-tweak/`

This skill provides detailed guidance for programmatic KiCad schematic editing. **Improve this skill with each schematic editing session:**

1. After each diagram step, review what worked and what didn't
2. Update the skill's `SKILL.md` or `references/` with new learnings
3. Add examples of successful patterns (wire coordinates, label positioning, etc.)
4. Document any edge cases or gotchas discovered

The goal is to eventually enable reliable programmatic schematic generation for repetitive tasks (e.g., adding labels to 8 IDC headers).
