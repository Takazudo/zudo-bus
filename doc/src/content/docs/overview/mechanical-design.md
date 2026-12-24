---
title: "Mechanical Design"
---

The board is a plain rectangle of **220 × 42 mm**, 1.6 mm thick. It is sized to lie flat across the 40HP zudo-case; the [case fit](/docs/overview/case-fit/) page has the dimensions and clearances.

- **Headers:** J101–J106 face the lower long edge and J107–J112 the upper one, at 30 mm pitch.
- **Screw terminals:** P1/P2 at the left end and P7/P8 at the right end. P1 and P7 take wires from the upper long edge, P2 and P8 from the lower one. No wire leaves over the short edges, where only 3.2 mm remain to the case wall.
- **Fixings:** twelve M3 holes. H1 and H12 are 5.5 mm from the short edges on the centre line. H2–H11 sit in pairs between the headers.

## Shrouded connector layout

DEALON DW254P-2X8-L0 provides the molded shroud; no printed socket housing is required.

The manufacturer drawing specifies 27.94 mm nominal body length for 16 pins, 2.54 mm row/pin pitch, 0.64 mm square pins and diameter 1.02 mm PCB holes. The housing sits over the board and projects about 0.5 mm beyond the edge. The project footprint includes body, key opening, pin-1 marker, stepped courtyard and supplier STEP model. The STEP model is a visual aid; the [drawing and component record](/docs/components/records/c4749189/) control dimensions.

TP1–TP3 sit on the protected rails beside their MOSFETs. TP6 is ground.

## Physical verification still required

The [FASTON cover](/docs/overview/faston-cover/) belongs to r2–r4 and does not fit r5.

- Mate a real keyed IDC cable and verify red-stripe/-12 V orientation and full seating.
- Check cable bend radius, connector overhang, enclosure walls and mounting hardware at both edges.
- Confirm the soldering process against DEALON's stated temperature/time limit.
- Check drill fit and solder joints on a prototype.
- Try M3 washers between fitted headers. The calculated margin to the header body is only 0.01 mm.

Automated PCB checks establish geometry and connectivity constraints; they do not establish fit with a real case or cable.
