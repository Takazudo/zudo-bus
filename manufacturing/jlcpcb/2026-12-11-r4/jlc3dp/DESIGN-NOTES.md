# FASTON cover — one-piece slide-on resin prototype

Version 2 covers the four unused TE 1217754-1 terminals P3–P6 with one hollow part. Integral rails engage the PCB's two open-ended 10 × 2 mm slots. No internal dividers, screws, separate retainer, snap action or tight clamping. Slide from the short edge along -X to install; slide along +X to remove.

Print one `doc/public/models/faston-cover/faston-cover-v2.stl`, in millimetres at 100% scale. STEP, previews and `fit-report.json` are in the same directory. The old screw-based v1 has been superseded.

Full dimensions, installation and limitations: `doc/src/content/docs/overview/faston-cover.md`.

## Rebuild

From the repository root:

```sh
uv venv --python 3.11 __inbox/cover-env
uv pip install --python __inbox/cover-env/bin/python -r mechanical/faston-cover/requirements.txt
__inbox/cover-env/bin/python mechanical/faston-cover/build.py
```

Edit `parameters.json`, regenerate, and review the outputs. The builder checks CAD/mesh validity, nominal and expanded terminal clearances, adjacent mounting-head clearance, 61 insertion positions and conservative continuous swept obstacle envelopes. It also verifies geometric lift/lateral restraint and the inward seating stop. This is not a mechanical strength test.

STLs are normalized for upload. STEP retains PCB placement coordinates, z=0 at the PCB top. The imported terminal model is registered to the source drawing's 8.89 mm installed height and 3.81 mm tails; PCB model offsets are unchanged.

The throat facing the interior of the PCB must remain open to pass over the tabs while sliding. The cover is freely removable: no outward latch. The 2.2 mm channel leaves 0.3 mm above and below the nominal 1.6 mm PCB; 1.2 mm rail webs leave 0.4 mm per side in the slots. These are design allowances, not printer guarantees. Select the JLC3DP resin grade and physically test one prototype before relying on it. The cap is not a certified electrical barrier; underside solder tails remain exposed.
