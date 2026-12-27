# Hair dryer wall mount with a fit gauge

A two-saddle bracket designed around the Laifen Neo. The barrel rests parallel to the wall with the handle hanging between the supports. This independent design has not been fit-tested on a real dryer.

![Rounded blue wall bracket showing the two saddles and vertical mounting holes](preview.png)

## Files

| File | Purpose |
| --- | --- |
| [Fit gauge STL](dryer-fit-gauge.stl) | Handheld check of the saddle radius and spacing |
| [Wall mount STL](dryer-wall-mount.stl) | Rounded bracket, revision 3 |
| [STEP solid](dryer-wall-mount.step) · [CadQuery source](build.py) | Edit the rounded bracket |
| [OpenSCAD source](adjustable.scad) | Adjustable straight-gusset variant and fit gauge |

## Check the fit first

Hold the cold, unplugged dryer without a nozzle and bring the gauge up to the barrel. Both saddles should make contact without pinching the handle. **The gauge cannot carry the dryer.** It omits the backplate and gussets, so check the full bracket by hand before mounting it.

| Dimension | Default |
| --- | --- |
| Backplate | 86 × 102 × 7 mm |
| Projection from wall | 99 mm |
| Saddle diameter, width and gap | 80 mm, 10 mm and 52 mm |
| Vertical screw spacing | 50 mm nominal, lower slot allows ±2 mm |
| Through hole and lower slot | Ø5.2 mm and 5.2 × 9.2 mm |
| Screw head recess | 10.4 mm wide, 3 mm deep |

The 80 mm diameter describes the seat, not a measured appliance dimension. Digital checks used cylinders 64, 70 and 76 mm in diameter, each at lengths of 76, 82 and 90 mm. They do not model the actual handle transition.

## Printing

Keep both STLs in their supplied orientation. The full bracket prints with its backplate flat on the bed. Remove support material from the contact surfaces before checking the fit.

Bambu Lab A1 mini · 0.4 mm nozzle · 0.20 mm layers · Generic PLA · tree supports from the build plate only

| Part | Walls | Gyroid infill | Slicer estimate |
| --- | ---: | ---: | ---: |
| Fit gauge | 3 | 15% | 9.4 g · 53 min |
| Rounded mount | 5 | 35% | 75.5 g · 3 h 14 min |

**Storage only.** Use only with a switched-off, unplugged and fully cooled dryer. Keep away from sinks and bathtubs. Check wall fixings, clearance and retention before use. The bracket has no tested load rating or heat rating.

## Customization

Edit [build.py](build.py) or open the STEP solid for the rounded model. The [OpenSCAD file](adjustable.scad) is a separate revision 2 design with a 90 × 110 mm plate and straight gussets. Its saddle lip overlaps the backplate to avoid a tangential joint. The print estimates above apply to the supplied STLs.

In OpenSCAD, set `part` to `"gauge"` or `"holder"`, render with F6 and export as STL. The default gauge shares the rounded model’s seat diameter and gap. For a different dryer, set `seat_diameter` and `handle_gap` before exporting both parts. Adjust `hole_pitch` for the mounting holes.

[All models](../) · [License](../LICENSE.md)
