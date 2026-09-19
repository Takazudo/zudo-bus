---
sidebar_position: 3
---

# Integration findings — hardware remains untested

The component review separates manufacturer ratings, fitted topology and board-level evidence. ERC/DRC success is not a load rating or a fault-protection qualification.

| Finding                                                     | Evidence and implication                                                                                              | Required validation                                                                                                                  |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Series rectifiers limit the current budget                  | D2/D4/D6 are 1 A SM4007PL devices, while F1 holds 2 A and F2/F3 hold 1.5 A at 25 C.                                   | Establish safe continuous load and fault-energy coordination, including PSU current limiting and temperatures.                       |
| TVS diodes precede the board fuses                          | D1/D3/D5 connect directly to raw input nets. A shorted TVS bypasses the board PTC.                                    | Verify upstream protection, wiring and fault current. Do not claim the local PTC interrupts a TVS short.                             |
| Clamp voltage is not downstream absolute-maximum compliance | SMF12CA clamps at 19.9 V at its specified pulse current; SMF5.0CA clamps at 9.2 V.                                    | Compare residual transients with actual module ratings and source impedance. The old “safe for 15–18 V devices” claim was incorrect. |
| LDO/ceramic stability is unverified                         | AMS1117's stability text specifies 22 uF solid tantalum, while C2 is X5R ceramic.                                     | Scope startup and load steps across temperature; establish required capacitance/ESR or revise the circuit separately.                |
| Usable 5 V is below nominal source voltage                  | LDO mode includes D7 and F4 losses; external mode includes F3, D6, D8 and F4.                                         | Measure minimum delivered voltage at a connector under both modes and actual loads.                                                  |
| Regulator thermal capacity is unknown                       | At 12 V input, 5 V output and 0.3 A, idealized dissipation is 2.1 W. Actual input is affected by the protection path. | Measure input/output current and enclosure temperatures; withdraw the old untested 300 mA board rating.                              |
| LED resistor margin needs checking                          | 1 kohm / 125 mW parts dissipate about 100 mW at a nominal 10 V resistor drop.                                         | Use worst-case rail voltage, LED forward voltage, resistance tolerance and thermal derating.                                         |
| Exact mechanical matches need prototypes                    | D5 uses an FL-named footprint for a SOD-123 part; FASTON uses a custom footprint.                                     | Check actual land dimensions, drill fit, polarity and solder-joint quality against the saved drawings.                               |
| JP1 shunt is missing from purchasing selection              | C49257 identifies the header, not a selected removable shunt.                                                         | Select a rated 2.54 mm mating shunt before ordering a complete assembly.                                                             |

## Bench acceptance sequence

The footprint comparison also found existing land-pattern differences to review with assembly: F1812 uses 1.41 × 3.50 mm pads with a 2.29 mm inner gap, while the 2025 BHFUSE drawing recommends 1.78 × 3.15 mm pads with a 3.45 mm inner gap. P1/P2 use 1.30 mm holes against a 1.20 mm drawing recommendation, and JP1 uses 1.20 mm against 1.0 mm. The custom FASTON footprint's 5.08 mm tail pitch and 1.40 mm drills match its drawing. These findings are recorded individually; the socket revision does not redesign the other land patterns.

1. With power removed, inspect polarity and solder joints, verify continuity from every connector pair to its intended rail, and check isolation between rails. Check the cable separately; a keyed housing does not prove correct cable wiring.
2. Start with a current-limited supply and no modules. Check TP1–TP6, the final connector rails, LED polarity and idle current.
3. Test JP1 open, LDO and external selections with each source separately and both sources present. Measure source backfeed and voltage drop.
4. Increase known loads within a reviewed component-current budget. Measure temperatures of U1, diodes, PTCs, terminals and traces in the intended enclosure. Scope regulator startup and load-step behavior.
5. Test protection using controlled fault fixtures and the intended PSU. Establish transient residual voltage, thermal limits, PTC trip/recovery and upstream response to a TVS-side fault before connecting valuable modules.
6. Record instruments, supply limits, loads, temperature, cable/connector samples and results. Update each affected component's open checks only when evidence exists.

## Reusable records

Each purchased part has `.claude/skills/component-cNNN/SKILL.md` and `record.json`, with a matching human page under this category. `components/review-notes.json` holds maintained research, `components/sources.json` identifies hash-checked local manufacturer PDFs, and `components/placements.json` captures the fitted pin/net/geometry inventory. The generated records explicitly retain `hardware_tested: false`.

Use the component skill for the part being changed and load the related parts it names. Run the validator after edits; regenerating a catalog is not a substitute for reviewing changed connections.
