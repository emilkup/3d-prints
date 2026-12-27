# SPDX-License-Identifier: MIT
"""Check all distributed parts in millimetres, without writing to the models."""

from pathlib import Path

import cadquery as cq
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parent
# XYZ in print orientation. Also catch accidental changes of scale or wall thickness.
PARTS = {
    "filament-spool/spool-external.stl": (164, 164, 47.2, 61.537),
    "filament-spool/spool-internal.stl": (164, 164, 32, 58.300),
    "ams-lite-spool-adapters/adapter-78.5.stl": (77.922, 75.876, 52, 41.089),
    "ams-lite-spool-adapters/adapter-79.5.stl": (78.915, 76.706, 52, 41.212),
    "ams-lite-spool-adapters/fit-ring-78.5.stl": (77.922, 75.876, 1.16, 0.907),
    "ams-lite-spool-adapters/fit-ring-79.5.stl": (78.915, 76.706, 1.16, 0.912),
    "modular-basket/basket-left.stl": (154.88, 154.88, 90.20, 86.251),
    "modular-basket/basket-center.stl": (162.18, 154.88, 90.20, 69.868),
    "modular-basket/basket-right.stl": (154.88, 154.88, 90.20, 86.252),
    "modular-basket/basket-clip.stl": (30.60, 9.50, 18.19, 1.640),
    "cable-organizer/cable-organizer.stl": (168, 105, 131, 341.987),
    "hair-dryer-holder/dryer-wall-mount.stl": (86, 102, 99, 89.375),
    "hair-dryer-holder/dryer-fit-gauge.stl": (86, 43, 60, 4.424),
}


def check_mesh(path, expected):
    mesh = trimesh.load_mesh(path)
    assert mesh.is_volume and mesh.is_watertight and mesh.is_winding_consistent, path
    components = trimesh.graph.connected_components(
        mesh.face_adjacency, nodes=np.arange(len(mesh.faces)), engine="scipy"
    )
    assert len(components) == 1, path
    assert np.isclose(mesh.bounds[0, 2], 0, atol=0.001), path
    assert np.allclose(mesh.extents, expected[:3], atol=0.03), path
    assert np.isclose(mesh.volume / 1000, expected[3], atol=0.005), path
    print(f"OK  {path.name}  {mesh.extents.round(2)} mm")


def check_mount():
    step = cq.importers.importStep(
        str(ROOT / "hair-dryer-holder/dryer-wall-mount.step")
    )
    assert len(step.solids().vals()) == 1 and step.val().isValid()
    mesh = trimesh.load_mesh(ROOT / "hair-dryer-holder/dryer-wall-mount.stl")
    assert np.isclose(step.val().Volume(), mesh.volume, rtol=0.001)
    # Cylindrical envelopes, not measurements of a specific appliance.
    for diameter in (64, 70, 76):
        r = diameter / 2
        for length in (76, 82, 90):
            head = (
                cq.Workplane("YZ", origin=(-length / 2, r - 14, 53))
                .circle(r)
                .extrude(length)
            )

            def overlap(lift, head=head):
                return step.intersect(head.translate((0, lift, 0))).val().Volume()

            assert overlap(-0.5) > 1, (diameter, length)
            for lift in (0, 2, 5, 10, 20, 30, 40, 50):
                assert overlap(lift) < 0.02, (diameter, length, lift)
    print("OK  STEP solid and nine simulated barrel fits")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that checks are enabled.")
    for name, dims in PARTS.items():
        check_mesh(ROOT / name, dims)
    check_mount()
