# AMS lite spool adapters

Some of my filament spools have a center hole too large for the AMS lite holder. These inserts grip the inside of the spool with six curved spring arms. Both sizes have a **55.2 mm bore** and a **52 mm sleeve**.

**[Print on MakerWorld](https://makerworld.com/en/models/3886559-ams-lite-spool-adapter-78-5-and-79-5-mm#profileId-4504788)** · [Fit ring preview](fit-rings.png) · [Source](build.py)

| 78.5 mm · two recessed dots | 79.5 mm · no dots |
| :---: | :---: |
| ![Black adapter fitted in a spool of silver PLA+](silver.jpg) | ![Black adapter fitted in a spool of blue filament](blue.jpg) |
| [Fit ring STL](fit-ring-78.5.stl) · [Adapter STL](adapter-78.5.stl) | [Fit ring STL](fit-ring-79.5.stl) · [Adapter STL](adapter-79.5.stl) |

## Start with a fit ring

The sizes measure the distance across opposite spring tips before compression. Even spools from the same brand can vary. A **1.16 mm** test ring takes five layers to print.

1. Print the 78.5 mm ring flat at 100% scale. It should compress slightly and stay in the spool on its own. If it spins freely or falls out, try the 79.5 mm ring.
2. Print one matching adapter per spool. Keep the scale at 100% so the bore stays the same size. The full sleeve can grip more firmly than the ring.
3. Insert the tapered end first. Stop if it binds. Check that the spool turns smoothly on the holder and that the adapter stays in place in both directions.

I printed both sizes in black PLA+ and checked the fit in the two spools pictured above. Feeding and rewinding on the AMS lite still need testing.

## A1 mini settings

Print upright on textured PEI with the tapered tips facing up. Both full adapters together use about **99 g of PLA+**.

| Nozzle | First layer | Other layers | Walls | Infill | Supports / brim |
| --- | --- | --- | --- | --- | --- |
| 0.4 mm | 0.20 mm | 0.24 mm | 3 | 18% gyroid | Neither |

## Adjust the fit

I built these parametric models with AI assistance. In [build.py](build.py), the diameter passed to `build_pair` changes the reach of the spring tips while keeping the bore fixed. The script compares a cross section of each ring with its matching sleeve.

[All models](../) · [License](../LICENSE.md)
