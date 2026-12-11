# bineer-holders

Parametric, 3D-printable accessories for Bineer slat tool boards (and compatible boards), generated with CadQuery.

Each accessory reuses the board clip of the "Hanger pin S" from [Board hangers (Bineer and compatible)](https://makerworld.com/pl/models/1759254-board-hangers-bineer-and-compatible) on MakerWorld. That model is not included in this repo: download it yourself and save it as `reference/hanger_pin_s.stp`.

```sh
uv sync
uv run python holders/box_28mm.py
```

The script writes the STEP, STL, print-ready 3MF and a preview PNG to `out/`.

See [AGENTS.md](AGENTS.md) for how the clip works, the design rules and how to add a new accessory, written for both people and coding agents.

## Accessories

- `holders/box_28mm.py`: a 150 mm long tray for a 28 mm thick box, with 2 clips.
