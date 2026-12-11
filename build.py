import argparse
import importlib
import pkgutil
import re
import sys
import traceback

import holders
from bineer import DOCS_DIR, ROOT, ValidationError, make

README = ROOT / "README.md"
CATALOG_RE = re.compile(r"(<!-- catalog:start -->).*?(<!-- catalog:end -->)", re.S)
NAME_RE = re.compile(r"^[a-z0-9_]+$")


def available():
    return sorted(m.name for m in pkgutil.iter_modules(holders.__path__) if NAME_RE.match(m.name))


def load(name):
    return importlib.import_module(f"holders.{name}")


def build(name):
    print(f"== {name}")
    body, mount_xs = load(name).build()
    make(name, body, mount_xs)


def catalog_entry(name):
    try:
        description = load(name).DESCRIPTION
    except Exception as e:
        print(f"warning: holders/{name}.py cannot be loaded for the catalog: {e}", file=sys.stderr)
        description = "fails to load"
    image = DOCS_DIR / f"{name}.png"
    preview = f"![{name}](docs/{name}.png)" if image.is_file() else "no preview yet"
    return f"### `{name}`\n\n{description}\n\n`uv run python build.py {name}`\n\n{preview}\n"


def update_catalog():
    text = README.read_text()
    if len(CATALOG_RE.findall(text)) != 1:
        raise ValidationError("README.md must contain exactly one <!-- catalog:start --> ... <!-- catalog:end --> block")
    entries = "\n".join(catalog_entry(name) for name in available())
    updated = CATALOG_RE.sub(lambda m: f"{m.group(1)}\n\n{entries}\n{m.group(2)}", text)
    if updated != text:
        README.write_text(updated)
        print("README.md catalog updated")


def main():
    names = available()
    parser = argparse.ArgumentParser(description="Build Bineer board holders")
    parser.add_argument("names", nargs="*", metavar="name", help=f"one of: {', '.join(names)}")
    parser.add_argument("--all", action="store_true", help="build every holder")
    parser.add_argument("--list", action="store_true", help="list available holders")
    args = parser.parse_args()
    if args.list:
        print("\n".join(names))
        return 0
    unknown = [n for n in args.names if n not in names]
    if unknown:
        parser.error(f"unknown holder {', '.join(unknown)}, available: {', '.join(names)}")
    selected = names if args.all else args.names
    if not selected:
        parser.error("give a holder name or --all")
    failed = []
    for name in selected:
        try:
            build(name)
        except ValidationError as e:
            print(f"error: {name}: {e}", file=sys.stderr)
            failed.append(name)
        except Exception:
            traceback.print_exc()
            failed.append(name)
    try:
        update_catalog()
    except ValidationError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    if failed:
        print(f"failed: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
