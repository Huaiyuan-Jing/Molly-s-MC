# Molly's MC · Apocalypse Warfare

A modpack for Minecraft **1.21.1**, NeoForge **21.1.267**, and Java **21**, with Prism downloads, a reproducible build, and Docker Compose and TrueNAS templates for self-hosting.

## Install the modpack

1. Download [`apocalypse-warfare-3.0.0-prism.mrpack`](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases/download/v3.0.0/apocalypse-warfare-3.0.0-prism.mrpack) from the [v3.0.0 release](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases/tag/v3.0.0).
2. In **Prism Launcher → Add Instance → Import**, select the `.mrpack` and set the instance to **Java 21**. Prism may ask you to confirm downloads from CurseForge and FTB. Verify that the pack came from the release above before proceeding.
3. Open **Multiplayer → Add Server** from the Minecraft main menu and enter `130.131.17.129:25565` to join the public Molly's MC server. Use the `3.0.0` client with the `3.0.0` server; the server requires a whitelist entry.

The `.mrpack` files contain download manifests and may include pack configuration, but no mod JARs. If a download fails, check access to Modrinth, CurseForge, and FTB instead of substituting a different mod version. See the [release history and v1 manual dependencies](docs/releases.md) or [all GitHub releases](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases).

To verify the Apocalypse Warfare download, put [`SHA256SUMS-apocalypse-warfare`](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases/download/v3.0.0/SHA256SUMS-apocalypse-warfare) beside the `.mrpack` and run `sha256sum -c SHA256SUMS-apocalypse-warfare`. In PowerShell, run `Get-FileHash <filename> -Algorithm SHA256` and compare it to the checksum file. The original `SHA256SUMS` still verifies the legacy filename.

## Host a server

Follow the [v3 migration guide](docs/v3-upgrade.md) for Apocalypse Warfare and the [Docker Compose and TrueNAS deployment guide](docs/server.md) for the baseline template. The template binds to localhost by default and enables online-mode authentication and the whitelist. It does not include the original server's save.

## Build a release

You need Python 3.11 or later. Building does not download JARs or require a previous `.mrpack`. Run from the repository root:

```sh
python3 tools/pack.py 3.0.0
python3 tools/pack.py 1.0.0 --variant manual
python3 -m unittest discover -s tests -v
```

- `packs/<version>.lock.json` pins download URLs, install sides, file sizes, and hashes. Client builds exclude server-only mods, and the server installer excludes client-only mods.
- `packs/<version>/overrides/` contains shared configuration copied into the Prism instance at import. `packs/<version>/server-overrides/` contains dedicated-server-only settings.
- Apocalypse Warfare builds use `apocalypse-warfare-<version>-<variant>.mrpack`; older releases keep their `spore-industrial-survival-` filenames. The default variant is `prism`. Only `1.0.0` has a `manual` variant, which requires two additional downloads. Builds go to `dist/` unless you pass `--output-dir`.
- Repeated builds with the same lock and toolchain produce the same ZIP. Historical release archives through `2.1.2` retain their original bytes; rebuilding one may yield the same manifest but a different ZIP checksum.
- Use a `v<version>` tag for each GitHub release and upload the `.mrpack` and `SHA256SUMS`. Do not commit generated packages to Git.
