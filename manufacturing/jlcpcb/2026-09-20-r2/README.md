# zudo-bus prototype order files

Read ORDER-NOTES.md before checkout. This is an untested prototype package.

Upload to JLCPCB:
- PCB: pcb/zudo-bus-gerbers.zip
- Assembly BOM: pcb/bom.csv
- Assembly placements: pcb/cpl.csv

Upload separately to JLC3DP:
- One-piece resin cover: jlc3dp/faston-cover-v2.stl (millimetres, 100% scale)

The outer ZIP is a handoff bundle, not a Gerber upload. Assembly includes all
52 fitted parts (19 purchasing lines). Review connector soldering, existing
land-pattern caveats, all vendor placements and the missing JP1 mating shunt.
Stock, order quantities, final material choices and checkout remain unconfirmed.

U1 includes the user-confirmed +180-degree JLCPCB correction (native 270 to
CPL 90 degrees). Do not rotate U1 another 180 degrees after uploading this CPL.

Checks and previews are included. No electrical/thermal qualification or
physical cover fit test is claimed. SHA256SUMS covers every packaged file.
