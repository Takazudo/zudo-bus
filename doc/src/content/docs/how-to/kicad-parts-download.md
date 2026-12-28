---
title: 'Download KiCad footprints and symbols'
description: 'Get a starting symbol, footprint and 3D model from an LCSC part number.'
sidebar_position: 2
---

Use [easyeda2kicad.py](https://github.com/uPesy/easyeda2kicad.py) to fetch a starting symbol, footprint and 3D model from an LCSC part number. **Check every download against the manufacturer drawing.** The land pattern and the pin map can both be wrong.

## Download a part

```bash
pip install easyeda2kicad

# Example: the AO4407A MOSFET used for Q1
easyeda2kicad --lcsc_id C16072 --symbol --footprint --3d
```

LCSC numbers for the fitted parts are in the [bill of materials](../design/bom.md). The files arrive in your KiCad documents folder:

```text
~/Documents/Kicad/easyeda2kicad/
├── easyeda2kicad.kicad_sym      # All downloaded symbols in one file
├── easyeda2kicad.pretty/        # One .kicad_mod per footprint
└── easyeda2kicad.3dshapes/      # STEP and WRL models
```

## Add it to this project

1. Copy the `.kicad_mod` file into `footprints/kicad/zudo-bus.pretty/`.
2. Copy the models into `footprints/3dshapes/`.
3. In the Symbol Editor, copy the symbol into a library under `symbols/`.
4. Confirm that `sym-lib-table` and `fp-lib-table` list the libraries. Their paths start with `${KIPRJMOD}`, so they work on any computer.

## Check it before use

- Compare pad size, pitch, drill and courtyard with the drawing.
- Compare every symbol pin number and name with the datasheet.
- Check the 3D model's position and rotation.
- Add the source PDF and the reviewed facts under `components/`. Then follow the [project workflow](./kicad-workflow.md).
