# Desktop cable organizer

A one-piece stand for three coiled cables. Each loop rests on its own rounded hook, with a separate tray underneath for the loose ends. The front has three recessed label areas.

![Orange cable organizer with a divided tray, three hooks and label recesses](preview.png)

**[Cable organizer STL](cable-organizer.stl)** · [Python source](build.py)

## Printing

Print upright with the tray on the bed, in the orientation supplied. The back panel and hooks print as part of the same piece. No assembly is required.

| Slicer run | Setting |
| --- | --- |
| Overall size | 168 × 105 × 131 mm |
| Printer and nozzle | Bambu Lab A1 mini, 0.4 mm |
| Layers and walls | 0.20 mm, 2 walls, 5 top and 3 bottom layers |
| Infill and supports | 15% grid, no supports |
| Estimated total | 182 g, 5 h 08 min |

## Labels and customization

The recesses are 12 mm high and 0.65 mm deep. From left to right, their widths are 33, 35 and 42 mm. Cut label tape slightly smaller to clear the rounded corners.

In [build.py](build.py), `SADDLES` sets the hook positions and radii, and `LABELS` sets the label centers and widths. The partitions are positioned separately in `make_stand()`. Check all three before changing the layout.

The model has been sliced. Cable fit and stability with heavy coils still need a physical test.

[All models](../) · [License](../LICENSE.md)
