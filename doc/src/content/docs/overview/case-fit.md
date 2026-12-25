---
title: 'Case fit'
sidebar_position: 9
---

**r6 fits both 40HP zudo-case versions in the calculated check, lying flat across the width.** No board has been placed in a real case yet. The check uses nominal CAD dimensions and assumed plug and wire sizes.

## Fit the board before the rail frame

The board is 220 × 46 mm and the space between the side walls is 226.4 mm. Once the rail frame is in, its side frames cover the ends of the board, so put the board in first. Neither case has mounting holes for the bus board. Mark and drill them, or use adhesive standoffs, with 6 mm of space under the board.

## Case dimensions used

Values are nominal, in mm, from the zudo-case CAD at commit `baf58f4` for the [metal case](https://zudo-case.zudolab.dev/docs/metal-case/) and the [printed 5 mm case](https://zudo-case.zudolab.dev/docs/printed-5mm/). X runs across the width, Y runs along the depth and Z points up. X and Y start at the case centre.

| Feature                                          | Printed 5 mm            | Metal R15                     |
| ------------------------------------------------ | ----------------------- | ----------------------------- |
| Space between side walls                         | 226.4                   | 226.4                         |
| Floor surface height                             | 5                       | 1.5                           |
| Lower edge of the side frame                     | 33                      | 29.5                          |
| Floor brackets, beyond 92.2 from the centre in X | Y 17–33 and 118.5–134.5 | Y 87–103                      |
| Centre nut, beyond 109.2 in X                    | none                    | Y up to 4.6, height 13.5–21.5 |
| Board centres used in the check                  | Y +76 and −76           | Y +48 and −48                 |

## Calculated clearances

Two boards are placed in each case, one per row. Each is also checked turned by 180°.

| Clearance                          |     Printed 5 mm | Metal R15 |
| ---------------------------------- | ---------------: | --------: |
| Board edge to side wall            |           3.2 mm |    3.2 mm |
| Screw terminal to side frame above |           6.4 mm |    6.4 mm |
| Longest leads to case floor        |           3.0 mm |    3.0 mm |
| Closest plug to floor bracket      | more than 3.2 mm |    2.7 mm |
| Between facing plugs of two boards |            79 mm |     23 mm |

**The tightest place is one plug in the metal case.** It is the outward-facing plug nearest the end without MOSFETs: J112 or J106. There are 17.7 mm between its header mouth and the floor bracket. Use a low-profile IDC socket there, move the board towards the case centre, or leave that port empty.

The check allows 28 × 15 mm for every plug, measured from the header mouth, and 15 mm for wires in front of each screw terminal. Measure your own cables, especially plugs with a strain relief. Ribbon that leaves upward is not modelled.

Run it again after changing the board or `mechanical/case-fit.json`:

```sh
/usr/bin/python3 scripts/check-case-fit.py
```
