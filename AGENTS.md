# AGENTS.md

How to design 3D-printable accessories (holders, shelves, trays, hooks) for a **Bineer slat tool board** and compatible boards. Every accessory consists of one or more **clips**, which hang it on the board, and a **body** in front of them. `bineer.clip()` draws the clip as a parametric profile, so no external model is needed.

## Setup

1. Install the dependencies: `uv sync`.
2. Build a holder: `uv run python build.py <name>`. Use `--list` to see the holders and `--all` to build all of them.
3. The build writes STEP, STL and a print-ready 3MF to `out/` (git-ignored) and a preview to `docs/<name>.png`, then regenerates the README catalog between the `catalog` markers. Do not edit the catalog by hand.

## How the board and the clip work

- The board is made of horizontal slats with a lip. Accessories hang on it with **clips**: a flat vertical plate rests on the board face.
- At the bottom of the plate, a **joggle** (an offset of ~5 mm towards the board) tucks behind the lip of the slat below.
- At the top of the plate, a **spring finger** (a U-shaped latch behind the plate) presses against the board and holds the clip in place.
- Clips can sit anywhere along a slat, but not over a vertical gap between panels (the strips with square holes).
- `CLIP_PROFILE` in `bineer.py` is the clip cross-section: corner points `(y, z)` with fillet radii, extruded `CLIP_WIDTH` along `x`.

## Coordinate frame (clip frame, mm)

All models are built in this frame:

- `x`: width along the slat. One clip spans `x = 0..12` (`CLIP_WIDTH`).
- `y`: up. The straight plate runs from `y ≈ 39` to `y = 80`. Below it is the joggle (`y ≈ 26..35`), and the spring finger sits at `y ≈ 66.5..80`.
- `z`: towards the board is `+z`, towards the user is `-z`. The plate is 3.2 mm thick: its front face (away from the board) is `z = -7.3` (`PLATE_FACE`), and its back face, which rests on the board, is `z = -4.1` (`BOARD_FACE`).

`bineer.make()` rotates the model into wall orientation for STEP/STL and into print orientation for 3MF.

## Rules for the accessory body

- Build the body only in front of the plate: `z <= PLATE_FACE + OVERLAP`. The `OVERLAP` of 0.2 mm fuses the body with the clip into one solid.
- Keep the part attached to the plate between `y = SAFE_Y_MIN` (40) and `y = SAFE_Y_MAX` (78):
  - below 40 it would hit the lip of the slat underneath;
  - above 78 it would hit the slat above the spring finger.
- Anything that sticks out further from the board, such as shelf floors or front walls, can go higher or lower, but only once it is clear of the board.
- The body is 3.2 mm (the plate thickness) away from the board face. Wide back walls can collide with raised board details (panel edges, screw heads), so keep back walls as narrow as practical.
- Use at least 2 clips for anything wider than ~40 mm or carrying a torque. Place them with `mounts_centered(center_x, pitch, count)`. 100 mm pitch works for a 150 mm holder.
- Do not change the spring finger part of `CLIP_PROFILE` (the slot of ~1.5-2.5 mm between the finger and the plate) without a test print. It decides how tightly the clip holds.
- Wall thickness: 3 mm for PLA/PETG. Fillet the long edges (1 mm) to avoid cracks.
- Clearance for the held object: +1 mm on the critical dimension.

## Printing

- Print so that the **clip profile lies in the layer plane**: the accessory stands on its end, with the clip width (`x`) going up. In any other orientation the spring finger layers run across it and it snaps on the first use. `make()` writes the 3MF in this orientation.
- Clips that start above the bed need supports under their bottom faces. Use tree/organic supports, from the build plate only, and make sure no support fills the gap between the spring finger and the plate.
- Tall parts (>100 mm) need a brim.
- Print a short test piece with a single clip before a long print.

## Adding a new holder

1. Create `holders/<name>.py`. The name may only use lowercase letters, digits and `_`. Copy `holders/box_28mm.py` as a template.
2. The module must define:
   - `DESCRIPTION`: a one-line string for the README catalog;
   - `build()`: returns `(body, mount_xs)`. `body` is a CadQuery solid in the clip frame, without clips. `mount_xs` lists the left edges of the clips along `x`; `mounts_centered(...)` computes them.
3. Run `uv run python build.py <name>`. `bineer.make()` first deletes the old outputs of this holder, then `bineer.assemble()` validates the model. It stops with an error, and writes nothing, if:
   - the body reaches behind the plate face;
   - the body within `NEAR_BOARD_DEPTH` (5 mm) of the plate leaves the `SAFE_Y_MIN..SAFE_Y_MAX` band;
   - there is no clip, two clips overlap, or a clip is not backed by the body at the plate face over its full width and at least `MIN_CONTACT_HEIGHT` (10 mm) high;
   - the result is not a single valid solid, or its mesh is not watertight.
   With several names or `--all`, a failing holder does not stop the others; the exit code is 1 if any failed.
4. Check `docs/<name>.png`: the clips must be on the board side, with the spring finger at the top, and the body must face away from the board.
5. Commit the holder module, `docs/<name>.png` and the updated `README.md`.

## Workflow notes for agents

- When the user gives a reference model or a photo, first find out which part of it goes into the board. Do not guess from the geometry alone.
- Show the user `docs/<name>.png` before considering the model done.
- `out/` is git-ignored and is regenerated by the build. Commit `docs/<name>.png` and the README catalog.
