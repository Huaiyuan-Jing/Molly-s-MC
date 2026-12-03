# Release history

All releases use Minecraft 1.21.1, NeoForge 21.1.267, and Java 21. Downloads through `2.1.2` retain their original archive bytes.

## v2.1.4 (release candidate)

- [TacZ Unified 0.1.0-beta.1](https://www.curseforge.com/minecraft/mc-mods/tacz-unified/files/9824735), on both sides, adds Create recipes for TaCZ ammunition and firearms. Create and Jade support are enabled; JEI integration loads automatically when present. Unified's direct backpack ammo bridge, NPC firearm behavior, and optional Sable fallback are disabled. TaCZ's own Sable support is unchanged.
- [Lithium 0.15.4](https://modrinth.com/mod/lithium/version/DDUrRVCA) is installed on both sides and [Sodium 0.8.13](https://modrinth.com/mod/sodium/version/uMOpc5uV) on the client only. On the dedicated server only, Lithium entity class grouping is disabled to prevent a startup crash when existing TaCZ Turrets tick. Client optimization settings, FerriteCore, Spark, and all other existing mods are unchanged.
- For testing only, import `spore-industrial-survival-2.1.4-prism.mrpack` as a separate Prism instance and use it with an isolated `2.1.4` server.
- **Backpack ammo:** In the original candidate, the client did not start reloading when all matching rounds were in a backpack. With the bridge disabled, reloads use the normal player inventory. The Sophisticated Backpacks Refill Upgrade is a separate feature that moves matching items into the player inventory before TaCZ uses them.
- **Backpack acceptance:** With a tier-2 stack upgrade installed and Refill Upgrade absent, a reload consumed one loose round and left all 36 rounds in the backpack. With Refill Upgrade filtered to 9 mm, it moved all 36 matching rounds to the player inventory without moving the 12 .45 ACP rounds. A reload chambered one round, loaded 16 into the magazine, and left 19 in inventory.
- **Turret acceptance:** On a production save copy with its existing balance datapack, a Modern Turret accepted six Create-line 9 mm rounds into its ammo slots, loaded all six into its TaCZ Glock, and fired two rounds at a tagged Spore mob.
- **Rehearsal:** A Create press produced six 9 mm casings, a crafter made six TaCZ rounds from them, and the Glock loaded all six. The dedicated server opened a restored production save and restarted after a flush; the four existing player data files were byte-identical afterward. Production was not upgraded.
- **Server load test (direct backpack ammo disabled):** Two 45-second Spark runs per version, in baseline–candidate–candidate–baseline order, on copies of the same local world. The fixture added 640 AI mobs, 32 powered Create fans, and 32 powered presses; Spark saw 777–778 total entities, 929 loaded chunks, and no players. Both versions held 20.00 TPS. Spark's median MSPT was 10.35–10.86 on `2.1.2` and 5.53–5.70 on the candidate. Across eight 100-tick `/tick query` windows per version, the median p95 fell from 14.3 to 8.4 ms and the median p99 from 22.7 to 16.1 ms. This is a synthetic local test, not a production capacity benchmark.
- **Client rendering sample:** Three 10-second Minecraft profiling captures per version at the same fixed camera position, 854 × 480 and 12-chunk render distance. From `2.1.3` to the candidate, the median capture moved from 28.25 to 30.80 FPS; median frame time fell from 36.19 to 33.45 ms and p95 from 39.71 to 37.16 ms. Both clients used Mesa llvmpipe software rendering, so these figures do not predict hardware GPU performance.

## v2.1.3

**Current stable client.** Adds Bridging Mod 2.6.2 and its dependency YACL 3.8.2 to the `2.1.2` client. Both are client-only; the `2.1.3` client works with a `2.1.2` server.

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
