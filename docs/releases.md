# Release history

All releases use Minecraft 1.21.1, NeoForge 21.1.267, and Java 21. Downloads through `2.1.2` retain their original archive bytes.

## v2.1.4 (release candidate)

- [TacZ Unified 0.1.0-beta.1](https://www.curseforge.com/minecraft/mc-mods/tacz-unified/files/9824735), on both sides, adds Create recipes for TaCZ ammunition and firearms and includes a Sophisticated Backpacks ammo bridge. Create, backpack, and Jade support are enabled; JEI integration loads automatically when present. Unified's NPC firearm behavior and its optional Sable fallback are disabled. TaCZ's own Sable support is unchanged.
- [Lithium 0.15.4](https://modrinth.com/mod/lithium/version/DDUrRVCA) is installed on both sides and [Sodium 0.8.13](https://modrinth.com/mod/sodium/version/uMOpc5uV) on the client only. Both use default settings. FerriteCore, Spark, and all other existing mods are unchanged.
- For testing only, import `spore-industrial-survival-2.1.4-prism.mrpack` as a separate Prism instance and use it with an isolated `2.1.4` server.
- **Release blocker:** On an isolated dedicated server, an empty TaCZ Glock did not reload with 36 matching rounds in a carried Diamond Backpack with a tier-2 stack upgrade and none in the player inventory. Adding one loose round allowed a reload: the server took that round and 16 from the backpack, leaving 20 in the backpack and loading 16 in the magazine plus one chambered. The client performs an ammunition check before sending a reload request; Sophisticated Backpacks keeps authoritative contents on the server. The one-round test is diagnostic only, not a fix.
- **Rehearsal:** A Create press produced six 9 mm casings, a crafter made six TaCZ rounds from them, and the Glock loaded all six. The dedicated server opened a restored production save and restarted after a flush; the four existing player data files were byte-identical afterward. Production was not upgraded.
- **Performance sample:** Three 30-second Spark profiles on copies of the same test world (869 loaded chunks, 140–141 entities, no players) measured 20 TPS across all runs. Median tick time was 3.39 ms on `2.1.2`, 2.31 ms with Lithium alone, and 2.24 ms on the full server candidate. Maximum tick times were 133.91, 127.03 and 140.19 ms, respectively. This is not a production load test. Client smoke tests used software rendering; GPU FPS and frame times were not benchmarked.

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
