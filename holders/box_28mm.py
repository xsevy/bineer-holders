import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bineer import OVERLAP, PLATE_FACE, SAFE_Y_MIN, SAFE_Y_MAX, attach, box, export, mounts_centered

BOX = 28.0
CLEARANCE = 1.0
WALL = 3.0
LENGTH = 150.0
FRONT_H = 30.0
PITCH = 100.0

back_front = PLATE_FACE - WALL
inner_front = back_front - BOX - CLEARANCE
outer_front = inner_front - WALL
x0, x1 = -LENGTH / 2, LENGTH / 2

tray = (
    box(x0, x1, SAFE_Y_MIN, SAFE_Y_MAX, back_front, PLATE_FACE + OVERLAP)
    .union(box(x0, x1, SAFE_Y_MIN, SAFE_Y_MIN + WALL, outer_front, PLATE_FACE + OVERLAP))
    .union(box(x0, x1, SAFE_Y_MIN, SAFE_Y_MIN + WALL + FRONT_H, outer_front, inner_front))
    .edges("|X")
    .fillet(1.0)
)

export(attach(tray, mounts_centered(0, PITCH)), "box_28mm")
