# Eurorack Bus Board (zudo-bus)

A bus board for distributing power from USB-PD power supply to Eurorack modular synthesizer modules.

## Documentation

**Documentation:** <https://zudo-bus.zudolab.dev/>

The site uses [zudo-circuit-doc](https://github.com/Takazudo/zudo-circuit-doc)
and the default [zudo-doc](https://github.com/zudolab/zudo-doc) theme.

- [What zudo-bus is](https://zudo-bus.zudolab.dev/docs/overview/introduction/)
- [Order, print and wire](https://zudo-bus.zudolab.dev/docs/build/)
- [Component evidence](https://zudo-bus.zudolab.dev/docs/components/)
- [Interactive 3D assembly](https://zudo-bus.zudolab.dev/docs/assembly/)

Run `pnpm install --frozen-lockfile --strict-peer-dependencies` and `pnpm dev`
from the repository root to edit the site locally. Read
[`doc/AUTHORING.md`](doc/AUTHORING.md) before adding or moving a page.

## Project Overview

### Design Goals

Bus board for distributing power from zudo-pd USB-PD power supply to Eurorack modules.

- **Input**: The same screw terminals at both ends (+12V, -12V, +5V, GND); feed one end only
- **Output**: Multiple 16-pin IDC headers (Eurorack standard)
- **Size**: 212 × 46 mm, hangs component side down on printed legs across the 40HP [zudo-case](https://github.com/Takazudo/zudo-case)
- **Capacity**: 12 module connections; electrical load limits remain subject to validation
- **Indicators**: LED status for each power rail, visible from the back

### Features

1. **Screw Terminal Input** - Easy connection from USB-PD power supply
2. **Multiple IDC Headers** - Standard Eurorack 16-pin connectors
3. **Per-Rail Protection** - Reverse-polarity MOSFET and TVS on each rail; the supply must provide overcurrent protection
4. **Visual Feedback** - LED indicators for power status
5. **JLCPCB Assembly** - Every part has an LCSC number; confirm stock and process before ordering

## Repository Structure

- `/doc/` - zudo-circuit-doc documentation site **<- Main documentation**
- `/components/` - Reviewed component facts, purchasing BOM, fitted pin maps and hashed source PDFs
- `/.claude/skills/component-*/` - Reusable skills for all 16 purchasing parts and board features
- `/mechanical/adhesive-leg/` - 3D-printed mounting leg, STL and STEP
- `/scripts/components.py` - Generate or verify the skills, catalog and BOM against the KiCad files
- `/__inbox/` - Working directory (gitignored, temporary files)

The current connector is DEALON DW254P-2X8-L0 / C4749189. Start with the [component catalog](doc/src/content/docs/components/catalog/index.mdx) and [unresolved integration findings](doc/src/content/docs/components/integration/index.mdx). This revision has not been bench tested.

## Related Projects

- [zudo-pd](https://github.com/Takazudo/zudo-pd) - USB-PD power supply that powers this bus board

## License

This project is open source. Hardware design files are free to use and modify.
