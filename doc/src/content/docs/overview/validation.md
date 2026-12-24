---
title: "Validation of the connector and component revision"
---

Use the r5 package reports to check the current board. Its ERC, zone-refilled DRC and parity checks report zero findings. Pull requests repeat every check below plus the [case-fit screen](/docs/overview/case-fit/). The following table records the historical r3 baseline under KiCad 10.0.8. These checks cover design-file consistency and geometry; they do not replace bench or physical cable testing.

The documentation production build and all 20 skill-format checks pass. Three isolated validator tests confirm rejection of a wrong header net, a corrupted source hash and missing part coverage. Run `scripts/test-components.py` with the same KiCad Python to repeat them.

| Check                               | Result                                                                                |
| ----------------------------------- | ------------------------------------------------------------------------------------- |
| Schematic ERC                       | Zero violations                                                                       |
| PCB DRC with freshly refilled zones | Zero violations                                                                       |
| Unconnected PCB items               | Zero                                                                                  |
| Schematic/PCB parity                | Zero findings                                                                         |
| Component inventory                 | 17 purchasing parts, 49 placements, four test pads, ten mounting holes                |
| Power-path regression               | `scripts/check-power-path.py`: 27 checks pass      |
| M3 fixing envelopes                 | `scripts/check-mechanical.py`: no violations; covered-track warnings at H2, H3, H5–H9 |
| Header pin map                      | All eight headers: 1–2 -12 V, 3–8 GND, 9–10 +12 V, 11–12 +5 V, 13–14 CV, 15–16 GATE   |

The original PCB reported zero copper-rule violations and zero unrouted items, but 43 schematic-parity findings. Reconciliation corrected the LED references, duplicate mechanical references, connector/FASTON footprint assignments and test-point metadata. Imported unspecified pins were given passive electrical types; the matching reusable libraries were synchronized. Electrical connections were retained except for the intentional connector pin-number reversal, which preserves physical net locations.

## Repeatable checks

Use KiCad's Python environment, which supplies `pcbnew`. On macOS with the standard KiCad application installation:

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/components.py --check
kicad-cli sch erc --exit-code-violations --format json -o __inbox/erc.json zudo-bus.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations --format json -o __inbox/drc.json zudo-bus.kicad_pcb
```

Create `__inbox/` first if it does not exist. On other platforms, use the Python executable that can import the installed KiCad `pcbnew` module. KiCad CLI must also be on PATH.

The component validator checks schematic-to-PCB values, footprint IDs and every connected pad; unique PCB references; expected purchasing coverage; the explicit Eurorack pin map; connector drill sizes; source-PDF hashes; page locator bounds; related-part references; and drift in all generated skill and documentation artifacts. To regenerate after reviewed edits, use `scripts/components.py --write`, then review the diff and rerun `--check`.

The component skills are also discoverable through `.agents/skills`, a repository-relative symlink to `.claude/skills`.

Build documentation with `pnpm install --frozen-lockfile` and `pnpm build` in the repository root. Component skills can be checked with the skill-creator validator. Keep `hardware_tested` false until the [bench acceptance sequence](/docs/overview/bench-acceptance/) has supporting measurements.
