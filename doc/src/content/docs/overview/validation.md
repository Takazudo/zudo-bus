---
title: 'Design-file validation'
---

**All automated checks pass on r7.** They cover design-file consistency and geometry. They do not replace [bench](/docs/overview/bench-acceptance/) or physical cable tests. Every pull request repeats them.

| Check                                                            | r7 result                                                                                                                                                                                                 |
| ---------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Schematic ERC                                                    | Zero violations                                                                                                                                                                                           |
| PCB DRC with freshly refilled zones                              | Zero violations at JLCPCB's 2 oz limits: 0.16 mm track and gap, 0.254 mm via ring. One scoped rule allows 0.25 mm of copper clearance at the LED cutouts.                                                 |
| Unconnected PCB items                                            | Zero                                                                                                                                                                                                      |
| Schematic/PCB parity                                             | Zero findings                                                                                                                                                                                             |
| Component inventory                                              | 16 purchasing parts, 59 placements, four test pads, twelve mounting holes                                                                                                                                 |
| Power path (`check-power-path.py`)                               | All 34 checks pass                                                                                                                                                                                        |
| M3 fixing envelopes (`check-mechanical.py`)                      | No copper or plastic inside the legs or the allowed hardware.                                                                                                                                             |
| Silkscreen (`check-silkscreen.py`)                               | Every fitted part and test pad has a readable label clear of pads, holes, screws and other parts. Rail names match their pads. All 24 −12 V stripes and the LED voltages match the netlist on both faces. |
| Placement angles (`verify-jlcpcb.py`)                            | Q1 180°, Q2 0°, Q3 180° after the recorded correction                                                                                                                                                     |
| Printed leg (`mechanical/adhesive-leg/verify.py`)                | One closed solid, twelve on the plate, screw hole equal to the print-tested polygon                                                                                                                       |
| [Case fit](/docs/overview/case-fit/) (`check-case-fit.py`)       | Clear in both 40HP cases, component side down on the legs. The tightest gap to the case is 2.7 mm.                                                                                                        |
| [Power budget](/docs/overview/power-budget/) (`power-budget.py`) | PD15 and PD20 stay within 200 mV of bus loss from either end                                                                                                                                              |
| Header pin map                                                   | All twelve headers: 1–2 −12 V, 3–8 GND, 9–10 +12 V, 11–12 +5 V, 13–14 CV, 15–16 GATE                                                                                                                      |

The r7 package was exported with KiCad 10.0.9. Its reports are in [`manufacturing/jlcpcb/2026-12-25-r7b/checks`](https://github.com/Takazudo/zudo-bus/tree/main/manufacturing/jlcpcb/2026-12-25-r7b/checks).

## Repeatable checks

Run these from the repository root with KiCad 10. Use the Python that can import KiCad's `pcbnew` module. That is `/usr/bin/python3` on Linux. On macOS it is inside the KiCad application at `Contents/Frameworks/Python.framework/Versions/3.9/bin/python3`.

```sh
pnpm install --frozen-lockfile
mkdir -p __inbox
/usr/bin/python3 scripts/components.py --check
/usr/bin/python3 scripts/check-mechanical.py zudo-bus.kicad_pcb
/usr/bin/python3 scripts/check-silkscreen.py zudo-bus.kicad_pcb
/usr/bin/python3 scripts/check-case-fit.py
uv run mechanical/adhesive-leg/verify.py
python3 scripts/check-power-path.py
kicad-cli sch erc --exit-code-violations --format json -o __inbox/erc.json zudo-bus.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations --format json -o __inbox/drc.json zudo-bus.kicad_pcb
```

`components.py` checks schematic-to-PCB values, footprints and every connected pad. It also checks purchasing coverage, the Eurorack pin map, connector drills, source-PDF hashes and drift in the generated files. After reviewed edits, run it with `--write`, review the diff and run `--check` again.

The [manufacturing guide](https://github.com/Takazudo/zudo-bus/blob/main/manufacturing/README.md) covers the order export and its independent verification. Keep `hardware_tested` false until bench measurements support a change.
