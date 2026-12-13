# Inquisition production profile

Production runs the `inquisition-guard` world datapack. Install it in `<level-name>/datapacks/` **before the first boot** with [Inquisition file 9454841](https://www.curseforge.com/minecraft/mc-mods/spore-inquisition/files/9454841). Installing it after load does not restore deleted chunk tickets. Do not bundle the upstream JAR or its data files; Inquisition is All Rights Reserved.

The upstream load tag runs `inqui:chunkloader` at boot. Its function clears all vanilla forced chunks in the dimension, raises `commandModificationBlockLimit` to 999999999, force-loads areas and performs large terrain replacements. The guard overrides this function without rescheduling it. Native Spore Proto chunk loading remains configured separately. The Frozen Kiss blast (`nuke3`) is disabled; the ice bomb keeps a local slowing effect. Researcher's Note 1's nuke runs upstream unchanged. The optional Wither Storm, Guard Villagers and Touhou Little Maid hooks are inert because their entity types/commands are absent.

## SZC (Sub Zero Core)

The SZC (`inqui:15sec_calls/nuke2`) is enabled with its upstream effects. Its final command removes force-loaded chunks in a single 1200 × 1200 area, which the vanilla 256-chunk limit rejects, so each use would leave about 4000 chunks permanently loaded. Generate the override from the installed JAR; it replaces only that command with removals of the 27 areas the function added:

```sh
python3 ops/v3/make_szc_override.py <data>/mods/sporeinquisition-5.1.jar <data>/<level-name>/datapacks/inquisition-guard
```

The script refuses a different upstream file. With Inquisition 5.1, the generated override's SHA-256 is `8f928ddd1e1cc4f46c511e1345e760e0c194986fc4a0603eb178626f73e59901`.

The SZC fills a 1000 × 1000 area in one tick. A production-copy test with a 6 GiB heap stalled the server for 60–90 seconds, longer than the default 60-second watchdog. With that watchdog, the server crashes, the SZC item survives, and it triggers again after every restart. Set `MAX_TICK_TIME=600000` in the TrueNAS app environment (it writes `max-tick-time=600000`) and verify both after restart. Players time out during the stall and can reconnect afterwards.

Dropping an SZC lowers corruption by 30, replaces fungal blocks with blue ice, converts the biome to ice spikes, sets thunder, and deletes every dropped item entity in loaded chunks. It also removes **all** vanilla forced chunks within about 500 blocks of the drop point, including those added by players with `/forceload`; re-add them afterwards. The countdown only advances while a player is online (`pauseEventServer=true`).

On the production copy, verify `datapack list enabled`, `forceload query` and `gamerule commandModificationBlockLimit` immediately after startup and again after five minutes. Compare against the **same save before migration**, not a universal target chunk count. This guard does not cap all Spore entities or guarantee that every other upstream function is safe.

Inquisition also installs two bundled Spore configuration files on first boot. In the reviewed archive both `Should a calamity load chunks?` and `Should the hivemind generate a chunkloader at its location?` remain true. However, both surface-placement options change from true to false. Retain the original files offline; reconcile these keys and verify they survive a second startup before adopting a profile.

## Native single-campaign profile

In the generated `/data/config/spore-inquisition-server.toml`, set these values in the existing `[toggles]` section while stopped. Merge the keys; do not replace unrelated settings or add a duplicate section.

```toml
[toggles]
automaticFinalitas = false
ordealsEnabled = true
calamityRaids = true
```

After restart, verify the TOML and `!finale` scores `auto_finalitas=0`, `no_ordeal=0`, and `raids=0`. The last two scores are inverted (zero means enabled). This disables only **automatic entry**. Natural corruption caps at 396/400; a valid offering resolved at the cap can still begin Finalitas. Do not test the offering on the production world. See the [administrator guide](../../docs/v3-upgrade.md#finalitas-与长期存档).
