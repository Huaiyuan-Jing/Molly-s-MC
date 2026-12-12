# Release history

All releases use Minecraft 1.21.1, NeoForge 21.1.267, and Java 21. Downloads through `2.1.2` retain their original archive bytes.

## v3.1.2 — Create basin recipe fix

Removes TaCZ Unified Compatibility from both sides to resolve competing iron nugget compacting recipes. TaCZ and Create remain installed. The client now includes 60 mods and the public server lock includes 50. The server list shows the Apocalypse Warfare name and version.

Import `apocalypse-warfare-3.1.2-prism.mrpack` into a fresh Prism instance. Back up existing worlds before upgrading: items registered by the removed mod will disappear when loaded. See the [upgrade guide](v3-upgrade.md).

## v3.1.1 — QoL Consolidation

Adds client-side Tweakerge 0.4.3, Forgematica 0.4.3, BoccHUD 0.4.1, and their shared MaFgLib 0.4.3, plus dual-side Jade Addons 6.1.2. Removes client-side Freecam 2.3.2; Tweakerge's native free camera replaces it and is bound to F6 by default. Freecam had no remaining independent dependency.

The client pack ships default de-duplication configuration: Tweakerge handles hand restock, tool switch, almost-broken tool replacement, container preview, and shulker-box preview; IPN auto refill and IPN scroll-to-container bindings are disabled; BoccHUD's duplicate previews are disabled; Mouse Tweaks keeps drag and wheel behavior. Forgematica's `M` navigation is rebound to `L` so Xaero's World Map keeps its default `M`. Players can re-enable any feature.

Import `apocalypse-warfare-3.1.1-prism.mrpack` as a separate Prism instance. The client pack has 61 JARs; the public server lock installs 51 JARs. Use the `3.1.1` client with the `3.1.1` server. See [3.1.1 release notes](v3.1.1-release-notes.md).

## v3.1.0 — Botany and player forceload

Adds Botany Pots 21.1.44, Botany Trees 21.1.7, Bookshelf 21.1.81, and Prickle 21.1.11 on both sides. Hopper Botany Pots can grow cactus and vanilla tree crops and push harvested items into the container below. Recipes, growth times, and drop rates remain upstream defaults. Production continues in a forced chunk with no player nearby.

Adds server-only FTB Ranks 2101.1.5. Its default `member` rank grants the vanilla `/forceload` command nodes (`add`, `query`, `remove`, and `remove all`) to every player without operator status. There is no per-player or server-wide chunk quota, cost, cooldown, expiry, or ownership rule. The vanilla 256-chunk limit per command and the vanilla persistence of forced chunks across restarts are unchanged. Other admin commands are not granted. The existing `inquisition-guard` datapack must remain installed; without it, upstream Inquisition clears forced chunks at boot. See the [player guide](forceload.md), [server notes](../ops/forceload/README.md), and [verification details](v3.1-release-notes.md).

Import `apocalypse-warfare-3.1.0-prism.mrpack` as a separate Prism instance. The client pack excludes server-only FTB Ranks; the server lock installs 50 JARs. Use the `3.1.0` client with the `3.1.0` server.

## v3.0.0 — Apocalypse Warfare

Adds staged waves, Inquisition progression, and server-side emergency item density protection. See the [3.0.0 release notes](v3-release-notes.md) for the claim change, compatibility evidence and known risks.

## v2.1.4

- [TacZ Unified 0.1.0-beta.1](https://www.curseforge.com/minecraft/mc-mods/tacz-unified/files/9824735), on both sides, adds Create recipes for TaCZ ammunition and firearms. Create and Jade support are enabled; JEI integration loads automatically when present. Unified's direct backpack ammo bridge, NPC firearm behavior, and optional Sable fallback are disabled. TaCZ's own Sable support is unchanged.
- [Lithium 0.15.4](https://modrinth.com/mod/lithium/version/DDUrRVCA) is installed on both sides and [Sodium 0.8.13](https://modrinth.com/mod/sodium/version/uMOpc5uV) on the client only. On the dedicated server only, Lithium entity class grouping is disabled to prevent a startup crash when existing TaCZ Turrets tick. Client optimization settings, FerriteCore, Spark, and all other existing mods are unchanged.
- Import `spore-industrial-survival-2.1.4-prism.mrpack` as a separate Prism instance and use it with a `2.1.4` server.
- **Backpack ammo:** In the original candidate, the client did not start reloading when all matching rounds were in a backpack. With the bridge disabled, reloads use the normal player inventory. The Sophisticated Backpacks Refill Upgrade is a separate feature that moves matching items into the player inventory before TaCZ uses them.
- **Backpack acceptance:** With a tier-2 stack upgrade installed and Refill Upgrade absent, a reload consumed one loose round and left all 36 rounds in the backpack. With Refill Upgrade filtered to 9 mm, it moved all 36 matching rounds to the player inventory without moving the 12 .45 ACP rounds. A reload chambered one round, loaded 16 into the magazine, and left 19 in inventory.
- **Turret acceptance:** On a production save copy with its existing balance datapack, a Modern Turret accepted six Create-line 9 mm rounds into its ammo slots, loaded all six into its TaCZ Glock, and fired two rounds at a tagged Spore mob.
- **Rehearsal:** A Create press produced six 9 mm casings, a crafter made six TaCZ rounds from them, and the Glock loaded all six. The dedicated server opened a restored production save and restarted after a flush; the four existing player data files were byte-identical afterward.
- **Server load test:** Two 45-second Spark runs per version on copies of the same local world with 640 added AI mobs and 64 powered Create machines measured 20.00 TPS on both versions. With the final dedicated-server Lithium settings, Spark's median MSPT was 7.38–7.68, versus 14.81–14.89 on `2.1.2`. The median p95 over eight 100-tick `/tick query` windows was 10.8 ms, versus 20.15 ms on `2.1.2`. This is a synthetic local test, not a production capacity benchmark.
- **Client rendering sample:** Three 10-second Minecraft profiling captures per version at the same fixed camera position, 854 × 480 and 12-chunk render distance. From `2.1.3` to `2.1.4`, the median capture moved from 28.25 to 30.80 FPS; median frame time fell from 36.19 to 33.45 ms and p95 from 39.71 to 37.16 ms. Both clients used Mesa llvmpipe software rendering, so these figures do not predict hardware GPU performance.

## v2.1.3

Adds Bridging Mod 2.6.2 and its dependency YACL 3.8.2 to the `2.1.2` client. Both are client-only; the `2.1.3` client works with a `2.1.2` server.

## v2.1.2

Adds Easy Villagers and client-side FreeCam.

## v2.1.1

Adds the client-side JEI Plus Plus mod. For a fresh installation, use the current stable client.

## v2.1.0

Adds Inventory Profiles Next, libIPN, and Kotlin for Forge. For a fresh installation, use the current stable client.

## v2.0.0

The first V2 release includes Spore, Create, and FTB Quests. The client manifest does not include the original server's quest data or configuration.

## v1.0.0

The first release has two variants. The `-prism.mrpack` manifest includes the FTB download links. If you use `-manual.mrpack`, download both JARs below from FTB and place them in the instance's `minecraft/mods/` directory. Choose one variant, not both.

- [FTB Ultimine 2101.1.15](https://maven.ftb.dev/releases/dev/ftb/mods/ftb-ultimine-neoforge/2101.1.15/ftb-ultimine-neoforge-2101.1.15.jar) · SHA-256 `1393a85ceb6e4794450d5f06043e3a033278e31b86de8e03950d8b87604b2213`
- [FTB Library 2101.1.28](https://maven.ftb.dev/releases/dev/ftb/mods/ftb-library-neoforge/2101.1.28/ftb-library-neoforge-2101.1.28.jar) · SHA-256 `25cbdfe247d434b53726d7b054bf35c9455c3e9578ea66f0118b712a632c6f2d`
