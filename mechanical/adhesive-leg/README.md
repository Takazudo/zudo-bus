# Printed leg for the back-up mounted board

One leg per screw hole, twelve per board. The board hangs component side down, 18 mm above the case floor. Print settings, screws and mounting steps are on the [mounting legs](https://zudo-bus.zudolab.dev/docs/overview/mounting-legs/) page. **This leg has not been printed for zudo-bus or fitted to a board.** The owner has print-tested its screw bore on another part.

The geometry is the leg of [zudo-pd at commit ea94388](https://github.com/Takazudo/zudo-pd/tree/ea94388/3dp-files/adhesive-leg), unchanged. zudo-bus adds the twelve-leg plate and a smaller geometry check. `reference-bore.json` is a byte copy.

| File | Content |
| --- | --- |
| `spec.json` | Dimensions, plate layout and screws. `scripts/check-case-fit.py` reads the leg size from here. |
| `reference-bore.json` | The print-tested bore polygon. Do not replace it with a round pilot hole. |
| `generate.py` | Writes `generated/`: STL, STEP, the plate and two pictures |
| `verify.py` | Checks the exported files, the bore and the site downloads. Does not import the generator. |

```sh
uv run mechanical/adhesive-leg/generate.py
cp mechanical/adhesive-leg/generated/* doc/public/assets/adhesive-leg/
uv run mechanical/adhesive-leg/verify.py
/usr/bin/python3 scripts/check-case-fit.py
```

On a machine without a display, prefix the generator with `xvfb-run`.
