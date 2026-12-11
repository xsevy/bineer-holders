from functools import cache
from pathlib import Path

import cadquery as cq
import matplotlib
import numpy as np
import trimesh

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "out"
DOCS_DIR = ROOT / "docs"

CLIP_WIDTH = 12.0
PLATE_FACE = -7.3
BOARD_FACE = -4.1
SAFE_Y_MIN = 40.0
SAFE_Y_MAX = 78.0
OVERLAP = 0.2

CLIP_PROFILE = [
    ((25.8, 1.1), 0.6),
    ((36.4, 1.1), 1.0),
    ((40.3, BOARD_FACE), 1.0),
    ((76.8, BOARD_FACE), 0.4),
    ((76.8, -1.7), 0.4),
    ((66.5, -2.84), 1.8),
    ((66.5, 0.25), 0.6),
    ((80.0, 2.05), 2.5),
    ((80.0, PLATE_FACE), 2.5),
    ((38.5, PLATE_FACE), 1.5),
    ((34.8, -2.1), 1.0),
    ((25.8, -2.1), 1.8),
]

TOL = 0.05
NEAR_BOARD_DEPTH = 5.0
MIN_CONTACT_HEIGHT = 10.0
MESH_TOLERANCE = 0.02
MESH_ANGULAR_TOLERANCE = 0.1


class ValidationError(Exception):
    pass


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _rounded_polygon(corners, segments=12):
    points = []
    n = len(corners)
    for i, (p, r) in enumerate(corners):
        p = np.array(p)
        u = np.array(corners[i - 1][0]) - p
        v = np.array(corners[(i + 1) % n][0]) - p
        u /= np.linalg.norm(u)
        v /= np.linalg.norm(v)
        half = np.arccos(np.clip(u @ v, -1, 1)) / 2
        t1 = p + u * r / np.tan(half)
        t2 = p + v * r / np.tan(half)
        bisector = (u + v) / np.linalg.norm(u + v)
        center = p + bisector * r / np.sin(half)
        a1 = np.arctan2(*(t1 - center)[::-1])
        a2 = np.arctan2(*(t2 - center)[::-1])
        sweep = (a2 - a1 + np.pi) % (2 * np.pi) - np.pi
        for k in range(segments + 1):
            a = a1 + sweep * k / segments
            points.append(tuple(center + r * np.array([np.cos(a), np.sin(a)])))
    return points


@cache
def clip():
    return cq.Workplane("YZ").polyline(_rounded_polygon(CLIP_PROFILE)).close().extrude(CLIP_WIDTH)


def mounts_centered(center_x, pitch, count=2):
    first = center_x - pitch * (count - 1) / 2 - CLIP_WIDTH / 2
    return [first + i * pitch for i in range(count)]


def _bbox(wp):
    return wp.findSolid().BoundingBox()


def validate_body(body):
    if not body.solids().vals():
        raise ValidationError("body has no solids")
    bb = _bbox(body)
    if bb.zmax > PLATE_FACE + OVERLAP + TOL:
        raise ValidationError(f"body reaches z={bb.zmax:.2f}, behind the plate face, keep z <= {PLATE_FACE + OVERLAP}")
    if bb.ymin >= SAFE_Y_MIN - TOL and bb.ymax <= SAFE_Y_MAX + TOL:
        return
    near = body.intersect(box(bb.xmin - 1, bb.xmax + 1, bb.ymin - 1, bb.ymax + 1, PLATE_FACE - NEAR_BOARD_DEPTH, bb.zmax + 1))
    if near.solids().vals():
        nb = _bbox(near)
        if nb.ymin < SAFE_Y_MIN - TOL or nb.ymax > SAFE_Y_MAX + TOL:
            raise ValidationError(
                f"body within {NEAR_BOARD_DEPTH} mm of the plate spans y={nb.ymin:.1f}..{nb.ymax:.1f}, allowed {SAFE_Y_MIN}..{SAFE_Y_MAX}"
            )


def validate_mounts(body, mount_xs):
    xs = sorted(mount_xs)
    if not xs:
        raise ValidationError("at least one clip is required")
    for a, b in zip(xs, xs[1:]):
        if b - a < CLIP_WIDTH:
            raise ValidationError(f"clips at x={a} and x={b} overlap, pitch must be >= {CLIP_WIDTH}")
    for x in xs:
        contact = body.intersect(box(x, x + CLIP_WIDTH, SAFE_Y_MIN, SAFE_Y_MAX, PLATE_FACE - TOL, PLATE_FACE + OVERLAP))
        cb = _bbox(contact) if contact.solids().vals() else None
        if cb is None or cb.xmin > x + TOL or cb.xmax < x + CLIP_WIDTH - TOL or cb.ylen < MIN_CONTACT_HEIGHT:
            raise ValidationError(
                f"clip at x={x}..{x + CLIP_WIDTH} needs body material at the plate face over its full width and >= {MIN_CONTACT_HEIGHT} mm high"
            )


def _mesh(wp):
    vertices, triangles = wp.val().tessellate(MESH_TOLERANCE, MESH_ANGULAR_TOLERANCE)
    return trimesh.Trimesh([v.toTuple() for v in vertices], triangles)


def assemble(body, mount_xs):
    validate_body(body)
    validate_mounts(body, mount_xs)
    result = body
    for x in mount_xs:
        result = result.union(clip().translate((x, 0, 0)))
    solids = result.solids().vals()
    if len(solids) != 1:
        raise ValidationError(f"result has {len(solids)} solids, expected 1")
    if not solids[0].isValid():
        raise ValidationError("result solid is not valid")
    wall = result.rotate((0, 0, 0), (1, 0, 0), 90)
    mesh = _mesh(wall)
    if not mesh.is_watertight:
        raise ValidationError("result mesh is not watertight")
    return wall, mesh


def _print_orientation(mesh):
    m = mesh.copy()
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    m.apply_translation(-m.bounds[0])
    m.apply_translation([-m.extents[0] / 2, -m.extents[1] / 2, 0])
    return m


def preview(mesh, png_path):
    v, f = trimesh.remesh.subdivide_to_size(mesh.vertices, mesh.faces, 4)
    m = trimesh.Trimesh(v, f)
    light = np.array([0.4, -0.6, 0.7])
    light /= np.linalg.norm(light)
    shade = 0.25 + 0.75 * np.clip(m.face_normals @ light, 0, 1)
    colors = np.c_[0.2 + 0.5 * shade, 0.45 + 0.45 * shade, 0.75 + 0.25 * shade, np.ones_like(shade)]
    views = [(20, -60, "front"), (15, -130, "board side"), (0, 0, "side profile"), (10, -90, "straight on")]
    center = m.bounds.mean(0)
    radius = m.extents.max() / 2.6
    fig = plt.figure(figsize=(16, 12))
    for i, (elev, azim, title) in enumerate(views):
        ax = fig.add_subplot(2, 2, i + 1, projection="3d")
        ax.add_collection3d(Poly3DCollection(m.triangles, facecolors=colors, lw=0))
        for k, setter in enumerate([ax.set_xlim, ax.set_ylim, ax.set_zlim]):
            setter(center[k] - radius, center[k] + radius)
        ax.set_box_aspect((1, 1, 1))
        ax.view_init(elev, azim)
        ax.set_title(title)
        ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(png_path, dpi=75)
    plt.close(fig)


def outputs(name):
    base = OUT_DIR / name
    return [base.with_suffix(s) for s in (".step", ".stl", ".3mf")] + [DOCS_DIR / f"{name}.png"]


def make(name, body, mount_xs):
    for path in outputs(name):
        path.unlink(missing_ok=True)
    wall, mesh = assemble(body, mount_xs)
    step, stl, mf3, png = outputs(name)
    OUT_DIR.mkdir(exist_ok=True)
    DOCS_DIR.mkdir(exist_ok=True)
    cq.exporters.export(wall, str(step))
    mesh.export(stl)
    printable = _print_orientation(mesh)
    printable.export(mf3)
    preview(mesh, png)
    print(f"print size {np.round(printable.extents, 1).tolist()} mm, written {', '.join(p.name for p in (step, stl, mf3, png))}")
