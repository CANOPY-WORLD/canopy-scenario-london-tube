"""Verify the catalog, manifest and every payload. Requires Python 3.9 or newer."""
import hashlib
import json
from pathlib import Path, PurePosixPath


def digest(path):
    with path.open("rb") as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
        return h.hexdigest()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check(root):
    catalog = json.loads((root / "catalog.json").read_bytes())
    require(catalog["kind"] == "canopy.scenario-data" and catalog["schema_version"] == "1.0.0", "catalog contract")
    total = 0
    for entry in catalog["snapshots"]:
        name = entry["id"]
        require(name == PurePosixPath(name).name and name not in ("", ".", ".."), name)
        folder = root / "snapshots" / name
        manifest_path = folder / "manifest.json"
        require(not any(p.is_symlink() for p in root.rglob("*")), "symbolic link")
        require(entry["manifest"] == f"snapshots/{name}/manifest.json", "manifest path")
        require(digest(manifest_path) == entry["sha256"], "manifest SHA-256")
        m = json.loads(manifest_path.read_bytes())
        sid = catalog["scenario_id"]
        require(m["snapshot"] == name and m["scenario_id"] == sid, "manifest identity")
        listed = set()
        size = 0
        for row in m["files"]:
            rel = row["path"]
            p = PurePosixPath(rel)
            require(not p.is_absolute() and ".." not in p.parts and p.as_posix() == rel and rel != "manifest.json", rel)
            require(rel not in listed and row["viewer_path"] == f"scenes/{sid}/{rel}", rel)
            real = folder / rel
            require(real.stat().st_size == row["bytes"] and digest(real) == row["sha256"], rel)
            listed.add(rel)
            size += row["bytes"]
        require(len(listed) == entry["files"], "file count")
        actual = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
        require(actual == listed | {"manifest.json"}, "inventory mismatch")
        require(size == entry["bytes"] == m["bytes"], "byte total")
        print(sid, name, len(listed), size, entry["sha256"])
        total += size
    require({p.name for p in (root / "snapshots").iterdir()} == {v["id"] for v in catalog["snapshots"]}, "unlisted snapshot")
    require(sum(p.stat().st_size for p in root.rglob("*") if p.is_file()) <= 950_000_000, "site capacity")
    require(all(p.stat().st_size < 100 * 1024**2 for p in root.rglob("*") if p.is_file()), "Git payload limit")
    return total


if __name__ == "__main__":
    check(Path(__file__).resolve().parents[1])
