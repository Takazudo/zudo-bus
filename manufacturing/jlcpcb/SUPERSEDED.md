# Use 2026-12-25-r7b for new orders

Every other package here is a historical record and stays unchanged.

| Package | Do not order because |
| --- | --- |
| `2026-12-25-r7` | Same board, but the back logo sits too close to the edge. |
| `2026-12-25-r6b` | The older, 220 mm long board. Its LEDs and labels are not made for mounting with the back up. |
| `2026-12-25-r6` | As r6b, with the back logo at the top centre. |
| `2026-12-24-r5` | The CPL places Q1, Q2 and Q3 90° wrong. The parts would not match their pads. |
| `2026-12-11-r4` | Same Q1–Q3 placement error. |
| `2026-12-11-r3` | Same Q1–Q3 placement error. Its job file also specifies 35 µm copper. |
| `2026-09-20-r2` | Ordered in September. The design is replaced. |
| `2026-09-20` | The CPL places U1 180° wrong. |

The Q1–Q3 footprint is KiCad's stock SOIC-8. JLCPCB's library draws that package in another orientation, so the CPL needs +270°. r6 and r7 apply it: Q1 180°, Q2 0°, Q3 180°.

r2 applies the user-confirmed 180° correction to U1. Do not apply either correction a second time when uploading.
