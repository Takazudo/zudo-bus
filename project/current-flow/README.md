# Current-flow explainer

A 3D guided tour that shows a reader how current moves through the r6 board: the camera,
highlighted parts and animated current lines change with each of its 13 scenes.

The page text is in Japanese. It is a reference copy, not part of the documentation site, and the
site build does not include it.

## View it

The page loads modules and `scene.json`, so serve it over HTTP. It also needs network access for
Three.js 0.180.0 (jsDelivr) and the web font.

```sh
python3 -m http.server 8000 --directory project/current-flow
```

Open <http://localhost:8000/>.

## Files

| File         | Purpose                                                              |
| ------------ | -------------------------------------------------------------------- |
| `index.html` | Layout and styles                                                    |
| `steps.js`   | Text, camera box, highlighted parts and flows of each scene          |
| `app.js`     | 3D scene, current-line shader, camera moves and controls             |
| `flow.py`    | Solves the current on the copper and writes `scene.json`             |
| `scene.json` | Generated geometry and current lines. Do not edit by hand            |

## Regenerate after a board change

`flow.py` reuses the extractor in `project/bus-preview`, so refresh the silkscreen cache there
first. It needs NumPy, SciPy and Pillow, but not KiCad, and takes about 20 seconds.

```sh
python3 project/current-flow/flow.py
```

No CI job checks that `scene.json` or the numbers in `steps.js` match the board. Compare the
voltage-drop figures with the [power budget](../../doc/src/content/docs/overview/power-budget.md).

## What the lines mean

- Lines on the board come from a 0.2 mm resistor grid at 60 °C with 63 µm of copper, the same basis
  as the power budget. The outgoing copper drop is within 5 % of its left-fed M1 values.
- The load is shared equally by all twelve headers. Line counts per rail follow the M1 currents.
- Supply and module boxes, the wires to them, paths inside parts and the pulse speed are schematic.
- The hardware is untested. The page is not evidence of a current rating.

Three generic part models derive from the KiCad 10.0.0 library (© KiCad, CC BY-SA 4.0 with design
exception), as listed in [the bus preview](../bus-preview/README.md).
