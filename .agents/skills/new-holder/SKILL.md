---
name: new-holder
description: Design a new 3D-printable holder, shelf, tray or hook for a Bineer slat tool board in this repo. Use when the user asks for a holder or mount for any object (a box, tool, bottle, spool, cable, etc.).
---

# New Bineer holder

1. Read `AGENTS.md` in the repo root, the whole file, before doing anything else. It defines the coordinate frame, the safe zones, the validation rules and the print orientation. Do not skip this step, even if you think you remember the rules.
2. Collect the requirements. Ask only for what is missing, one or two questions at a time:
   - the size of the object, in the orientation it will sit in the holder;
   - how the object is held: standing in a tray, hanging on a hook, lying on a shelf, or clamped;
   - the holder length along the board and how many objects it holds;
   - any constraints: weight, access from the top or front, a label that must stay visible.
   If the user gives a reference model or a photo, first find out which part goes into the board. Do not guess from the geometry.
3. Propose a short design: the shape, the main dimensions with clearance, the number of clips and their pitch, and the expected print size. Wait for approval before writing code.
4. Create `holders/<name>.py`, using `holders/box_28mm.py` as the template:
   - define `DESCRIPTION` and `build()` returning `(body, mount_xs)`;
   - put every dimension in an upper-case constant at the top;
   - build the body in the clip frame, in front of the plate only, attached within `SAFE_Y_MIN..SAFE_Y_MAX`;
   - for a hook-type holder, attach the hook arm to the front of the body. Keep the arm at least 5 mm thick, and give it a raised tip so items do not slide off;
   - use 2 or more clips for anything wider than ~40 mm or heavier than a few hundred grams.
5. Run `uv run python build.py <name>`. If validation fails, fix the model. Do not weaken the validation in `bineer.py` to make the model pass.
6. Look at `docs/<name>.png` yourself, then show it to the user. Check that the clips are on the board side, the spring finger is at the top and the body faces away from the board.
7. Tell the user where the 3MF is (`out/<name>.3mf`) and how to print it:
   - it stands on its end, as exported;
   - it needs tree supports from the build plate under the clips, with none in the spring finger gap;
   - it needs a brim if it is taller than 100 mm.
   Suggest a short test print with one clip for a new design.
8. Commit only when the user asks. Include `holders/<name>.py`, `docs/<name>.png` and the regenerated `README.md`. Never commit `out/`.
9. At the end, add anything new you learned about the board or the clip to `AGENTS.md`, and fix any rules there that turned out to be wrong.
