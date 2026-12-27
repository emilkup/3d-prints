# SPDX-License-Identifier: MIT
"""Build both spool halves in print orientation and test the thread in assembly."""

from pathlib import Path

import manifold3d as md
import numpy as np
import shapely as sh
import trimesh as tr
from shapely import affinity as af

OUTPUT = Path(__file__).resolve().parent


def circle(x, y, r, n=60):
    return sh.Point(x, y).buffer(r, quad_segs=n)


def rings(poly):
    poly = sh.orient_polygons(poly)
    return [np.array(x.coords)[:-1] for x in [poly.exterior, *poly.interiors]]


M = md.Manifold
n = 240
tau = np.pi * 2
pitch = 5.2


def hub(male):
    # All thread geometry is defined in a common right-handed assembly frame.
    a = tau * np.arange(n) / n

    def helix(z, angle):
        d = np.abs((z - angle * pitch / tau + pitch / 2) % pitch - pitch / 2)
        return 29.60 + np.clip((2.25 - d) * 0.91, 0, 1.58)

    def outside(z):
        if not male:
            return 29.65 + np.clip((z - 9.5) * 0.88, 0, 3.98)
        if z < 32:
            return 29.60
        return np.minimum(helix(z, a), 29.60 + min(z - 32, 47.2 - z) * 0.88)

    def inside(z):
        if z < 0.64:
            return 28.24 - z
        if male:
            return 27.60 + max(0, z - 46.6)
        if z <= 12.0:
            return 27.60
        if z < 15.2:
            return 27.60 + (z - 12) * 0.75
        # inner lead-in and thread runout
        r = helix(64 - z, -a) + 0.40
        return np.maximum(
            np.minimum(r, 30.0 + (z - 15.2) * 0.88), 31.95 - (32 - z) * 0.88
        )

    outside_z = (
        [0, 32, *list(np.linspace(32.16, 47.2, 95))]
        if male
        else [0, 9.5, 9.5 + 3.98 / 0.88, 32]
    )
    inside_z = (
        [0, 0.64, 46.6, 47.2]
        if male
        else [0, 0.64, 12, *list(np.linspace(15.2, 32, 106))]
    )

    def row(z, r):
        return np.c_[np.cos(a) * r, np.sin(a) * r, np.full(n, z)]

    v = [row(z, outside(z)) for z in outside_z] + [
        row(z, inside(z)) for z in inside_z[::-1]
    ]
    f = []
    for i in range(len(v)):
        j = np.arange(n)
        k = (j + 1) % n
        m = (i + 1) % len(v)
        f.extend(
            [
                np.c_[i * n + j, i * n + k, m * n + k],
                np.c_[i * n + j, m * n + k, m * n + j],
            ]
        )
    h = M(md.Mesh64(np.concatenate(v), np.concatenate(f).astype(np.uint64))).simplify(
        0.002
    )
    assert h.status() == md.Error.NoError
    return h


def revolve(ps):
    return M.revolve(md.CrossSection(np.asarray(ps, float)), n)


def discs():
    # 164 mm rims. Flat outer faces. Lips radiused towards the winding surface.
    flange = revolve(
        [(28.75, 0), (81.65, 0), (82, 0.35), (82, 1.95), (81.55, 2.4), (28.75, 2.4)]
    )

    def window(ri, ro, b, t):
        sec = sh.Polygon([(0, 0), (100, 0), (100, 100)])
        ann = circle(0, 0, ro) - circle(0, 0, ri)
        return (
            (ann & sec.buffer(-b, join_style="mitre"))
            .buffer(-t)
            .buffer(t)
            .simplify(0.01)
        )

    big = window(52.4, 76.45, 4.2, 4.0)
    small = window(34.85, 43.25, 4.75, 2.7)
    holes = []
    for angle in range(0, 360, 45):
        for p in (big, small):
            holes.append(af.rotate(p, angle, origin=(0, 0)))
    for angle in (0, 90, 180, 270):
        for r, da in [(49.75, 4.7), (79.10, 3.1)]:
            for d in (-da, da):
                holes.append(
                    af.rotate(circle(r, 0, 1.29, 10), angle + d, origin=(0, 0))
                )
    voids = (
        md.CrossSection([rings(p)[0] for p in holes]).extrude(4).translate((0, 0, -0.8))
    )
    flange = flange - voids
    # Narrow seam bevel only at the inside of the winding core.
    core = revolve(
        [
            (45.28, 1.8),
            (47.65, 1.8),
            (47.65, 2.4),
            (47, 3.05),
            (47, 32),
            (45.64, 32),
            (45.28, 31.64),
        ]
    )
    return flange + core


def build_half(male, flange):
    name = "spool-external" if male else "spool-internal"
    spokes = []
    for angle in range(0, 360, 45):
        inner = (
            [(29.05, 31.3)] if male else [(32.95, 31.3), (32.95, 14.05), (29.05, 9.5)]
        )
        path = [(29.05, 2), (45.85, 2), (45.85, 31.3)] + inner
        rib = (
            md.CrossSection(np.asarray(path, float))
            .extrude(1.75)
            .translate((0, 0, -0.875))
            .rotate((90, 0, 0))
        )
        spokes.append(rib.rotate((0, 0, angle)))
    m = M.batch_boolean([flange, hub(male)] + spokes, md.OpType.Add).simplify(0.003)
    assert m.status() == md.Error.NoError and len(m.decompose()) == 1
    d = m.to_mesh()
    a = tr.Trimesh(d.vert_properties[:, :3], d.tri_verts)
    assert a.is_volume
    a.export(OUTPUT / (name + ".stl"))
    b = tr.load(OUTPUT / (name + ".stl"))
    print(name, b.extents, "mm")
    assert b.is_volume and b.is_watertight
    return m


def check(A, B):
    # Axial assembly check while turning the mating halves together.
    back = B.rotate((180, 0, 0))

    def mate(d):
        return back.rotate((0, 0, d * 360 / pitch)).translate((0, 0, 64 + d))

    for d in [15.0, 11.25, 8.0, 5.2, 3.9, 2.6, 1.3, 0.25, 0.0]:
        b = mate(d)
        overlap = (A ^ b).volume()
        print("assembled residual gap", d, "collision mm3", round(overlap, 7))
        assert abs(overlap) < 0.00001
    # Verify the thread actually locks when pulled axially without rotating.
    lock = (A ^ mate(0).translate((0, 0, 1.4))).volume()
    print("thread overlap if pulled straight", lock)
    assert lock > 100


if __name__ == "__main__":
    flange = discs()
    A = build_half(True, flange)
    B = build_half(False, flange)
    check(A, B)
