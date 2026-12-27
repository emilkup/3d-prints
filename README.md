# 3D prints for the Bambu Lab A1 mini

Three practical designs for a small print bed. Each includes STL files, editable CAD source and the settings used in Bambu Studio. Six interlocking tiles make a **444 mm storage basket** on a printer with a 180 mm bed.

| [Modular basket](modular-basket/) | [Desk cable organizer](cable-organizer/) | [Hair dryer wall mount](hair-dryer-holder/) |
| :--- | :--- | :--- |
| [![Teal basket assembled with six yellow clips](modular-basket/preview.png)](modular-basket/) | [![Orange cable stand with three separate bays](cable-organizer/preview.png)](cable-organizer/) | [![Blue wall mount with two curved supports](hair-dryer-holder/preview.png)](hair-dryer-holder/) |
| Six tiles, six clips | One piece, three cable loops | Rounded bracket and fit gauge |
| 444 × 296 × 93 mm assembled | 168 × 105 × 131 mm | 86 × 102 × 99 mm |
| [Parts and assembly](modular-basket/#parts) | [STL](cable-organizer/cable-organizer.stl) | [Fit gauge](hair-dryer-holder/dryer-fit-gauge.stl) · [STEP](hair-dryer-holder/dryer-wall-mount.step) |

## Printing

Open a model above for the parts list and print orientation. On GitHub, open an STL and choose **Download raw file**. Import in millimetres at 100% scale, then slice for the printer and filament in use. No machine-specific G-code is included.

**Prototype status** — The images are renders of the supplied geometry. The meshes have been checked digitally and the print estimates come from slicer runs. Physical fit and strength remain unverified.

## Editing the designs

The basket and cable stand use Python and Manifold3D. The rounded mount uses CadQuery and includes a STEP solid. A separate [OpenSCAD variant](hair-dryer-holder/adjustable.scad) exposes the screw spacing, saddle diameter and handle gap.

<details>
<summary><strong>Rebuild and check the models</strong></summary>

Tested with Python 3.13 on macOS. Run from the repository root in a disposable copy. The build scripts replace their corresponding model files.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python modular-basket/build.py
python cable-organizer/build.py
python hair-dryer-holder/build.py
python check.py
```

[check.py](check.py) also runs independently on the included files. It checks all seven meshes for a single closed body, consistent face winding, dimensions, volume and contact with the build plane. It also checks the STEP solid against the mount mesh and tests nine idealized barrel shapes. The basket generator checks tile spacing and clip engagement in the assembled model.

The fit gauge is a separate OpenSCAD export. See the [wall mount notes](hair-dryer-holder/#customization). The checks cover the default geometry. Adjust the reference dimensions and volumes when changing a design.

</details>

## License

[MIT](LICENSES/MIT.txt) for Python and OpenSCAD source. [CC BY 4.0](LICENSES/CC-BY-4.0.txt) for the models, renders and documentation. See [attribution examples](LICENSE.md).
