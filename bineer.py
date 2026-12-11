from pathlib import Path

import cadquery as cq
import matplotlib
import numpy as np
import trimesh
from OCP.STEPControl import STEPControl_Reader

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

ROOT = Path(__file__).resolve().parent
PIN_STEP = ROOT / "reference" / "hanger_pin_s.stp"
OUT_DIR = ROOT / "out"

CLIP_WIDTH = 12.0
PLATE_FACE = -7.2
PLATE_Y_STRAIGHT = 37.0
SAFE_Y_MIN = 40.0
SAFE_Y_MAX = 78.0
OVERLAP = 0.2


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane().box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def load_pin():
    reader = STEPControl_Reader()
    reader.ReadFile(str(PIN_STEP))
    reader.TransferRoots()
    return cq.Workplane().add(cq.Shape.cast(reader.OneShape()))


def clip():
    return load_pin().intersect(box(-1, CLIP_WIDTH + 1, 0, 100, PLATE_FACE, 10))


def mounts_centered(center_x, pitch, count=2):
    first = center_x - pitch * (count - 1) / 2 - CLIP_WIDTH / 2
    return [first + i * pitch for i in range(count)]


def attach(body, mount_xs):
    c = clip()
    for x in mount_xs:
        body = body.union(c.translate((x, 0, 0)))
    return body


def check(wp):
    solid = wp.val()
    bb = solid.BoundingBox()
    print(f"valid={solid.isValid()} solids={len(wp.solids().vals())} size={bb.xlen:.1f}x{bb.ylen:.1f}x{bb.zlen:.1f}")
    return solid.isValid() and len(wp.solids().vals()) == 1


def _print_mesh(stl_path):
    m = trimesh.load(stl_path)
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


def export(wp, name):
    if not check(wp):
        raise SystemExit("model is not a single valid solid")
    OUT_DIR.mkdir(exist_ok=True)
    wall = wp.rotate((0, 0, 0), (1, 0, 0), 90)
    base = OUT_DIR / name
    cq.exporters.export(wall, f"{base}.step")
    cq.exporters.export(wall, f"{base}.stl", tolerance=0.02, angularTolerance=0.1)
    wall_mesh = trimesh.load(f"{base}.stl")
    print_mesh = _print_mesh(f"{base}.stl")
    print_mesh.export(f"{base}.3mf")
    preview(wall_mesh, f"{base}_preview.png")
    print(f"watertight={print_mesh.is_watertight} print_size={np.round(print_mesh.extents, 1).tolist()}")
    print(f"written {base}.step/.stl/.3mf/_preview.png")
