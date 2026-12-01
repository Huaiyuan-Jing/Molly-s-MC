# Public Pack and Deployment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Publish a reusable Minecraft pack project and the seven approved existing packages to `Huaiyuan-Jing/Molly-s-MC`.

**Architecture:** Normalize the existing per-version locks into a portable source format; the client builder and server mod installer share it. Git stores source, configuration templates, and documentation; historical package bytes go only to GitHub Releases.

**Tech Stack:** Python 3.11+ standard library, Docker Compose / TrueNAS Custom App YAML, Git, GitHub CLI.

**Spec:** [Public pack design](../specs/2026-11-30-public-pack-design.md)

This records the initial migration. For current version naming, see the [official 2.1.3 plan](2026-11-30-official-v213.md).

## Global Constraints

- Minecraft `1.21.1`, NeoForge `21.1.267`, Java `21`; default server `2.1.2`, recommended client now named `2.1.3`.
- Seven original archives, six tags, no Wands artifacts, no third-party JAR redistribution.
- Work on a new deployment only; don't access the live server, move production data, or publish private machine information.

## Review Focus

1. Private lock metadata (notably `localPath`) must not reach Git; check normalized records and the staged diff.
2. `1.0.0` has two variants with different lists and IDs; compare each regenerated manifest to its own archive.
3. A server install must reject a mismatch before replacing a JAR; exercise a wrong hash and an existing target.
4. The client release now named `2.1.3` is client-only relative to `2.1.2`; require exact equality of their server dependency selections.
5. GitHub's Latest marker must not promote an older upload; set it explicitly and verify the latest endpoint and asset hashes.

### Task 1: Portable client packs

**Files:** `packs/*.lock.json`, `tools/pack.py`, `tests/test_pack.py`, `.gitignore`.

**Interfaces:** `load_lock(path: Path) -> dict`; `client_index(lock: dict, variant: str) -> dict`; `build_pack(lock: dict, variant: str, output_dir: Path) -> Path`; CLI `python3 tools/pack.py <version> [--variant prism|manual] [--output-dir DIR]`. Locks use `versionId`, `minecraft`, `neoforge`, `java`, and `mods`; each row uses name, install side, URL, size and hashes, plus an explicit manual-download marker where applicable.

- [ ] Write tests asserting the Prism/manual version IDs, archive names, manifest-only ZIP contents, deterministic repeat builds, and rejection of invalid versions or dependency records.
- [ ] Run `python3 -m unittest discover -s tests -v` and confirm red before implementation.
- [ ] Transcribe only allowlisted fields from the six original locks. Write the builder to consume locks rather than previous ZIPs; ignore output, local deployment data and binary dependencies in Git.
- [ ] Re-run tests and compare all seven rebuilt `modrinth.index.json` documents to the matching historical manifests as JSON, allowing only an explicitly documented presentation difference.
- [ ] Commit the design and pack tooling.

### Task 2: Fresh server deployment

**Files:** `compose.yaml`, `.env.example`, `tools/install_server_mods.py`, `tests/test_install_server_mods.py`, `docs/server.md`.

**Interfaces:** `server_mods(lock: dict) -> list[dict]`; `install_mods(lock: dict, data_dir: Path) -> None`; CLI `python3 tools/install_server_mods.py --data-dir DIR [--version 2.1.2]`. The Compose service binds persistent data and publishes the Minecraft port only; users explicitly accept the EULA and choose filesystem ownership.

- [ ] Test exact server-selection equality for `2.1.2` and the client release now named `2.1.3`, client-only exclusion, size/hash failure, and refusal to overwrite mismatched existing files. Use mocked downloads.
- [ ] Confirm the new tests fail, then implement the installer with size and SHA-256 verification and staging before installation. Document using a dedicated data directory, Docker startup, TrueNAS YAML paths and UID/GID, and verification without production access.
- [ ] Confirm the full unit suite and `docker compose config` pass with example settings; try a fresh isolated boot if the local container engine and upstream dependencies are available. Record separately whether the game server actually booted.
- [ ] Commit the server tooling and deployment guide.

### Task 3: Publish and verify

**Files:** `README.md`, release notes under `docs/`; transient staging outside Git under `/tmp/opencode`.

**Interfaces:** GitHub tags `v1.0.0`, `v2.0.0`, `v2.1.0`, `v2.1.1`, `v2.1.2`, and the recommended client (now `v2.1.3`); assets `spore-industrial-survival-<version>-<variant>.mrpack` and `SHA256SUMS`.

- [ ] Document Prism/Java 21, the `1.0.0` manual dependencies, the recommended client/server pairing, and the release naming convention.
- [ ] Stage explicitly named historical files under their new names; verify archive integrity, exactly one manifest per archive, original SHA-256, and absence of the excluded candidate.
- [ ] Verify tests, Compose configuration, and a staged allowlist/privacy audit; commit and push `main` non-forcibly to the confirmed public repository.
- [ ] Create six Releases with original bytes, version-specific notes, and checksums. Explicitly mark only the recommended client Latest.
- [ ] Check the public branch and latest-release endpoint; download each tag’s assets and verify them against the local staged checksums before reporting success.
