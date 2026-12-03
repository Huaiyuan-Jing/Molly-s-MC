# Inquisition migration candidate

Use the `inquisition-guard` world datapack only in a rehearsal until combat and growth testing passes. Install it in `<level-name>/datapacks/` **before the first boot** with [Inquisition file 9454841](https://www.curseforge.com/minecraft/mc-mods/spore-inquisition/files/9454841). Installing it after load does not restore deleted chunk tickets. Do not bundle the upstream JAR.

The upstream load tag runs `inqui:chunkloader` at boot. Its function clears all vanilla forced chunks in the dimension, raises `commandModificationBlockLimit` to 999999999, force-loads areas and performs large terrain replacements. The guard overrides this function without rescheduling it. Native Spore Proto chunk loading remains configured separately. Three optional large-blast functions are disabled; the ice bomb keeps a local slowing effect. The optional Wither Storm, Guard Villagers and Touhou Little Maid hooks are inert because their entity types/commands are absent.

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
