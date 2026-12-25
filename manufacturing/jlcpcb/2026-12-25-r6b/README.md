# zudo-bus prototype order files

Read ORDER-NOTES.md before checkout. This is an untested prototype package.

Upload to JLCPCB:
- PCB: pcb/zudo-bus-gerbers.zip
- Assembly BOM: pcb/bom.csv
- Assembly placements: pcb/cpl.csv

The outer ZIP is a handoff bundle, not a Gerber upload. Assembly includes all
59 fitted parts (16 purchasing lines). Review connector soldering, land-pattern
caveats and every vendor placement preview.
Ready for a prototype order with the options in ORDER-NOTES.md. No order has been placed.

Q1 includes the vendor-table +270-degree JLCPCB correction (native 270 to
CPL 180 degrees). Do not rotate Q1 another 270 degrees after uploading this CPL.

Q2 includes the vendor-table +270-degree JLCPCB correction (native 90 to
CPL 0 degrees). Do not rotate Q2 another 270 degrees after uploading this CPL.

Q3 includes the vendor-table +270-degree JLCPCB correction (native 270 to
CPL 180 degrees). Do not rotate Q3 another 270 degrees after uploading this CPL.

Checks and previews are included. No electrical/thermal qualification or
physical case-fit test is claimed. SHA256SUMS covers every packaged file.
