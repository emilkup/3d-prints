# SPDX-License-Identifier: MIT
"""Rounded wall mount, revision 3. X across, Y up, Z out from the wall, in mm."""

from pathlib import Path

import cadquery as cq
import trimesh


def design():
    # The rear face stays flat for printing. Front perimeter gets a real fillet.
    plate = (
        cq.Workplane("XY")
        .rect(86, 102)
        .extrude(7)
        .edges("|Z")
        .fillet(23)
        .faces(">Z")
        .edges()
        .fillet(1.8)
    )
    inner = (
        cq.Workplane("YZ", origin=(-65, 0, 0)).center(26, 53).circle(40).extrude(130)
    )
    for side in [-1, 1]:
        x = 31 * side
        outer = (
            cq.Workplane("YZ", origin=(x - 5, 0, 0))
            .center(26, 53)
            .circle(46)
            .extrude(10)
        )
        lower = (
            cq.Workplane("XY")
            .box(120, 100, 120, centered=(True, False, False))
            .translate((0, -74, 0))
        )
        outer = outer.intersect(lower)
        root = (
            cq.Workplane("YZ", origin=(x - 5, 0, 0))
            .moveTo(-42, 5)
            .lineTo(26, 5)
            .lineTo(26, 14)
            .lineTo(-9, 70)
            .lineTo(-17, 70)
            .spline(
                [(-20, 59), (-23, 43), (-28, 26), (-35, 12), (-42, 5)],
                includeCurrent=True,
            )
            .close()
            .extrude(10)
        )
        arm = outer.union(root).cut(inner).clean()
        rim_edges = [
            e
            for e in arm.edges().vals()
            if e.geomType() == "CIRCLE" and e.radius() > 30
        ]
        arm = arm.newObject(rim_edges).fillet(1.15)
        plate = plate.union(arm)
    # 50mm centre distance; lower screw slot provides +/-2mm adjustment.
    for y, halfslot in [(25, 0), (-25, 2)]:
        for r, z, h in [(2.6, -1, 10), (5.2, 4, 5)]:
            if halfslot:
                cut = (
                    cq.Workplane("XY", origin=(0, y, z))
                    .slot2D(2 * r + 4, 2 * r, angle=90)
                    .extrude(h)
                )
            else:
                cut = cq.Workplane("XY", origin=(0, y, z)).circle(r).extrude(h)
            plate = plate.cut(cut)
    return plate.clean()


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    part = design()
    shape = part.val()
    assert shape.isValid() and len(part.solids().vals()) == 1
    step = folder / "dryer-wall-mount.step"
    cq.exporters.export(part, str(step))
    check = cq.importers.importStep(str(step))
    assert check.val().isValid() and len(check.solids().vals()) == 1
    assert abs(check.val().Volume() - shape.Volume()) < 0.1
    vertices, faces = shape.tessellate(0.035, 0.08)
    model = trimesh.Trimesh([v.toTuple() for v in vertices], faces)
    assert model.is_volume and model.is_watertight
    model.export(folder / "dryer-wall-mount.stl")
    print("Holder STL and STEP exported.")
