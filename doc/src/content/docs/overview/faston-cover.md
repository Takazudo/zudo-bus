---
title: "Cover for the four unused FASTON terminals"
---

**This cover is for r2–r4 only.** r5 has no FASTON terminals and no edge slots.

Version 2 is a **single-piece slide-on cover for JLC3DP resin printing**. Its hollow interior has no dividing walls. Two integral rails engage the existing PCB edge slots: no screws, separate retaining plate, snap clips or tight clamping.

![Cover aligned with the short edge for horizontal insertion](/models/faston-cover/exploded.png)

## Download

Print **one [cover STL](/models/faston-cover/faston-cover-v2.stl)**, in millimetres at 100% scale.

Also available: [editable cover STEP](/models/faston-cover/faston-cover-v2.step), [fitted reference assembly STEP](/models/faston-cover/faston-cover-fit-assembly.step), and [geometric validation report](/models/faston-cover/fit-report.json). The assembly contains the PCB end and four terminals, not the full board. Parametric source is in `mechanical/faston-cover/`.

The earlier screw-fastened version is superseded. Only the v2 cover is needed.

## How the PCB shape holds it

![Open underside with no internal partitions and two integral rails](/models/faston-cover/underside.png)

Each rail has a narrow web that enters a 2 mm PCB slot. Upper and lower lips overlap the PCB beside that slot, preventing the seated cover from lifting off. The two webs limit sideways movement. An integral end stop contacts the short PCB edge to limit inward travel.

The inward-facing throat remains open: closing it would make the wall collide with the terminals during sliding. The cover is deliberately free to slide back off, without a latch or interference fit.

![Underside showing the rails engaged with the PCB slots](/models/faston-cover/rails.png)

1. Disconnect power and remove cables from P3–P6.
2. Hold the cover beyond the short PCB edge, with its open throat facing the terminals.
3. Align both rail webs with the open slot mouths, and the PCB with the gaps between the upper and lower lips.
4. Slide straight inward, parallel to the board, until the end stop meets the PCB edge. Do not push down from above or force a tight fit.
5. Remove by sliding outward along the same path.

Allow approximately 30 mm of outward travel for installation/removal. This is a loose protective cap, not a locked enclosure: it may slide off when tilted, pulled or vibrated. It shields the upper tabs from above and the outer end, but the inward throat and underside remain open. It does not cover the solder tails or constitute a certified touch-safe or electrical insulation barrier.

## Dimensions and source checks

The source is the local TE 1217754-1 drawing, `components/sources/C305825.pdf` in the r4 order bundle, C-1217754 revision D1, sheet 1. The terminal body is 20.32 mm long, its profile is 8.89 mm above the seating plane, and its metal thickness is 0.77–0.83 mm. Row positions come from the PCB: y=7.72, 15.5, 23.5 and 31.5 mm.

| Feature                                 | Dimension                         |
| --------------------------------------- | --------------------------------- |
| Cover overall, including integral rails | 24.5 × 34.2 × 15.0 mm             |
| Height above PCB top                    | 11.9 mm                           |
| Lowest rail surface below PCB top       | 3.1 mm                            |
| Cavity ceiling above PCB                | 10.3 mm                           |
| Roof                                    | 1.6 mm                            |
| Side/end walls and rail lips            | 1.2 mm                            |
| Rail web within each 2 mm slot          | 1.2 mm; 0.4 mm clearance per side |
| Vertical PCB channel                    | 2.2 mm for a nominal 1.6 mm PCB   |
| Nominal clearance above/below PCB       | 0.3 mm each                       |
| Rail engagement in the PCB slots        | 9 mm                              |
| Rail start from the closed slot end     | 1 mm                              |
| Minimum nominal terminal clearance      | Approximately 0.66 mm             |
| Adjacent mounting-head envelope checked | Diameter 6 mm, height 4 mm        |

These are prototype design allowances, not guaranteed printing tolerances. The exact JLC3DP resin grade remains to be selected. Ask the service to review the 1.2 mm rails/lips and preserve the mating surfaces during support removal. Keep paint and support scars out of the channels. The open interior allows cleaning; there are no sealed cavities.

## Validation and prototype testing

![Transparent cover seated over the terminal models](/models/faston-cover/fitted.png)

The builder checks:

- One valid CAD solid and one connected, watertight STL with consistent winding and positive volume.
- No interference with the PCB or four terminals in the seated position.
- Terminal envelopes expanded by 0.2 mm in x/y and 0.3 mm in height.
- A 30 mm horizontal insertion path at 61 positions, plus continuous conservative swept PCB/terminal envelopes.
- Geometric restraint against lifting and sideways motion, an inward end stop, and unobstructed outward removal.
- Clearance to the adjacent mounting-head envelopes.

The imported connector model needs its seating plane aligned to the drawing. This assembly uses a +5.335 mm z translation to give the correct 8.89 mm installed height; the existing PCB visualization uses zero z offset. The cover task does not alter the PCB or its model offsets.

**Physical fit is untested.** Print one prototype, then check actual PCB thickness, routed slot corners, terminal seating, resin dimensional variation, rail strength, solder clearance and enclosure access. Install only with power disconnected. Electrical and thermal qualification remain outstanding.
