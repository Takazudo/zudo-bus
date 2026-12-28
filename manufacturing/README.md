# Manufacturing exports

Use `jlcpcb/2026-12-25-r7b/` for the current design (twelve headers, screw terminals at both ends, 212 × 46 mm). It is ready for a prototype order: follow its `ORDER-NOTES.md`. **Do not order an older package.** The CPL of r3, r4 and r5 places Q1–Q3 90° wrong; [SUPERSEDED.md](https://github.com/Takazudo/zudo-bus/blob/main/manufacturing/jlcpcb/SUPERSEDED.md) lists every older package. All of them stay immutable. Historical files under `jlcpcb-order-snapshots/` are not current.

`jlcpcb-rotation-corrections.json` records vendor rotation corrections, guarded by part number, footprint, side and native angle. `basis` says where a value comes from: `user-confirmed` in the vendor preview, or `vendor-library-table` from published tables. r6 and r7 record +270° for Q1–Q3 from tables. `population.json` repeats the resulting CPL angles as an independent check. Change the basis once the preview confirms them. Never apply an offset to an already-corrected CPL.

Panel artwork: `scripts/silk-logo.py` draws the back logo from `silkscreen/*.svg`, `scripts/silk-stripes.py` draws the −12 V stripes on both faces, and `scripts/check-silkscreen.py` checks labels. `silkscreen/silk-fixer-policy.json` holds the labels that [zudo-pcb-silk-fixer](https://github.com/Takazudo/zudo-pcb-silk-fixer) must leave in place; use it with `--gap 0.15 --body-gap 0.1`.

The reference workflow informed the dated snapshot, independent verification, preview and checksum structure. All data is generated from this repository's working tree. Uncommitted PCB changes are included and identified by hashes; the working design is not rewritten.

## Rebuild into a new dated folder

Everything needed is declared in this repository; no workstation-local helper is used. On Ubuntu 24.04 (or the cloud container), install KiCad 10 with its stock libraries and the global library tables that `kicad-cli` does not create on its own:

```sh
sudo add-apt-repository -y ppa:kicad/kicad-10.0-releases
sudo apt-get install -y --no-install-recommends kicad kicad-footprints kicad-symbols python3-numpy python3-scipy
scripts/setup-kicad-libraries.sh
```

The exporter first runs `scripts/components.py --check`, which formats generated pages with the documentation's locked Prettier, so also run `pnpm install --frozen-lockfile` at the root (Node 26, pnpm 11.5.2).

On macOS use the KiCad app's Python (`/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/3.9/bin/python3`) instead of `/usr/bin/python3`. Export with a Python that can import `pcbnew`:

```sh
/usr/bin/python3 scripts/export-jlcpcb.py manufacturing/jlcpcb/NEW-RELEASE
```

The BOM conversion is built into the exporter. CPL conversion preserves KiCad's exported Cartesian Y coordinate in accordance with the current vendor guide, without a second Y reflection.

The expected fitted-part count, purchasing lines, outline and board-only exclusions live in `population.json` (`current`). Update it together with `components/bom.csv` when a reviewed revision changes the population; the exporter, verifier and tests read it from there. Archived packages keep their own entries.

Install `requirements.txt` in an isolated Python environment (it pins the trimesh graph backend, NetworkX, and Pillow for comparisons), then run:

```sh
python -m venv .venv && .venv/bin/pip install -r manufacturing/requirements.txt
.venv/bin/python scripts/verify-jlcpcb.py manufacturing/jlcpcb/NEW-RELEASE --package
.venv/bin/python scripts/test-jlcpcb.py manufacturing/jlcpcb/NEW-RELEASE
```

The exporter refuses to overwrite an existing folder. Independent verification checks source/snapshot hashes, fitted identities, coordinates, rotations, pad nets, exclusions, population, ERC/DRC, ZIP contents, Gerber parsing, the board outline and, for r2–r4, the edge slots and cover mesh. The exporter also runs the silkscreen check and the [case-fit screen](https://zudo-bus.zudolab.dev/docs/verification/case-fit/). Verification renders the actual Gerbers before creating the handoff ZIP and SHA256SUMS. ZIP members carry a fixed timestamp so repackaging is byte-reproducible. Review both rendered sides before ordering. Current configured DRC checks do not establish full vendor DFM acceptance.

## Archived packages stay immutable

Released packages are never rewritten. The verifier refuses to write into them; check a copy with `--archived`, which uses the package's own SHA256SUMS and source snapshot instead of the working tree:

```sh
.venv/bin/python scripts/test-archived-packages.py
.venv/bin/python scripts/test-jlcpcb.py manufacturing/jlcpcb/2026-09-20-r2 --archived
```

## Reproducibility check

`population.json` `current.reference_package` names the archived package that a clean export of the current design must reproduce. `scripts/compare-export.py REFERENCE EXPORT` requires every file to match byte-for-byte except these documented differences:

- generator version and dates in Gerber, drill and job headers; ERC/DRC report date, KiCad version and source path; netlist source path, date and tool;
- manifest git commit, KiCad version, refilled-board hash and hashes of export tooling (`source/scripts/`, `source/manufacturing/requirements.txt`, `README.md`, `population.json`) and documentation pages;
- `checks/commands.log`, `checks/negative-tests.log`, `SHA256SUMS`, `source/zudo-bus.kicad_prl`, the refilled `source/zudo-bus.kicad_pcb` (its unrefilled copy must be identical) and the preview SVG/PNG renders;
- documentation pages under `source/doc/`, which the site may revise after a release (each page must still be present);
- Gerber layers whose text differs only in path order or zone-fill vertices must rasterize (25 µm per pixel) with no difference beyond 50 µm of the reference edges.

With KiCad 10.0.8 against r2 (exported with 10.0.0), BOM, CPL, exclusions, positions, drills, masks, paste and F.Cu are identical apart from headers; B.Cu differs by 2 pixels within the edge band; Edge.Cuts and F.Silkscreen differ only in drawing order. `scripts/test-compare-export.py` proves the comparison rejects a changed CPL row, moved copper, a missing layer and an extra BOM line. Set `reference_package` to `null` while the design differs from every archived package, and to the new release once it is archived.

The `PR Checks` workflow (`.github/workflows/pr-checks.yml`) runs all of the above, plus `components.py --check`, the component audit tests, native ERC, zone-refilled DRC with schematic parity and the documentation build, on every pull request to `main`.

Source snapshots include local symbol/footprint libraries and datasheets but omit PCB 3D model assets.
