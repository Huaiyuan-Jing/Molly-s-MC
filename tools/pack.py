"""Build link-only Modrinth archives from the public version locks."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

LOCKS = Path(__file__).resolve().parents[1] / "packs"
VERSION = re.compile(r"\d+\.\d+\.\d+(?:-[a-z0-9]+(?:-[a-z0-9]+)*)?", re.ASCII)
JAR_NAME = re.compile(r"[A-Za-z0-9_.+() -]+\.jar", re.ASCII)
DOWNLOAD_HOSTS = {"cdn.modrinth.com", "edge.forgecdn.net", "maven.ftb.dev"}
HASH_LENGTHS = {"sha1": 40, "sha256": 64, "sha512": 128}
VARIANTS = ("prism", "manual")


def load_lock(path: Path) -> dict:
    lock = json.loads(path.read_text(encoding="utf-8"))
    if (not isinstance(lock, dict)
            or set(lock) != {"versionId", "name", "minecraft", "neoforge", "java", "mods"}
            or not isinstance(lock["versionId"], str) or not VERSION.fullmatch(lock["versionId"])
            or not all(isinstance(lock[key], str) and lock[key] for key in ("name", "minecraft", "neoforge"))
            or type(lock["java"]) is not int or lock["java"] <= 0
            or not isinstance(lock["mods"], list) or not lock["mods"]):
        raise ValueError(f"Invalid lock: {path.name}")
    names = set()
    for row in lock["mods"]:
        if not isinstance(row, dict) or set(row) not in (
            {"name", "side", "url", "size", "hashes"},
            {"name", "side", "url", "size", "hashes", "manual"},
        ):
            raise ValueError("Unexpected mod fields")
        name = row["name"]
        if not isinstance(name, str) or not JAR_NAME.fullmatch(name) or name.casefold() in names:
            raise ValueError(f"Unsafe or duplicate JAR name: {name!r}")
        names.add(name.casefold())
        if (row["side"] not in ("client", "server", "both")
                or type(row["size"]) is not int or row["size"] <= 0
                or type(row.get("manual", False)) is not bool):
            raise ValueError(f"Invalid side, size, or manual flag: {name}")
        url = row["url"]
        if not isinstance(url, str) or not url.isascii() or any(char.isspace() for char in url):
            raise ValueError(f"Invalid download URL: {name}")
        parsed = urlsplit(url)
        if (parsed.scheme != "https" or parsed.netloc not in DOWNLOAD_HOSTS
                or not parsed.path.endswith(".jar") or "?" in url or "#" in url):
            raise ValueError(f"Unapproved download URL: {name}")
        hashes = row["hashes"]
        if not isinstance(hashes, dict) or set(hashes) != set(HASH_LENGTHS) or any(
            not isinstance(hashes[key], str) or not re.fullmatch(rf"[0-9a-f]{{{length}}}", hashes[key])
            for key, length in HASH_LENGTHS.items()
        ):
            raise ValueError(f"Invalid hashes: {name}")
    return lock


def client_index(lock: dict, variant: str) -> dict:
    version = lock["versionId"]
    if variant not in VARIANTS or (version != "1.0.0" and variant == "manual"):
        raise ValueError(f"invalid choice: {variant!r} for version {version}")
    client = [row for row in lock["mods"] if row["side"] != "server"]
    name = lock["name"]
    if version == "1.0.0":
        regular = [row for row in client if not row.get("manual")]
        if variant == "prism":
            client = regular + [row for row in client if row.get("manual")]
            version += "-prism"
            name += " (Prism)"
        else:
            client = regular
    return {
        "formatVersion": 1, "game": "minecraft", "versionId": version, "name": name,
        "dependencies": {key: lock[key] for key in ("minecraft", "neoforge")},
        "files": [{
            "path": f"mods/{row['name']}", "downloads": [row["url"]],
            "fileSize": row["size"], "hashes": {key: row["hashes"][key] for key in ("sha1", "sha512")},
            "env": {"client": "required", "server": "unsupported" if row["side"] == "client" else "required"},
        } for row in client],
    }


def build_pack(lock: dict, variant: str, output_dir: Path) -> Path:
    index = client_index(lock, variant)
    version = lock["versionId"]
    entries = {"modrinth.index.json": (json.dumps(index, indent=2) + "\n").encode("utf-8")}
    for scope in ("overrides", "server-overrides"):
        overrides = LOCKS / version / scope
        for source in sorted(overrides.rglob("*")):
            if source.is_file():
                entries[f"{scope}/{source.relative_to(overrides).as_posix()}"] = source.read_bytes()
    output_dir.mkdir(parents=True, exist_ok=True)
    slug = "apocalypse-warfare" if int(version.split(".", 1)[0]) >= 3 else "spore-industrial-survival"
    path = output_dir / f"{slug}-{version}-{variant}.mrpack"
    with ZipFile(path, "w") as archive:
        for name, contents in entries.items():
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, contents, ZIP_DEFLATED, compresslevel=9)
    return path


def available_versions() -> list[str]:
    return sorted(path.name.removesuffix(".lock.json") for path in LOCKS.glob("*.lock.json")
                  if VERSION.fullmatch(path.name.removesuffix(".lock.json")))


def load_version(version: str) -> dict:
    if version not in available_versions():
        raise ValueError(f"invalid choice: {version!r}")
    lock = load_lock(LOCKS / f"{version}.lock.json")
    if lock["versionId"] != version:
        raise ValueError(f"Version in lock does not match its filename: {version}")
    return lock


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=available_versions())
    parser.add_argument("--variant", choices=VARIANTS, default="prism")
    parser.add_argument("--output-dir", type=Path, default=Path("dist"))
    args = parser.parse_args()
    try:
        print(build_pack(load_version(args.version), args.variant, args.output_dir))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
