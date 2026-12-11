# bineer-holders

Parametric, 3D-printable accessories for Bineer slat tool boards (and compatible boards), generated with CadQuery.

Each accessory is a body attached to one or more parametric board clips. Clips hook behind the slat below and lock with a spring finger at the top.

## Usage

```sh
uv sync
uv run python build.py --list
uv run python build.py box_28mm
uv run python build.py --all
```

A build validates the holder and writes STEP, STL and a print-ready 3MF to `out/`, and a preview to `docs/`. It then refreshes the catalog below. If validation fails, that holder is not written and the build exits with an error.

See [AGENTS.md](AGENTS.md) for how the clip works, the design rules and how to add a new holder, written for both people and coding agents.

## Catalog

<!-- catalog:start -->

### `box_28mm`

150 mm tray for a 28 mm thick box, 30 mm front lip, 2 clips at 100 mm pitch

`uv run python build.py box_28mm`

![box_28mm](docs/box_28mm.png)

<!-- catalog:end -->
