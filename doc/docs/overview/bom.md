# Bill of Materials

Generated from the fitted schematic and PCB. Component research, exact pin maps and open checks are in the [component catalog](../components/catalog.md).

**19 purchasing parts / 52 purchased placements**, plus six fabricated test pads and ten mounting holes. Hardware remains untested. Historical order snapshots are not manufacturing outputs for this revision.

| LCSC                                            | Manufacturer part | Quantity | References                                                                                     |
| ----------------------------------------------- | ----------------- | -------: | ---------------------------------------------------------------------------------------------- |
| [C2286](../components/records/c2286.md)         | KT-0603R          |        1 | LED1                                                                                           |
| [C2480](../components/records/c2480.md)         | SS14              |        2 | D7, D8                                                                                         |
| [C6187](../components/records/c6187.md)         | AMS1117-5.0       |        1 | U1                                                                                             |
| [C8465](../components/records/c8465.md)         | WJ500V-5.08-2P    |        2 | P1, P2                                                                                         |
| [C14663](../components/records/c14663.md)       | CC0603KRX7R9BB104 |       16 | C101, C102, C103, C104, C105, C106, C107, C108, C201, C202, C203, C204, C205, C206, C207, C208 |
| [C15850](../components/records/c15850.md)       | CL21A106KAYNNNE   |        1 | C1                                                                                             |
| [C25623](../components/records/c25623.md)       | 0805W8J0102T5E    |        3 | R1, R2, R3                                                                                     |
| [C45783](../components/records/c45783.md)       | CL21A226MAQNNNE   |        1 | C2                                                                                             |
| [C49257](../components/records/c49257.md)       | 2.54-1\*3P针      |        1 | JP1                                                                                            |
| [C64898](../components/records/c64898.md)       | SM4007PL          |        3 | D2, D4, D6                                                                                     |
| [C305825](../components/records/c305825.md)     | 1217754-1         |        4 | P3, P4, P5, P6                                                                                 |
| [C353317](../components/records/c353317.md)     | SMF12CA           |        2 | D1, D3                                                                                         |
| [C883150](../components/records/c883150.md)     | BSMD1812-110-33V  |        1 | F4                                                                                             |
| [C883154](../components/records/c883154.md)     | BSMD1812-150-33V  |        2 | F2, F3                                                                                         |
| [C908214](../components/records/c908214.md)     | SMF5.0CA          |        1 | D5                                                                                             |
| [C960026](../components/records/c960026.md)     | BSMD1812-200-30V  |        1 | F1                                                                                             |
| [C4749189](../components/records/c4749189.md)   | DW254P-2X8-L0     |        8 | J101, J102, J103, J104, J105, J106, J107, J108                                                 |
| [C5382145](../components/records/c5382145.md)   | NCD1608A1         |        1 | LED3                                                                                           |
| [C19171392](../components/records/c19171392.md) | YLED0603YG        |        1 | LED2                                                                                           |

## Assembly and additional items

- J101–J108 use DEALON DW254P-2X8-L0 (C4749189), replacing C5383092 and the custom printed shrouds. JLCPCB lists wave-solder assembly; confirm the process against the manufacturer drawing before ordering.
- P1/P2 screw terminals, P3–P6 FASTON tabs and JP1 are through-hole parts. Agree the actual assembly service or hand-assembly scope with the vendor.
- Select a compatible rated 2.54 mm shunt for JP1 separately; C49257 is the header only. Cables, screws, standoffs and the shunt are not counted among fitted purchasing parts.
- The repository CSV is a purchasing inventory, not a released JLCPCB manufacturing package. Re-export and review Gerbers, drill files, BOM and placement files after resolving the [integration findings](../components/integration.md).

## Corrected part details

C2 is CL21A226MAQNNNE. R1–R3 are 0805W8J0102T5E, 1 kohm / 5% / 125 mW in 0805. U1 explicitly carries C6187. F4 is after JP1; TP5 is before F4. TVS diodes are connected to the raw input side of F1–F3. No board current rating or regulator stability guarantee is inferred from component nominal ratings.
