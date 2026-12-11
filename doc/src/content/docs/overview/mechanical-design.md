---
title: "Mechanical Design"
---

# Mechanical Design

The board outline spans **203 × 39 mm**, from x=-3 to 200 mm and y=0 to 39 mm. The shroud-related recesses along both long edges have been filled. The two existing 10 × 2 mm slots at the right end are retained for the separate terminal/mechanical arrangement. Ten existing M3 mounting holes retain their positions and now have unique H1–H10 references.

## Shrouded connector layout

J101–J104 face the lower long edge; J105–J108 face the upper long edge. Connector origins and hole centres retain their existing positions. DEALON DW254P-2X8-L0 provides the molded shroud; no printed socket housing is required. The old shroud construction rectangles on User.1 have been removed.

The manufacturer drawing specifies 27.94 mm nominal body length for 16 pins, 2.54 mm row/pin pitch, 0.64 mm square pins and diameter 1.02 mm PCB holes. The housing sits over the board and projects slightly beyond the straight edge. The project footprint includes body, key opening, pin-1 marker, stepped courtyard and supplier STEP model. The STEP model is a visual aid; the [drawing and component record](/docs/components/records/c4749189/) control dimensions.

In r3, TP5 was removed with the +5 V selector; TP1–TP3 sit on the protected rails beside their MOSFETs.

## Physical verification still required

A [one-piece resin cover for the four unused FASTON terminals](/docs/overview/faston-cover/) is available as a prototype, with STL downloads and fit-check results. Integral rails slide into the retained edge slots; no screws or separate retaining plate are needed.

![KiCad view of the new outward-facing shrouded connectors](/images/connector-revision.png)

- Mate a real keyed IDC cable and verify red-stripe/-12 V orientation and full seating.
- Check cable bend radius, connector overhang, enclosure walls and mounting hardware at both edges.
- Confirm the soldering process against DEALON's stated temperature/time limit.
- Check drill fit and solder joints on a prototype, including the retained custom FASTON footprint.

Automated PCB checks establish geometry and connectivity constraints; they do not establish fit with an unspecified enclosure or cable.
