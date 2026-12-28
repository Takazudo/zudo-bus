---
title: 'Print and mount the legs'
description: 'Print twelve 18 mm legs and mount the board with the component side down.'
sidebar_position: 2
---

**Print twelve legs, one for each screw hole.** The board hangs from them with the component side down, so the labels on the back stay readable. The legs have not been printed for this board or tested on it. Print one first and try it.

![Twelve legs on one print plate](/assets/adhesive-leg/plate.png)

## Download

| File                                                                               | Use                                    |
| ---------------------------------------------------------------------------------- | -------------------------------------- |
| [Twelve legs on one plate, STL](/assets/adhesive-leg/adhesive-leg-18mm-m3-12x.stl) | One board. The plate needs 71 × 52 mm. |
| [Single leg, STL](/assets/adhesive-leg/adhesive-leg-18mm-m3.stl)                   | The first test print                   |
| [Single leg, STEP](/assets/adhesive-leg/adhesive-leg-18mm-m3.step)                 | Editing                                |

## Print settings

The dimensions are exact in the file. Print at 100 % scale, in millimetres.

| Setting      | Value                                                                          |
| ------------ | ------------------------------------------------------------------------------ |
| Position     | Flat base on the bed, screw hole up                                            |
| Supports     | None                                                                           |
| Layer height | 0.2 mm                                                                         |
| Walls        | 4 or more, so that the pole prints solid around the screw                      |
| Infill       | 40 % or more                                                                   |
| Material     | PETG as a starting point. It resists the warmth inside a case better than PLA. |

These settings are a suggestion. The screw hole copies a rail that was already printed and tested, so **use the material and hole compensation of that rail if you still have them.** Do not drill or tap the hole.

## Screws and tape

- Twelve **M3 × 5 mm** screws with a flat underside, not countersunk. Heads must be 6 mm or less. A screw enters the leg by 3.4 mm.
- M3 × 6 mm works with a washer at least 0.5 mm thick. **M3 × 8 mm is too long.**
- Double-sided tape for the 14 × 14 mm bases. The calculation allows up to 1 mm of thickness.

## Mount the board

1. Print one leg. Screw it to H1 and check that the screw grips and the leg does not split.
1. Print the rest and screw all twelve legs to the component side. The screws go in from the back.
1. Connect the supply wires and test the board on the bench. **The terminal screws and the test points face the case floor afterwards, so you cannot reach them.**
1. Check that every cable plugs in and that nothing touches the legs.
1. Put tape under the bases, clean the case floor and press the board down.

## Dimensions

![Section through one leg, with the screw hole at the top](/assets/adhesive-leg/section.png)

| Feature                             | Size                                       |
| ----------------------------------- | ------------------------------------------ |
| Height from tape to board           | 18 mm                                      |
| Base                                | 14 × 14 × 2 mm, corners R2                 |
| Pole                                | Ø7 mm, straight, R2 at the base            |
| Screw hole                          | 27-sided polygon, 4.5 mm deep, solid below |
| Space under the screw terminals     | 3.8 mm                                     |
| Gap between pole and header plastic | 0.6 mm                                     |

The gap to the headers is small. Remove any brim or stringing from the poles before mounting.

The leg is the one from [zudo-pd](https://github.com/Takazudo/zudo-pd/tree/ea94388/3dp-files/adhesive-leg), unchanged. Its source, generator and geometry check are in [`mechanical/adhesive-leg`](https://github.com/Takazudo/zudo-bus/tree/main/mechanical/adhesive-leg). Bought adhesive legs do not fit: the tallest one found at Tayda is 11 mm, and the screw terminals are 14 mm high.
