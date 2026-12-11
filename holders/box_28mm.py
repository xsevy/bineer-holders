from bineer import OVERLAP, PLATE_FACE, SAFE_Y_MAX, SAFE_Y_MIN, box, mounts_centered

DESCRIPTION = "150 mm tray for a 28 mm thick box, 30 mm front lip, 2 clips at 100 mm pitch"

BOX = 28.0
CLEARANCE = 1.0
WALL = 3.0
LENGTH = 150.0
FRONT_H = 30.0
PITCH = 100.0


def build():
    back_front = PLATE_FACE - WALL
    inner_front = back_front - BOX - CLEARANCE
    outer_front = inner_front - WALL
    x0, x1 = -LENGTH / 2, LENGTH / 2
    body = (
        box(x0, x1, SAFE_Y_MIN, SAFE_Y_MAX, back_front, PLATE_FACE + OVERLAP)
        .union(box(x0, x1, SAFE_Y_MIN, SAFE_Y_MIN + WALL, outer_front, PLATE_FACE + OVERLAP))
        .union(box(x0, x1, SAFE_Y_MIN, SAFE_Y_MIN + WALL + FRONT_H, outer_front, inner_front))
        .edges("|X")
        .fillet(1.0)
    )
    return body, mounts_centered(0, PITCH)
