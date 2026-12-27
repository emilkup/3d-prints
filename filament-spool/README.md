# Screw-together filament spool

I made this spool for short lengths of leftover filament. Each half fits on the A1 mini, and the threads are part of the hub. All you need for assembly is the two printed halves.

**[Print on MakerWorld](https://makerworld.com/en/models/3886266-screwable-empty-spool-for-the-a1-mini-o-164-mm#profileId-4504391)** · [External thread STL](spool-external.stl) · [Internal thread STL](spool-internal.stl) · [Source](build.py)

| Assembled spool · render | Printed halves · black PLA+ |
| :---: | :---: |
| ![Spool with paired holes around the rim](preview.png) | ![The two printed halves with the threads facing up](threads.jpg) |

## Dimensions

The assembled spool measures **164 mm across and 64 mm wide**. The winding core is 94 mm in diameter with 59.2 mm between the flanges. Check the **55.2 mm center hole** against your spool holder before printing.

## Print and assemble

1. Print one of each half at 100% scale, one per plate. Keep the flat outer faces on the bed and the threads pointing up.
2. Clear any stringing from the threads. Line up the hubs and screw the halves together by hand until the edges of the core meet.
3. Thread the start of the filament through a pair of holes near the core. Use the holes at the rim to secure the loose end. Only unscrew the spool when it’s empty.

I printed both halves in black PLA+ and checked that [they screw together](assembled.jpg). I haven’t tested the spool under load or on the AMS lite.

## A1 mini settings

| Nozzle | Layer height | Walls | Infill | Supports / brim |
| --- | --- | --- | --- | --- |
| 0.4 mm | 0.20 mm | 3 | 15% gyroid | Neither |

Textured PEI plate. Bambu Studio estimated **138 g and 5 h 26 min** for both halves combined.

## Design

I built the parametric model with AI assistance. The [Python script](build.py) generates both halves with a shared 5.2 mm thread pitch. It checks for interference at nine points along the screw motion and verifies that the threads engage when pulled straight apart.

[All models](../) · [License](../LICENSE.md)
