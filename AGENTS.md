# AGENTS.md

How to design 3D-printable accessories (holders, shelves, trays, hooks) for a **Bineer slat tool board** and compatible boards. Every accessory reuses the board clip of the "Hanger pin S" from the MakerWorld model [Board hangers (Bineer and compatible)](https://makerworld.com/pl/models/1759254-board-hangers-bineer-and-compatible) and adds its own body in front of it.

## Setup

1. Download the "Hanger pin S" STEP from the MakerWorld page above and save it as `reference/hanger_pin_s.stp`. It is not part of this repo, because it is the original author's file.
2. Install the dependencies: `uv sync`.
3. Build an accessory: `uv run python holders/box_28mm.py`. The files land in `out/`.

## How the board and the clip work

- The board is made of horizontal slats with a lip. Accessories hang on it with **clips**: a flat vertical plate rests on the board face.
- At the bottom of the plate, a **joggle** (an offset of ~5 mm towards the board) tucks behind the lip of the slat below.
- At the top of the plate, a **spring finger** (a U-shaped latch behind the plate) presses against the board and holds the clip in place.
- Clips can sit anywhere along a slat, but not over a vertical gap between panels (the strips with square holes).
- The original pin also has a 5 mm wide hook that sticks out towards the user. **That hook is the "useful" part of the pin, not the mount.** `bineer.clip()` cuts it off and keeps only the plate, the joggle and the spring finger.

## Coordinate frame (pin frame, mm)

All models are built in the frame of the original STEP:

- `x`: width along the slat. One clip spans `x = 0..12` (`CLIP_WIDTH`).
- `y`: up. The straight plate runs from `y ≈ 37` (`PLATE_Y_STRAIGHT`) to `y ≈ 80`. Below 37 is the joggle, and the spring finger sits at `y ≈ 67..77`.
- `z`: towards the board is `+z`, towards the user is `-z`. The plate front face (the side away from the board) is `z = -7.2` (`PLATE_FACE`). The board face is at about `z = -4`.

`export()` rotates the model into wall orientation for STEP/STL and into print orientation for 3MF.

## Rules for the accessory body

- Build the body only in front of the plate: `z <= PLATE_FACE + OVERLAP`. The `OVERLAP` of 0.2 mm fuses the body with the clip into one solid.
- Keep the part attached to the plate between `y = SAFE_Y_MIN` (40) and `y = SAFE_Y_MAX` (78):
  - below 40 it would hit the lip of the slat underneath;
  - above 78 it would hit the slat above the spring finger.
- Anything that sticks out further from the board, such as shelf floors or front walls, can go higher or lower, but only once it is clear of the board.
- The body is 3.2 mm (the plate thickness) away from the board face. Wide back walls can collide with raised board details (panel edges, screw heads), so keep back walls as narrow as practical.
- Use at least 2 clips for anything wider than ~40 mm or carrying a torque. Place them with `mounts_centered(center_x, pitch, count)`. 100 mm pitch works for a 150 mm holder.
- Never modify the spring finger geometry. It is tuned by the original author.
- Wall thickness: 3 mm for PLA/PETG. Fillet the long edges (1 mm) to avoid cracks.
- Clearance for the held object: +1 mm on the critical dimension.

## Printing

- Print so that the **clip profile lies in the layer plane**: the accessory stands on its end, with the clip width (`x`) going up. That matches how the original pin is printed. In any other orientation the spring finger layers run across it and it snaps on the first use. `export()` writes the 3MF in this orientation.
- Clips that start above the bed need supports under their bottom faces. Use tree/organic supports, from the build plate only, and make sure no support fills the gap between the spring finger and the plate.
- Tall parts (>100 mm) need a brim.
- Print a short test piece with a single clip before a long print.

## Adding a new accessory

1. Copy `holders/box_28mm.py` to `holders/<name>.py`.
2. Build the body in the pin frame with `box()` or any CadQuery operations, following the rules above.
3. Finish with `export(attach(body, mounts_centered(...)), "<name>")`.
4. Run it and check:
   - the output says `valid=True solids=1` and `watertight=True`;
   - `out/<name>_preview.png` shows the clips on the board side and the body facing away from the board, with the spring finger at the top.

## Workflow notes for agents

- When the user gives a reference model, first find out which part of it goes into the board. Look at a photo of the part mounted on the board; do not guess from the geometry alone.
- Show the user a preview image before considering the model done. Use `out/<name>_preview.png`.
- Do not commit the reference STEP or files in `out/`. They are derived from the original author's model.
