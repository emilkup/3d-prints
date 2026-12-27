# SPDX-License-Identifier: MIT
"""Generate two sizes of AMS lite spool adapters and matching fit rings."""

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


def adapter(h, diameter):
    # Grow just the tips, keeping the roots and the 55.2 mm bore fixed.
    extra = (diameter - 77) / 2
    bore = 27.6
    sleeve = circle(0, 0, bore + 2.35)
    u = np.linspace(0, 1, 110)
    a = np.deg2rad(53 * u)
    r = 29.2 + (37.65 - 29.2) * (1 - (1 - u) ** 1.85)
    r += extra * u * u * (3 - 2 * u)
    finger = sh.LineString(np.column_stack([r * np.cos(a), r * np.sin(a)])).buffer(
        0.85, quad_segs=12
    )
    poly = sh.union_all(
        [sleeve]
        + [af.rotate(finger, angle, origin=(0, 0)) for angle in range(0, 360, 60)]
    )
    poly = (
        poly.buffer(1.3, quad_segs=14)
        .buffer(-1.3, quad_segs=14)
        .simplify(0.003, preserve_topology=True)
    )
    poly = poly - circle(0, 0, bore)
    assert poly.is_valid and len(poly.interiors) == 1
    contours = rings(poly)

    def points(dr, di):
        out, inside = contours
        radius = np.linalg.norm(out, axis=1)
        # Lead-in on fingers, unchanged at their roots.
        taper = np.clip((radius - 30.7) / 5.5, 0, 1)
        return [out * (1 - dr * taper / radius)[:, None], inside * (1 + di / bore)]

    def band(z, dr, di, cap):
        ps = points(dr, di)
        assert sh.Polygon(ps[0], [ps[1]]).is_valid
        off = sum(len(v) for v in verts)
        p = np.concatenate(ps)
        verts.append(np.column_stack([p, np.full(len(p), z)]))
        if off:
            start = 0
            for c in ps:
                i = np.arange(len(c)) + start + off
                j = np.roll(i, -1)
                faces.extend(
                    [
                        np.column_stack([i - len(p), j - len(p), j]),
                        np.column_stack([i - len(p), j, i]),
                    ]
                )
                start += len(c)
        if cap:
            f = md.triangulate(ps, allow_convex=False)
            faces.append((f if cap == "top" else f[:, ::-1]) + off)

    verts = []
    faces = []
    if h < 2.0:
        band(0, 0, 0.24, "bottom")
        band(0.24, 0, 0, None)
        band(h - 0.48, 0, 0, None)
        band(h - 0.24, 0.18, 0, None)
        band(h, 0.36, 0.24, "top")
    else:
        dz = 3.6
        dr = 2.7
        band(0, 0, 0.60, "bottom")
        band(0.6, 0, 0, None)
        band(h - dz, 0, 0, None)
        band(h - 0.6, dr * (1 - 0.6 / dz), 0, None)
        band(h, dr, 0.60, "top")
    m = tr.Trimesh(np.concatenate(verts), np.concatenate(faces), process=False)
    assert m.is_volume and m.euler_number == 0
    return m


def add_dots(m, h):
    a = md.Manifold(md.Mesh64(np.array(m.vertices), np.array(m.faces, dtype=np.uint64)))
    rings0 = sorted(
        m.section(plane_normal=(0, 0, 1), plane_origin=(0, 0, h - 0.001)).discrete,
        key=lambda v: sh.Polygon(v[:, :2]).area,
        reverse=True,
    )
    poly = sh.Polygon(rings0[0][:, :2], [rings0[1][:, :2]])
    for deg in (6.6, 11.30):
        theta = np.radians(deg)
        x, y = 29.88 * np.cos(theta), 29.88 * np.sin(theta)
        gap = sh.Point(x, y).distance(poly.boundary) - 0.82
        assert gap > 0.4
        a -= md.Manifold.cylinder(1.0, 0.82, 0.82, 32).translate((x, y, h - 0.51))
    assert a.status() == md.Error.NoError and len(a.decompose()) == 1
    raw = a.to_mesh()
    out = tr.Trimesh(raw.vert_properties[:, :3], raw.tri_verts)
    assert out.euler_number == 0

    return out


def build_pair(diameter, marked):
    sections = []
    for part, height in (("adapter", 52.0), ("fit-ring", 1.16)):
        mesh = adapter(height, diameter)
        if marked:
            mesh = add_dots(mesh, height)
        path = OUTPUT / f"{part}-{diameter:.1f}.stl"
        mesh.export(path)
        mesh = tr.load_mesh(path)
        assert mesh.is_volume and mesh.euler_number == 0
        spans = 2 * np.linalg.norm(mesh.vertices[:, :2], axis=1)
        assert abs(spans.min() - 55.2) < 0.001 and abs(spans.max() - diameter) < 0.002
        # Compare the two parts below their lead-ins and above the bottom bevel.
        section = mesh.section(plane_normal=(0, 0, 1), plane_origin=(0, 0, 0.62))
        assert len(section.discrete) == 2
        sections.append(sh.MultiLineString([t[:, :2] for t in section.discrete]))
        print(path.name, mesh.extents, "mm")
    assert sections[0].hausdorff_distance(sections[1]) < 0.002


if __name__ == "__main__":
    build_pair(78.5, marked=True)
    build_pair(79.5, marked=False)
