# Bill of Materials

Generated from the fitted schematic and PCB. Component research, exact pin maps and open checks are in the [component catalog](../components/catalog.md).

**17 purchasing parts / 49 purchased placements**, plus four fabricated test pads and ten mounting holes. Hardware remains untested. Historical order snapshots are not manufacturing outputs for this revision.

| LCSC                                            | Manufacturer part | Quantity | References                                                                                     |
| ----------------------------------------------- | ----------------- | -------: | ---------------------------------------------------------------------------------------------- |
| [C2286](../components/records/c2286.md)         | KT-0603R          |        1 | LED1                                                                                           |
| [C8465](../components/records/c8465.md)         | WJ500V-5.08-2P    |        2 | P1, P2                                                                                         |
| [C14663](../components/records/c14663.md)       | CC0603KRX7R9BB104 |       16 | C101, C102, C103, C104, C105, C106, C107, C108, C201, C202, C203, C204, C205, C206, C207, C208 |
| [C15850](../components/records/c15850.md)       | CL21A106KAYNNNE   |        3 | C1, C3, C4                                                                                     |
| [C16072](../components/records/c16072.md)       | AO4407A           |        1 | Q1                                                                                             |
| [C17520](../components/records/c17520.md)       | 0805W8F2201T5E    |        2 | R1, R2                                                                                         |
| [C25623](../components/records/c25623.md)       | 0805W8J0102T5E    |        1 | R3                                                                                             |
| [C25804](../components/records/c25804.md)       | 0603WAF1002T5E    |        3 | R4, R5, R6                                                                                     |
| [C87410](../components/records/c87410.md)       | AO4468            |        1 | Q2                                                                                             |
| [C260889](../components/records/c260889.md)     | BZT52C15S-7-F     |        1 | D9                                                                                             |
| [C305825](../components/records/c305825.md)     | 1217754-1         |        4 | P3, P4, P5, P6                                                                                 |
| [C347462](../components/records/c347462.md)     | AO4409            |        1 | Q3                                                                                             |
| [C353317](../components/records/c353317.md)     | SMF12CA           |        2 | D1, D3                                                                                         |
| [C908214](../components/records/c908214.md)     | SMF5.0CA          |        1 | D5                                                                                             |
| [C4749189](../components/records/c4749189.md)   | DW254P-2X8-L0     |        8 | J101, J102, J103, J104, J105, J106, J107, J108                                                 |
| [C5382145](../components/records/c5382145.md)   | NCD1608A1         |        1 | LED3                                                                                           |
| [C19171392](../components/records/c19171392.md) | YLED0603YG        |        1 | LED2                                                                                           |

## Assembly and additional items

- J101–J108 use DEALON DW254P-2X8-L0 (C4749189), replacing C5383092 and the custom printed shrouds. JLCPCB lists wave-solder assembly; confirm the process against the manufacturer drawing before ordering.
- P1/P2 screw terminals and P3–P6 FASTON tabs are through-hole parts. Agree the actual assembly service or hand-assembly scope with the vendor.
- Cables, screws, standoffs and washers are not counted among fitted purchasing parts. Covered copper lies inside the M3 washer envelope at H2, H3 and H5–H9; use insulating washers there (see the mechanical review).
- The repository CSV is a purchasing inventory, not a released JLCPCB manufacturing package. Re-export and review Gerbers, drill files, BOM and placement files after resolving the [integration findings](../components/integration.md).

## Power path (r3)

Each rail runs input terminal → reverse-polarity MOSFET (Q1 AO4407A, Q2 AO4468, Q3 AO4409) → protected rail with TVS (D1, D3, D5) and 10 µF (C1, C3, C4). Overcurrent protection is the zudo-pd source (PD15 PTCs, PD20 latched OC); the bus PTCs of the r3 draft, F1–F3, were dropped because their resistance broke the 0.20 V drop budget and their 2 A hold could not act first. The local AMS1117 +5 V mode, JP1, F4, U1, C2 and the SM4007PL/SS14 diodes are removed. R1–R2 are 2.2 kohm 0805 (C17520); R3 stays 1 kohm (C25623). No board current rating is inferred from component nominal ratings.
