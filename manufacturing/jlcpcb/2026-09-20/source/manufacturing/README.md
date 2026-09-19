# Manufacturing exports

Use the dated package in `jlcpcb/2026-09-20/`, not the historical files under `jlcpcb-order-snapshots/`. Read `ORDER-NOTES.md` before checkout. The package contains fabrication Gerbers/drills, an all-fitted-parts BOM/CPL, source snapshots, checks and a separate JLC3DP resin-cover file.

The reference workflow informed the dated snapshot, independent verification, preview and checksum structure. All data is generated from this repository's working tree. Uncommitted PCB changes are included and identified by hashes; the working design is not rewritten.

## Rebuild into a new dated folder

Use KiCad 10 and a Python environment that can import its `pcbnew` module:

```sh
/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3 scripts/export-jlcpcb.py manufacturing/jlcpcb/NEW-RELEASE
```

The exporter requires the local KiCad BOM conversion skill's `convert_to_jlcpcb.py`; supply `--converter PATH` on another workstation. Only its BOM conversion is used. CPL conversion preserves KiCad's exported Cartesian Y coordinate in accordance with the current vendor guide, instead of using the older helper's second Y reflection.

Install `manufacturing/requirements.txt` in an isolated Python environment, then run:

```sh
python scripts/verify-jlcpcb.py manufacturing/jlcpcb/NEW-RELEASE --package
```

The exporter refuses to overwrite an existing folder. Independent verification checks source/snapshot hashes, fitted identities, coordinates, rotations, pad nets, exclusions, ERC/DRC, ZIP contents, Gerber parsing, board dimensions, edge slots and cover mesh. It renders the actual Gerbers before creating the handoff ZIP and SHA256SUMS. Review both rendered sides before ordering. Current configured DRC checks do not establish full vendor DFM acceptance.

The fitted cover assembly STEP is supplied separately. Source snapshots include local symbol/footprint libraries and datasheets but omit PCB 3D model assets. Regenerate the cover and its fit report if the PCB changes before a later release.
