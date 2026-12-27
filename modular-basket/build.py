# SPDX-License-Identifier: MIT
"""Export three interlocking tiles and a clip, then check the full assembly in mm."""

from pathlib import Path

import manifold3d as md
import numpy as np
import shapely as sh
import trimesh as tr
from shapely import affinity as af

OUT = Path(__file__).resolve().parent

M = md.Manifold


def extrude_between(shape, z, zb=0):
    assert shape.is_valid and shape.geom_type == "Polygon"
    p = sh.orient_polygons(shape)
    contours = [np.array(c.coords[:-1]) for c in [p.exterior, *p.interiors]]
    return md.CrossSection(contours).extrude(z - zb).translate((0, 0, zb))


def export_part(sol, name):
    assert sol.status() == md.Error.NoError and len(sol.decompose()) == 1, (
        sol.status(),
        len(sol.decompose()),
    )
    b = sol.to_mesh()
    m = tr.Trimesh(b.vert_properties[:, :3], b.tri_verts)
    assert m.is_volume and m.is_winding_consistent and m.is_watertight
    m.export(OUT / ("basket-" + name + ".stl"))
    m = tr.load(OUT / ("basket-" + name + ".stl"))
    assert m.is_volume and m.is_winding_consistent and m.is_watertight
    print(name, m.extents.round(2), round(m.volume / 1000, 2), "cm3", len(m.faces))
    return m


def roundrect(x, y, w, h, r):
    return sh.box(x + r, y + r, x + w - r, y + h - r).buffer(r, quad_segs=8)


PITCH = 148.0
HEIGHT = 90.20
FLOOR = 2.84
wall = 2.7
seam = 0.21


def make_tile(index):
    left = index == 0
    right = index == 2
    pts = []

    def edge(p, q, join):
        p, q = map(np.array, (p, q))
        a = (q - p) / PITCH
        b = np.array([a[1], -a[0]])
        pts.append(p)
        if join:
            for mid, sg in [(29, 1), (59, -1), (89, 1), (119, -1)]:
                for s, t in ((-6, 0), (-9.1, 7.3), (9.1, 7.3), (6, 0)):
                    pts.append(p + (mid + s) * a + t * sg * b)

    edge((0, 0), (PITCH, 0), False)
    edge((PITCH, 0), (PITCH, PITCH), not right)
    edge((PITCH, PITCH), (0, PITCH), True)
    edge((0, PITCH), (0, 0), not left)
    outline = sh.Polygon(pts)
    # Round off both inward and outward vertices with matching radii
    outer = roundrect(
        0 if left else -30,
        0,
        PITCH + 30 if left or right else PITCH + 60,
        PITCH + 30,
        11,
    )
    outline = outline.intersection(outer)
    base = (
        outline.buffer(-0.85, quad_segs=5)
        .buffer(1.70, quad_segs=6)
        .buffer(-0.85 - seam, quad_segs=5)
    )
    base = base.simplify(0.009)
    assert base.is_valid
    apertures = [
        roundrect(a - 12.4, b - 12.4, 24.8, 24.8, 4.2)
        for a in [29, 59, 89, 119]
        for b in [29, 59, 89, 119]
    ]
    section = base.difference(sh.union_all(apertures)).simplify(0.015)
    shape = extrude_between(section, FLOOR)
    rim = (
        outer.buffer(-seam)
        .difference(outer.buffer(-seam - wall))
        .intersection(sh.box(seam, seam, PITCH - seam, PITCH - seam))
    )
    # Add two landing blocks for removable pins at each joint
    boss = roundrect(seam, seam, 15.8, 9.5, 1.2)
    through = roundrect(8.35 - 3.5, seam + 4.75 - 2.6, 7, 5.2, 0.9)

    def mapwall(a, which):
        if which == "left":
            return a
        if which == "right":
            return af.scale(a, xfact=-1, origin=(PITCH / 2, 0))
        if which == "ls":
            return af.affine_transform(a, [0, 1, -1, 0, 0, PITCH])
        if which == "rs":
            return af.affine_transform(a, [0, -1, -1, 0, PITCH, PITCH])

    ends = ["ls" if left else "left", "rs" if right else "right"]
    rim = sh.union_all([rim] + [mapwall(boss, s) for s in ends]).simplify(0.004)
    assert base.buffer(0.32).contains(rim)
    body = extrude_between(rim, HEIGHT, FLOOR - 0.20)
    # Openings end in 45 deg haunches with 3.2 mm bridges
    voids = []
    centers = np.linspace(24.8, PITCH - 24.8, 7)
    for x in centers:
        w = 6.01
        pts = [
            (x - w, 11.0),
            (x - w + 2.35, 8.65),
            (x + w - 2.35, 8.65),
            (x + w, 11),
            (x + w, HEIGHT - 9.9),
            (x + 1.6, HEIGHT - 9.9 + w - 1.6),
            (x - 1.6, HEIGHT - 9.9 + w - 1.6),
            (x - w, HEIGHT - 9.9),
        ]
        aperture = sh.Polygon(pts).buffer(-1.6).buffer(1.6, quad_segs=6).simplify(0.014)
        v = extrude_between(aperture, 4.5, -1).transform(
            [[1, 0, 0, 0], [0, 0, -1, 4], [0, 1, 0, 0]]
        )
        voids.append(v)
        if left:
            voids.append(v.mirror((1, -1, 0)))
        if right:
            voids.append(
                v.mirror((1, -1, 0)).mirror((1, 0, 0)).translate((PITCH, 0, 0))
            )
    for s in ends:
        voids.append(extrude_between(mapwall(through, s), HEIGHT + 1, HEIGHT - 18.0))
    solid = shape + (body - M.batch_boolean(voids, md.OpType.Add))
    name = ["left", "center", "right"][index]
    out = export_part(solid, name)
    return out, base


def make_clip():
    bar = extrude_between(roundrect(-15.3, -4.75, 30.6, 9.5, 1.7), 2.6)
    for sx in [-8.35, 8.35]:
        # 0.28 mm clearance per side and a lead bevel
        a = roundrect(-3.22, -2.32, 6.44, 4.64, 0.9)
        peg = extrude_between(a, 17.0, 2.38)
        end = (
            md.CrossSection([np.array(sh.orient_polygons(a).exterior.coords[:-1])])
            .extrude(1.2, scale_top=(0.72, 0.67))
            .translate((0, 0, 16.99))
        )
        bar += (peg + end).translate((sx, 0, 0))
    return export_part(bar, "clip")


if __name__ == "__main__":
    pins = make_clip()
    maps = []
    solids = []
    for i in range(3):
        q, base = make_tile(i)
        maps.append(af.translate(base, xoff=i * PITCH))
        q.apply_translation([i * PITCH, 0, 0])
        solids.append(q)
    maps = maps + [af.rotate(b, 180, origin=(1.5 * PITCH, PITCH)) for b in maps]
    solids = solids + [
        x.copy().apply_transform(
            tr.transformations.rotation_matrix(
                np.pi, [0, 0, 1], [1.5 * PITCH, PITCH, 0]
            )
        )
        for x in solids
    ]

    for i, a in enumerate(maps):
        for b in maps[:i]:
            dist = a.distance(b)
            assert dist >= 0.37

    # Place all clips and check assembled solids
    def as_solid(t):
        return M(
            md.Mesh(np.array(t.vertices, dtype="f"), np.array(t.faces, dtype=np.uint32))
        )

    wallpieces = [as_solid(x) for x in solids]
    for i, piece in enumerate(wallpieces):
        for q in wallpieces[:i]:
            assert (piece ^ q).is_empty()
    # Six seams, two per long wall and one per short wall.
    for x, y, a in [
        (148, seam + 4.75, 0),
        (296, seam + 4.75, 0),
        (148, 296 - seam - 4.75, 0),
        (296, 296 - seam - 4.75, 0),
        (seam + 4.75, 148, 90),
        (444 - seam - 4.75, 148, 90),
    ]:
        cap = as_solid(pins).rotate((180, 0, a)).translate((x, y, HEIGHT + 2.601))
        assert not any((cap ^ t).volume() > 0.0001 for t in wallpieces)
        assert (
            sum(
                (cap.translate((0, 0, -0.025)) ^ t).volume() > 0.001 for t in wallpieces
            )
            == 2
        )
    print("assembly OK")
