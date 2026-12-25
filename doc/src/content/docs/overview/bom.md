---
title: Bill of Materials
---

Generated from the fitted schematic and PCB. Component research, exact pin maps and open checks are in the [component catalog](/docs/components/).

**16 purchasing parts / 59 purchased placements**, plus four fabricated test pads and twelve mounting holes. Hardware remains untested.

| LCSC                                           | Manufacturer part | Quantity | References                                                                                                                                     |
| ---------------------------------------------- | ----------------- | -------: | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| [C8465](/docs/components/records/c8465/)       | WJ500V-5.08-2P    |        4 | P1, P2, P7, P8                                                                                                                                 |
| [C14663](/docs/components/records/c14663/)     | CC0603KRX7R9BB104 |       24 | C101, C102, C103, C104, C105, C106, C107, C108, C109, C110, C111, C112, C201, C202, C203, C204, C205, C206, C207, C208, C209, C210, C211, C212 |
| [C15850](/docs/components/records/c15850/)     | CL21A106KAYNNNE   |        3 | C1, C3, C4                                                                                                                                     |
| [C16072](/docs/components/records/c16072/)     | AO4407A           |        1 | Q1                                                                                                                                             |
| [C17520](/docs/components/records/c17520/)     | 0805W8F2201T5E    |        2 | R1, R2                                                                                                                                         |
| [C17630](/docs/components/records/c17630/)     | 0805W8F3300T5E    |        1 | R3                                                                                                                                             |
| [C25804](/docs/components/records/c25804/)     | 0603WAF1002T5E    |        3 | R4, R5, R6                                                                                                                                     |
| [C87410](/docs/components/records/c87410/)     | AO4468            |        1 | Q2                                                                                                                                             |
| [C125106](/docs/components/records/c125106/)   | LTST-C230KGKT     |        1 | LED2                                                                                                                                           |
| [C125107](/docs/components/records/c125107/)   | LTST-C230KRKT     |        1 | LED1                                                                                                                                           |
| [C125109](/docs/components/records/c125109/)   | LTST-C230TBKT     |        1 | LED3                                                                                                                                           |
| [C260889](/docs/components/records/c260889/)   | BZT52C15S-7-F     |        1 | D9                                                                                                                                             |
| [C347462](/docs/components/records/c347462/)   | AO4409            |        1 | Q3                                                                                                                                             |
| [C353317](/docs/components/records/c353317/)   | SMF12CA           |        2 | D1, D3                                                                                                                                         |
| [C908214](/docs/components/records/c908214/)   | SMF5.0CA          |        1 | D5                                                                                                                                             |
| [C4749189](/docs/components/records/c4749189/) | DW254P-2X8-L0     |       12 | J101, J102, J103, J104, J105, J106, J107, J108, J109, J110, J111, J112                                                                         |

## Assembly and additional items

- J101–J112 use DEALON DW254P-2X8-L0 (C4749189), a shrouded right-angle header. JLCPCB lists wave-solder assembly. Accept that process for a prototype and inspect the housings on arrival.
- P1/P2 (left end) and P7/P8 (right end) are the same through-hole screw terminal. Feed one end only. JLCPCB Standard assembly fits these through-hole parts together with the SMD parts.
- LED1–LED3 are reverse-mount LEDs. They sit on the component side and shine through cutouts in the board.
- Cables, legs, screws and washers are not counted among fitted purchasing parts. Print twelve [mounting legs](/docs/overview/mounting-legs/) and use twelve M3 × 5 mm screws with heads of 6 mm or less.
- The repository CSV is a purchasing inventory, not an upload file. Order from the released package on the [order page](/docs/overview/ordering/).

## Power path

Each rail runs input terminal → reverse-polarity MOSFET (Q1 AO4407A, Q2 AO4468, Q3 AO4409) → protected rail with TVS (D1, D3, D5) and 10 µF (C1, C3, C4). Overcurrent protection is the zudo-pd source (PD15 PTCs, PD20 latched OC); the bus has no fuse. R1–R2 are 2.2 kohm 0805 (C17520) and R3 is 330 ohm (C17630). No board current rating is inferred from component nominal ratings.
