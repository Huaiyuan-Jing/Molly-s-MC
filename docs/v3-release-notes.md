# Molly’s MC 3.0.0 — Apocalypse Warfare

- Keeps the approved 24-request advanced waves, native attacks and destruction, Howitzers, and Inquisition reinforcement and evolution. Server Watchdog remains enabled; automatic Finalitas remains disabled.
- Disables OPAC claims on the server. Xaero maps, waypoints, death markers, and vanilla forced chunks are not removed. Do not assume OPAC chunk tickets will migrate.
- Adds server-only Elements: Utilities 1.0.1 with only `item_chunk_cap` and `loot_bag_detection` enabled. The emergency cap is 192 item entities per chunk; there is no global timed cleanup. Extreme combat may still lose items.

## Known risks

The historical extreme save ran at 10.80 TPS overall. The owner accepted that residual risk and directed us to stop further gameplay acceptance and proceed to release preparation. The high-pressure combat check, Tom’s terminal extraction and backpack auto-pickup passed. Corpse client retrieval and manual Waypoint operation were not verified. Rapid teleports reproduced a Create chute client crash (`minecraft:void_air`); the tested post-load walking route did not reproduce it. Do not treat this as a fix.

For an existing world, use the [migration and rollback instructions](v3-upgrade.md); do not point the installer at the live production directory.
