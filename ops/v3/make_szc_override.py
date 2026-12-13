"""Install the SZC (Sub Zero Core) override into the inquisition-guard datapack.

Spore Inquisition's `inqui:15sec_calls/nuke2` runs the SZC. Its final command,
`forceload remove ~-600 ~-600 ~600 ~600`, spans 5776 chunks and is rejected by the
vanilla 256-chunk limit, so every area the function force-loaded stays loaded
(about 4000 chunks per use). This script reads the function from the server's own
Inquisition JAR (the mod is All Rights Reserved and is not redistributed here),
replaces only that command with removals of exactly the areas it added, and writes
the result into the world's `inquisition-guard` datapack.
"""
import argparse
import hashlib
import zipfile
from pathlib import Path

UPSTREAM = "data/inqui/function/15sec_calls/nuke2.mcfunction"
# Spore Inquisition 5.1 (CurseForge file 9454841).
UPSTREAM_SHA256 = "7fb1ba4c60e2ed2ccad949bc3cf44a42e3d49f2363d68900356ba54b21be3274"
OVERRIDE = Path("data/inqui/function/15sec_calls/nuke2.mcfunction")
OLD = "execute at @s run forceload remove ~-600 ~-600 ~600 ~600"
AREA = "forceload remove ~-100 ~-100 ~100 ~100"
GRID = (-400, -200, 0, 200, 400)
ADDS = 28


def patch(text: str) -> str:
    lines = text.splitlines()
    if lines.count(OLD) != 1:
        raise ValueError("expected exactly one upstream 1200x1200 forceload removal")
    adds = [line for line in lines if "forceload add" in line]
    if len(adds) != ADDS:
        raise ValueError(f"expected {ADDS} forceload additions, found {len(adds)}")
    fix = ["# Molly's MC: the upstream single 1200x1200 removal exceeds the vanilla 256-chunk",
           "# limit and fails, leaking every chunk added above. Remove exactly those areas instead.",
           f"execute at @s run {AREA}",
           f"execute at @s positioned ~ ~ ~100 run {AREA}"]
    fix += [f"execute at @s positioned ~{x} ~ ~{z} run {AREA}" for z in GRID for x in GRID]
    i = lines.index(OLD)
    return "\n".join(lines[:i] + fix + lines[i + 1:]) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("jar", type=Path, help="sporeinquisition JAR installed on the server")
    parser.add_argument("guard", type=Path, help="<level-name>/datapacks/inquisition-guard")
    args = parser.parse_args()
    if not (args.guard / "pack.mcmeta").is_file():
        parser.error(f"{args.guard} is not the inquisition-guard datapack")
    with zipfile.ZipFile(args.jar) as jar:
        data = jar.read(UPSTREAM)
    if hashlib.sha256(data).hexdigest() != UPSTREAM_SHA256:
        parser.error("upstream nuke2 differs from Inquisition 5.1; review the new version before installing")
    out = args.guard / OVERRIDE
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(patch(data.decode("utf-8")), encoding="utf-8")
    print(out, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
