# TaCZ meter — isolated copies only

This fixture observes real client shots. It does not inflict test damage. Install `tacz-meter` under the **rehearsal** world's `datapacks/` directory. It is not part of the release pack.

Create the `v3meter` dummy objective; tag one connected shooter `v3_shooter` and one stationary target `v3_range`. Use a roofed, level range at 16 blocks with identical aim, magazine, chamber state and target on both versions. Before each trial, remove the previous target, equip the shooter and run `function v3meter:arm`. Fire from the client.

Create `v3zk` with criterion `minecraft.killed:minecraft.zombie`. The fixture currently measures vanilla zombies only. Read `#ttk`, `#rounds`, `#hp`, `#fired` and `#active` from `v3meter`. The meter counts ticks from the first observed decrement of magazine plus chamber to an increase in the shooter's kill statistic, even if the victim is immediately removed. `#hp` is the last observable health, not evidence of survival. Multiple shots within a tick cannot be distinguished. `#rounds` measures ammunition consumed, not confirmed hits. No recorded kill gives `#ttk=-1`; never interpret it as a zero-tick kill. Treat unloaded, missing, despawned or unrelated kills as invalid trials. A static target cannot test approach or evasion.

## Ocean horde probe

Use `ocean-probe` only on the isolated world copy. Place one `minecraft:marker` tagged `v3_platform` at the verified open platform; create the `oceanprobe` dummy objective. Start each 2400-tick event from that marker after running `function oceanprobe:arm`. Invoke the normal Hordes script selection (do not pass a spawn table). Flush the save and confirm the active event's `spawnData.table` before counting a round.

The probe excludes previously loaded horde entities, identifies new arrivals within 160 blocks by their `hordes:horde_range` attribute modifier, and samples every five ticks. A valid contact sample requires a survival player within two blocks of the platform. Positions pair the observed nearest tagged mob with that player's actual position. `#attackSamples` counts samples in which Minecraft's attacker relation points to a tagged mob, **not individual hits**; `#phantomAttackSamples` counts the phantom subset. Lack of attribution does not rule out projectile damage. Measure the loaded-world residual separately after `timer=0` and removal of `spawnData`; do not use a stale scoreboard in its place. Keep raw absolute positions and account records private.
