# Modular storage basket for a small print bed

Six pieces make a 444 × 296 mm basket. The largest tile is just over 162 mm wide. Interlocking tabs join the floor, and six removable clips hold the rim together.

![Assembled storage basket with the clips highlighted in yellow](preview.png)

## Parts

Print the three different tiles twice each. For six matching clips, add one to each tile’s print plate.

| File | Copies | Print size, X × Y × Z (mm) |
| --- | ---: | --- |
| [Left corner](basket-left.stl) | 2 | 154.9 × 154.9 × 90.2 |
| [Center](basket-center.stl) | 2 | 162.2 × 154.9 × 90.2 |
| [Right corner](basket-right.stl) | 2 | 154.9 × 154.9 × 90.2 |
| [Rim clip](basket-clip.stl) | 6 | 30.6 × 9.5 × 18.2 |

## Printing

Place each tile flat with its walls upright. Print each clip with its bar flat and both pins pointing up. Start with one left tile, one center tile and one clip to check the joint before making the full set.

| Slicer run | Setting |
| --- | --- |
| Printer and nozzle | Bambu Lab A1 mini, 0.4 mm |
| Layers and walls | 0.24 mm, 2 walls, 3 top and bottom layers |
| Infill and supports | 12% gyroid, no supports |
| Estimated total | 382 g, 19 h 07 min for six plates |

## Assembly

![Exploded basket showing the two rows of tiles and six separate rim clips](assembly.png)

1. Face the long wall toward you. Lay out **left · center · right** and lower the tabs into place on a flat surface.
2. Rotate the other three pieces 180° in the plane of the table. The far row reads **right · center · left** from the same viewpoint.
3. Press a clip into each pair of holes, pins down. There are two clips on each long side and one on each short side.
4. Tape the seams underneath and line the floor with cardboard if using the basket as a bag insert.

The teal corner tiles are the left parts, the blue corner tiles are the right parts and the light green tiles are the centers. The rim reaches about 93 mm with the clips in place. Support the base when moving the basket. The clips have not been tested as lifting points.

[Python source](build.py) · [All models](../) · [License](../LICENSE.md)
