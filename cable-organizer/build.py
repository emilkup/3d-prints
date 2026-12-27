# SPDX-License-Identifier: MIT
"""Generate the three-bay cable organizer. All dimensions in mm."""

from pathlib import Path

import manifold3d as cad
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
WIDTH = 168.0
DEPTH = 105.0
FRONT = 34.0
PANEL_THICKNESS = 7.0
SADDLES = [(-59, 9.5), (-9, 10.5), (49, 13.0)]
LABELS = [(-55.5, 33), (-9, 35), (49, 42)]


def rounded_rect(width, depth, radius):
    blank = cad.CrossSection.square((width - 2 * radius, depth - 2 * radius), True)
    return blank.offset(radius, cad.JoinType.Round, quality=48)


def section_between_z(section, bottom, top):
    return section.extrude(top - bottom).translate((0, 0, bottom))


def panel():
    shape = rounded_rect(155, 140, 14).translate((0, 61))
    rear = shape.extrude(PANEL_THICKNESS).rotate((90, 0, 0)).translate((0, DEPTH, 0))
    return rear ^ cad.Manifold.cube((200, 125, 150)).translate((-100, -10, 0))


def tray():
    footprint = rounded_rect(WIDTH, DEPTH, 12).translate((0, DEPTH / 2))
    outside = section_between_z(footprint, 0, FRONT)
    inside = section_between_z(footprint.offset(-3.2), 3.2, FRONT + 1)
    top = section_between_z(footprint.offset(-0.8), FRONT - 1, FRONT + 1)
    base = outside - inside
    bevel = (outside - top) ^ cad.Manifold.cube((200, 125, 2)).translate(
        (-100, -10, FRONT - 1)
    )
    transition = cad.Manifold.hull_points(
        [
            (x, y, z)
            for z, inset in [(FRONT - 1.1, 3.2), (FRONT + 0.1, 2.25)]
            for x, y in footprint.offset(-inset).to_polygons()[0]
        ]
    )
    front = (base - transition) - bevel
    for x, width in LABELS:
        recess = rounded_rect(width, 12, 1.8).translate((x, 17))
        # The 0.65 mm recess accepts label tape and leaves the wall intact.
        pocket = recess.extrude(1.0).rotate((90, 0, 0)).translate((0, 0.65, 0))
        front = front - pocket
    return front


def partition(x):
    profile = [(2.8, 2.9), (101, 2.9), (101, 51), (36, 51), (3.15, 30)]
    body = cad.CrossSection([profile]).extrude(2.8)
    return body.transform(((0, 0, 1, x - 1.4), (1, 0, 0, 0), (0, 1, 0, 0)))


def saddle(x, radius):
    y_front = 47
    y_back = 102
    z_at_front = 112
    z_at_back = 104
    stations = []
    for y, z, width in [(y_back, 56, 1), (y_back - 3, 60, 0.98), (y_front, 111, 0.88)]:
        stations.extend([(x + s * radius * width, y, z) for s in (-1, 1)])
    for y, z, width in [(y_back, z_at_back, 1), (y_front, z_at_front, 0.88)]:
        for theta in np.linspace(0, np.pi, 25):
            stations.append(
                (
                    x + radius * width * np.cos(theta),
                    y,
                    z + radius * 0.62 * np.sin(theta),
                )
            )
    return cad.Manifold.hull_points(stations)


def make_stand():
    parts = [tray(), panel(), partition(-35.5), partition(18.5)]
    parts.extend(saddle(x, r) for x, r in SADDLES)
    return cad.Manifold.batch_boolean(parts, cad.OpType.Add)


def trimesh_from_manifold(solid):
    poly = solid.to_mesh64()
    return trimesh.Trimesh(
        vertices=poly.vert_properties[:, :3], faces=poly.tri_verts, process=False
    )


if __name__ == "__main__":
    solid = make_stand()
    model = trimesh_from_manifold(solid)
    assert solid.status() == cad.Error.NoError
    assert len(solid.decompose()) == 1
    assert model.is_watertight and model.is_winding_consistent and model.is_volume
    assert np.allclose(model.extents, [168, 105, 131], atol=0.1)
    print(
        f"{len(model.faces)} faces, {model.extents} mm, volume {model.volume / 1000:.1f} cm³"
    )
    model.export(ROOT / "cable-organizer.stl")
