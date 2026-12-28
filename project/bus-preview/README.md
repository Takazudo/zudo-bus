# 3D assembly model

`build.mjs` turns the native board into two files for the viewer that zudo-circuit-doc bundles:

- `doc/public/models/zudo-bus.glb`: board, copper, silkscreen and the 59 fitted parts
- `doc/public/models/zudo-bus.stage.json`: layers, scenes and part facts, in the
  [stage definition](https://zudo-circuit-doc.zudolab.dev/docs/model-viewer/stage-definition/) format

After any change to `zudo-bus.kicad_pcb`, refresh the silkscreen artwork and the model:

```sh
/usr/bin/python3 project/bus-preview/silkscreen.py  # Python with KiCad 10's pcbnew
pnpm previews:3d:generate
```

After a BOM or model change alone, only the second command is needed.
Run `pnpm previews:3d:check` to rebuild in memory, compare both files byte for byte and run the
extraction tests. The extractor uses Python 3 standard libraries.

## Browser test

`pnpm test:bus-preview:browser` tests the built site, so run `pnpm build` first. It opens the scenes,
the search, both silkscreen faces and one part link for each package at desktop and phone width.

- `--all-links` opens the links of all 59 parts. It takes several minutes without a GPU.
- `--capture` also refreshes the two pictures in `doc/public/assets/bus-preview/`.
- `ONLY="link to Q"` runs only the checks whose name contains that text.

## Geometry

The model uses millimetres, with the top surface at Z = 0, X right and KiCad Y negated. The root
node scales it to metres for glTF. Copper follows the stored filled polygons, tracks, vias and pads.
The build joins them for each layer, in whole micrometres, then cuts out the drills and cutouts and
clips the result to the outline.

Copper is a flat face 0.035 mm off the board, and silkscreen one at 0.055 mm. These distances set the
drawing order. They do not represent thickness. Plating barrels, solder and mask openings are not
shown, and the colors highlight the conductors. This view cannot establish polarity, clearance,
electrical performance or physical fit.

`silkscreen.py` writes `stock/silkscreen.json`: text, reference fields, graphics and logo
polygons as outlines on a 0.01 mm grid, clipped at solder-mask openings, drills and the
board edge. The cache holds the PCB's SHA-256, and the extractor refuses a cache made from
another board. The model build therefore needs no KiCad. `silkscreen.py --check` redraws the
artwork and compares it; the KiCad job of the PR checks runs it.

The build reads the board size, thickness, parts and revision from the source. The revision in the
title is the `rev` field in the PCB title block. The page repeats the title for readers without
JavaScript, and the browser test compares both.

Flat faces carry no normals, and every placement shares the geometry of its package. This keeps the
model near 5 MB. The build stops above 20 MB, because the host refuses files over 25 MiB.

Use the exact three.js version that `@takazudo/zudo-model-stage` pins. Another version can write
different bytes.

## Links to a part

The pad diagrams on the component records link to `/docs/assembly/?stage-assembly=…#assembly`.
`partLink` in `doc/src/chrome-bindings.tsx` writes the state with `encodeState` from
`@takazudo/zudo-model-stage`. It adds a camera that keeps the part clear of its details card.

## Registration and provenance

The root node of the GLB lists every input hash and the licenses in its `extras`. The parser and the
extractor adapt [zudo-pd](https://github.com/Takazudo/zudo-pd/tree/01356b8397dfa374002388df7883791248eb1f6c/project/pd-preview)
and its zudo-osc-hole-field predecessor.

- For retained project WRLs the basename resolves under `footprints/3dshapes`, independent
  of workstation prefixes. Conversion uses 2.54 mm per WRL unit. These illustrative
  package meshes do not certify exact manufacturer geometry or markings.
- SMD bodies use the package center and lowest vertex, replacing displaced legacy offsets.
  Keep the model Z rotation and the footprint rotation separate. The extraction tests
  check every pad against near-surface vertices and every drilled contact against its tail.
- C8465 uses +2.54 mm local X to center its two tails. C4749189 uses +0.006 mm local Y
  to center both pin rows. The housing overhang is intentional.
- Exploded part lift is illustrative.
- The three generic stock packages come from the [KiCad 10.0.0 library](https://gitlab.com/kicad/libraries/kicad-packages3D/-/tree/10.0.0).
  The two diode files are from `Diode_SMD.3dshapes`, and SOIC-8 is from
  `Package_SO.3dshapes`. Original CC BY-SA 4.0 notices and design exception are in
  each STEP header. Run `python3 project/bus-preview/stock_mesh.py` with CadQuery 2.7.0
  to refresh the SHA-bound monochrome triangle cache when these inputs change.
