# Player `/forceload` access

The production server grants the vanilla `/forceload` command to every player without giving them operator status. It uses **FTB Ranks 2101.1.5** (server-only) and a default rank with the `always_active` condition. FTB Library and Architectury are already installed, so no other dependency is added.

## Persistence and Spore Inquisition

Forced chunks are stored by vanilla and survive restarts. On a world running Spore Inquisition, the existing `inquisition-guard` world datapack must stay installed: the upstream `inqui:chunkloader` function clears vanilla forced chunks at boot unless the guard overrides it. Production already has the guard. Check `datapack list enabled` includes `file/inquisition-guard`, and check `/forceload query` after a restart. Do not remove or replace that datapack as part of this change. An SZC (Sub Zero Core) removes every vanilla forced chunk within about 500 blocks of its drop point, including player-added ones; see [`ops/v3/README.md`](../v3/README.md#szc-sub-zero-core).

## Install

1. Stop the server.
2. Install `ftb-ranks-neoforge-2101.1.5.jar` from the `3.1.0` server lock, or run `python3 tools/install_server_mods.py --version 3.1.0 --data-dir <data>`.
3. Copy `ranks.snbt` to `<data>/<level-name>/serverconfig/ftbranks/ranks.snbt`. For the default template world name this is `data/world/serverconfig/ftbranks/ranks.snbt`; the production world is `world-v2`. On this pack, FTB Ranks 2101.1.5 read the rank file from the legacy `world/serverconfig` path during startup even when `level-name=world-v2`; keep an identical copy in `data/world/serverconfig/ftbranks/ranks.snbt` as well. Verify with `ftbranks list_all_ranks` after a restart; if it is empty, run `ftbranks reload` and check the log.
4. Start the server, or run `ftbranks reload` from the console. Check the log for `[FTB Ranks]` syntax errors.
5. From the console, run `ftbranks info <player>`. The player should show the `member` rank and `command.forceload: true`.

FTB Ranks is server-side only. Clients do not need the JAR, and its `displayTest` setting allows the normal client to connect.

## Scope

The rank grants only these command nodes:

- `command.forceload` and its `add`, `remove`, `query`, and `remove all` variants.

It does not grant `/gamemode`, `/give`, `/op`, `/gamerule`, `/time`, or other admin commands. Missing nodes keep the vanilla permission check, so existing non-operator commands continue to behave as before. No per-player chunk quota, global quota, cost, cooldown, expiry, or ownership rule is added. The vanilla limit of 256 chunks per `/forceload add` or `remove` call still applies, and forced chunks still persist across restarts.

## Rollback

Stop the server, remove `ftb-ranks-neoforge-2101.1.5.jar` and `<level-name>/serverconfig/ftbranks/`, then restart. Forced chunks are stored in the world and are not removed by this rollback.
