# Molly's MC · Spore Industrial Survival

A modpack for Minecraft **1.21.1**, NeoForge **21.1.267**, and Java **21**, with Prism downloads, a reproducible build, and Docker Compose and TrueNAS templates for self-hosting.

## Install the modpack

1. Download `spore-industrial-survival-2.1.3-prism.mrpack` from the [latest release](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases/latest).
2. In **Prism Launcher → Add Instance → Import**, select the `.mrpack` and set the instance to **Java 21**. Prism may ask you to confirm downloads from CurseForge and FTB. Verify that the pack came from the release above before proceeding.
3. Open **Multiplayer → Add Server** from the Minecraft main menu and enter `130.131.17.129:25565` to join the public Molly's MC server. The `2.1.3` client works with the `2.1.2` server; do not install Bridging Mod on the server.

The `.mrpack` files contain download manifests and may include pack configuration, but no mod JARs. If a download fails, check access to Modrinth, CurseForge, and FTB instead of substituting a different mod version. See the [release history and v1 manual dependencies](docs/releases.md) or [all GitHub releases](https://github.com/Huaiyuan-Jing/Molly-s-MC/releases).

To verify a download, put `SHA256SUMS` from the same release next to the `.mrpack`. On Linux, run `sha256sum -c --ignore-missing SHA256SUMS`. In PowerShell, run `Get-FileHash <filename> -Algorithm SHA256` and compare the result to the checksum file.

## Host a server

Follow the [Docker Compose and TrueNAS deployment guide](docs/server.md). The template binds to localhost by default and enables online-mode authentication and the whitelist. It creates a new world and does not include the original server's configuration or save.

## Build a release

You need Python 3.11 or later. Building does not download JARs or require a previous `.mrpack`. Run from the repository root:

```sh
python3 tools/pack.py 2.1.4
python3 tools/pack.py 1.0.0 --variant manual
python3 -m unittest discover -s tests -v
```

- `2.1.4` is a local test candidate, not a public-server update. See the [release history](docs/releases.md#v214-release-candidate) for the configured features.
- `packs/<version>.lock.json` pins download URLs, install sides, file sizes, and hashes. Client builds exclude server-only mods, and the server installer excludes client-only mods.
- `packs/<version>/overrides/` contains shared configuration copied into the Prism instance at import. `packs/<version>/server-overrides/` contains dedicated-server-only settings.
- Release files are named `spore-industrial-survival-<version>-<variant>.mrpack`. The default variant is `prism`. Only `1.0.0` has a `manual` variant, which requires two additional downloads. Builds go to `dist/` unless you pass `--output-dir`.
- Repeated builds with the same lock and toolchain produce the same ZIP. Historical release archives through `2.1.2` retain their original bytes; rebuilding one may yield the same manifest but a different ZIP checksum.
- Use a `v<version>` tag for each GitHub release and upload the `.mrpack` and `SHA256SUMS`. Do not commit generated packages to Git.
