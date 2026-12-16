"""Preview loose files. Move a single explicit choice without replacing a target."""
import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile

import settings


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            h.update(block)
    return h.digest()


def classify(file, cfg):
    lower = file.name.lower()
    if lower.endswith(".dmg") or (lower.endswith(".txt") and file.stat().st_size < 100):
        return None, "review only"
    if "wi-fi" in lower or "wifi" in lower:
        return None, "review only"
    for pattern, key in cfg["patterns"].items():
        if fnmatch.fnmatchcase(lower, pattern.lower()):
            return key, "name"
    for key, extensions in cfg["extensions"].items():
        if file.suffix.lower()[1:] in extensions:
            return key, "extension"
    return None, "unknown"


def plan(cfg):
    root = Path(cfg["directory"])
    entries = sorted(root.iterdir())
    folders = {p.name: p for p in entries if not p.is_symlink() and p.is_dir() and not p.name.startswith(".")}
    for file in entries:
        if file.name.startswith(".") or file.is_symlink() or not file.is_file():
            continue
        key, reason = classify(file, cfg)
        folder = folders.get(cfg["folders"].get(key))
        if folder is None:
            yield file, None, "missing folder" if key else reason
            continue
        dest = folder / file.name
        if dest.is_symlink() or dest.exists():
            identical = (not dest.is_symlink() and dest.is_file()
                         and file.stat().st_size == dest.stat().st_size and digest(file) == digest(dest))
            yield file, None, "duplicate" if identical else "conflict"
        else:
            yield file, dest, reason


def preview(cfg):
    count = pending = 0
    print("File | Destination | Reason")
    for file, dest, reason in plan(cfg):
        print(json.dumps(file.name, ensure_ascii=False), "|",
              json.dumps(dest.parent.name, ensure_ascii=False) if dest else "-", "|", reason)
        count += int(bool(dest))
        pending += int(not dest)
    print("Ready %d | Review %d | Moved 0 | Deleted 0" % (count, pending))


def move(cfg, name, folder):
    for file, dest, _ in plan(cfg):
        if file.name == name and dest and dest.parent.name == folder:
            # Atomic no-replace on filesystems with hard links. Never fall back to overwrite.
            os.link(file, dest, follow_symlinks=False)
            if dest.is_symlink() or not file.samefile(dest):
                raise ValueError("Check both files before continuing.")
            file.unlink()
            print("Moved 1 | Deleted 0")
            preview(cfg)
            return
    raise ValueError("No matching move. Preview the folder again.")


def example():
    path = Path(__file__).with_name("example.json")
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        fixture = json.loads(path.read_text(encoding="utf-8"))
        for name in fixture["folders"] + fixture["files"]:
            if Path(name).name != name or name in ("", ".", ".."):
                raise ValueError("Check the example names.")
            item = root / name
            if name in fixture["folders"]:
                item.mkdir()
            else:
                item.write_text("sample", encoding="utf-8")
        cfg = settings.read(settings.DEFAULTS)
        cfg["directory"] = tmp
        preview(cfg)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["setup", "example", "preview", "move", "config"])
    parser.add_argument("--directory")
    parser.add_argument("--file")
    parser.add_argument("--to")
    args = parser.parse_args()
    if args.command == "example":
        example()
    elif args.command == "setup":
        settings.setup(args.directory)
    else:
        cfg = settings.load(args.directory)
        if args.command == "preview":
            preview(cfg)
        elif args.command == "config":
            print(json.dumps(cfg, ensure_ascii=False, indent=2))
        elif args.file and args.to:
            move(cfg, args.file, args.to)
        else:
            parser.error("Choose one file and destination with --file and --to.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, TypeError, AttributeError, KeyError) as exc:
        sys.exit("Check the folder and configuration before retrying. " + str(exc))
