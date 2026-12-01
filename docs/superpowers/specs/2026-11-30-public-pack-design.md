# Public pack and deployment design

This describes the initial migration. See the [official release design](2026-11-30-official-v213-design.md) for the later version naming and documentation update.

## Goals and approach

Publish existing client packs and let both maintainers and newcomers build packs or start their own server without access to the original NAS. We chose to publish client tooling and server templates rather than client downloads alone. This requires maintaining a deployment guide and a locked installation flow, but makes self-hosting possible.

## Deliverables

- Publish the README, a unified Python build command, sanitized locks, Docker Compose and TrueNAS instructions, and basic verification. Migrate only reviewed inputs, not the entire original directory.
- Use Minecraft 1.21.1, NeoForge 21.1.267, and Java 21. The default server is `2.1.2`. The client release that became `2.1.3` connects to it without adding server mods. The template creates a new world rather than copying the production save or configuration.
- Initially publish seven original `.mrpack` files across six GitHub releases. `v1.0.0` has Prism and manual variants. Use names such as `spore-industrial-survival-2.1.2-prism.mrpack` and include `SHA256SUMS` with each release.
- Exclude the Wands candidate and its lock, production addresses, player data, logs, credentials, backups, and private paths. Do not modify the running server or redistribute third-party JARs.
