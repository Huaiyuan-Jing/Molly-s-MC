"""Install the exact server-side JARs from a public lock into a stopped server."""

import argparse
from hashlib import file_digest, sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.request import Request, urlopen

if __package__:
    from .pack import available_versions, load_version
else:
    from pack import available_versions, load_version

DEFAULT_VERSION = "2.1.4"
USER_AGENT = "MollysMC/1.0 (+https://github.com/Huaiyuan-Jing/Molly-s-MC)"


def server_mods(lock: dict) -> list[dict]:
    return [row for row in lock["mods"] if row["side"] in ("both", "server")]


def verify_existing(path: Path, row: dict) -> None:
    if path.is_symlink() or not path.is_file() or path.stat().st_size != row["size"]:
        raise ValueError(f"Existing file does not match lock: {path.name}")
    with path.open("rb") as file:
        if file_digest(file, "sha256").hexdigest() != row["hashes"]["sha256"]:
            raise ValueError(f"Existing file does not match lock: {path.name}")


def download(row: dict, path: Path) -> None:
    size, digest = 0, sha256()
    request = Request(row["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=60) as response, path.open("xb") as file:
            while chunk := response.read(1024 * 1024):
                size += len(chunk)
                if size > row["size"]:
                    raise ValueError(f"Download is larger than locked size: {path.name}")
                file.write(chunk)
                digest.update(chunk)
    except OSError as exc:
        if isinstance(exc, HTTPError):
            exc.close()
        raise OSError(f"Could not download {path.name}: {exc}") from exc
    if size != row["size"] or digest.hexdigest() != row["hashes"]["sha256"]:
        raise ValueError(f"Downloaded file does not match lock: {path.name}")


def install_mods(lock: dict, data_dir: Path) -> None:
    mods = data_dir / "mods"
    if mods.is_symlink():
        raise ValueError("Refusing to install into a symlinked mods directory")
    mods.mkdir(parents=True, exist_ok=True)
    missing = []
    for row in server_mods(lock):
        target = mods / row["name"]
        if target.exists() or target.is_symlink():
            verify_existing(target, row)
        else:
            missing.append(row)
    if not missing:
        return
    with TemporaryDirectory(prefix=".molly-install-", dir=mods) as folder:
        staging = Path(folder)
        for row in missing:
            download(row, staging / row["name"])
        for row in missing:
            # Stage and target share a filesystem; link refuses to replace an existing name.
            (mods / row["name"]).hardlink_to(staging / row["name"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", choices=available_versions(), default=DEFAULT_VERSION)
    parser.add_argument("--data-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        lock = load_version(args.version)
        install_mods(lock, args.data_dir)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{parser.prog}: {exc}\n")
    print(f"{args.version}: {len(server_mods(lock))} server JARs verified in {args.data_dir / 'mods'}")


if __name__ == "__main__":
    main()
