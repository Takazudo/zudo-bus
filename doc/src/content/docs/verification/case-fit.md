---
title: 'Case fit'
description: 'Calculated clearances in both 40HP zudo-case versions.'
sidebar_position: 2
---

**r7 fits both 40HP zudo-case versions in the calculated check, component side down on 18 mm legs.** No board has been placed in a real case yet. The check uses nominal CAD dimensions and assumed plug, wire, screw and tape sizes.

## Fit the board before the rail frame

The board is 212 × 46 mm and the space between the side walls is 226.4 mm. The bases of the two end legs stand 1.5 mm out of the board, so the assembly is 215 mm long. Once the rail frame is in, its side frames cover the ends of the board, so put the board in first. The [printed legs](https://zudo-bus.zudolab.dev/docs/build/mounting-legs/) stick to the case floor. No drilling is needed.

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

Two boards are placed in each case, one per row. Each is also checked turned by 180°. The tape under the legs may be 0 to 1 mm thick. The table gives the worse value.

| Clearance                             |     Printed 5 mm | Metal R15 |
| ------------------------------------- | ---------------: | --------: |
| Board edge to side wall               |           7.2 mm |    7.2 mm |
| Leg base to side wall                 |           5.7 mm |    5.7 mm |
| Screw terminal to case floor          |           3.8 mm |    3.8 mm |
| Screw heads and leads to side frame   |           4.4 mm |    4.4 mm |
| Closest plug to floor bracket         | more than 5.7 mm |    2.7 mm |
| Between facing plugs of two boards    |            79 mm |     23 mm |
| Leg pole to header plastic, all holes |           0.6 mm |    0.6 mm |

**The tightest place in the case is one plug in the metal version.** It is the outward-facing plug nearest the end without MOSFETs: J112 or J106. There are 17.7 mm between its header mouth and the floor bracket. Use a low-profile IDC socket there, move the board towards the case centre, or leave that port empty.

The check allows 28 × 15 mm for every plug, measured from the header mouth, and 15 mm for wires in front of each screw terminal. Measure your own cables, especially plugs with a strain relief. Ribbon that leaves upward past the board edge is not modelled.

Run it again after changing the board, the leg or `mechanical/case-fit.json`:

```sh
/usr/bin/python3 scripts/check-case-fit.py
```
