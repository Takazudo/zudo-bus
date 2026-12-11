# Offline assembly preview

Run `pnpm previews:3d:generate` after updating the PCB, BOM, models or cover fit report.
Run `pnpm previews:3d:check` to rebuild in memory and compare the full page byte for byte.
The extractor uses Python 3 standard libraries. Run `pnpm test:bus-preview:browser`
with Playwright Chromium installed. Add `--capture` to regenerate the three screenshots in
`doc/public/assets/bus-preview/`. On managed browsers that prohibit local file navigation,
`--fixture` serves the same bytes from Playwright memory with networking disabled. This
separate check does not establish direct file access.

The assembly uses the native board in millimetres, with the top surface at Z = 0,
X right and KiCad Y negated. Copper artwork follows the stored filled polygons, tracks,
vias and pads. The 0.006 mm rendering offset separates each textured face from its
substrate to avoid depth conflicts. It does not represent copper thickness.
The viewer omits silkscreen, plating barrels, solder and mask openings. The color
scheme highlights the conductors. This view cannot establish polarity, clearance,
electrical performance or physical fit.

## Registration and provenance

The source dialog lists every input hash. Each part retains its designator,
manufacturer, MPN, LCSC code, model name, source offset and corrected registration.
The read-only parser and UI adapt [zudo-pd](https://github.com/Takazudo/zudo-pd/tree/01356b8397dfa374002388df7883791248eb1f6c/project/pd-preview)
and its zudo-osc-hole-field predecessor. The bundled Three.js license is in the page.

- For retained project WRLs the basename resolves under `footprints/3dshapes`, independent
  of workstation prefixes. Conversion uses 2.54 mm per WRL unit. These illustrative
  package meshes do not certify exact manufacturer geometry or markings.
- SMD bodies use the package center and lowest vertex, replacing displaced legacy offsets.
  Keep the model Z rotation and the footprint rotation separate. The extraction tests
  check every pad against near-surface vertices and every drilled contact against its tail.
- C8465 uses +2.54 mm local X to center its two tails. C4749189 uses +0.006 mm local Y
  to center both pin rows. The housing overhang is intentional.
- C305825 tail centers at 4.48 and 9.56 mm require −7.02 mm local Y before the
  footprint's +90° rotation. The WRL top is raised to 8.89 mm once, about +5.335 mm.
  The STEP fit assembly is an independent reference and is never added to this scene.
- The cover mesh reverses the print normalization and X-axis half-turn using the
  fit report dimensions. Moving +30 mm in X removes it. Exploded part lift is illustrative.
- The three generic stock packages come from the [KiCad 10.0.0 library](https://gitlab.com/kicad/libraries/kicad-packages3D/-/tree/10.0.0).
  The two diode files are from `Diode_SMD.3dshapes`, and SOIC-8 is from
  `Package_SO.3dshapes`. Original CC BY-SA 4.0 notices and design exception are in
  each STEP header. Run `python3 project/bus-preview/stock_mesh.py` with CadQuery 2.7.0
  to refresh the SHA-bound monochrome triangle cache when these inputs change.
