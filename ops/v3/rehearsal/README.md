# TaCZ meter — isolated copies only

This fixture observes real client shots. It does not inflict test damage. Install `tacz-meter` under the **rehearsal** world's `datapacks/` directory. It is not part of the release pack.

Create the `v3meter` dummy objective; tag one connected shooter `v3_shooter` and one stationary target `v3_range`. Use a roofed, level range at 16 blocks with identical aim, magazine, chamber state and target on both versions. Before each trial, remove the previous target, equip the shooter and run `function v3meter:arm`. Fire from the client.

Read `#ttk`, `#rounds`, `#hp`, `#fired` and `#active` from `v3meter`. The meter counts ticks from the first observed magazine decrement to the target's observed zero health. Multiple shots within a tick cannot be distinguished. `#rounds` measures magazine depletion to that observation, not confirmed hits. No recorded kill gives `#ttk=-1`; never interpret it as a zero-tick kill. Treat unloaded, missing, despawned or unrelated kills as invalid trials. A static target cannot test approach or evasion.
