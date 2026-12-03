# Isolated flight recorder

Build against the restored Minecraft 1.21.1 / NeoForge 21.1.267 server's exact `libraries/` directory with Java 21. The supplied Java class subscribes to server events only. It does not modify targets, damage, spawn positions, weights or loaded chunks. This is a test instrument, **not a pack dependency**. Never install it in production.

```sh
# From this directory; SERVER is a stopped, isolated instance.
out=$(mktemp -d)
cp=$(find "$SERVER/libraries" -type f -name '*.jar' | paste -sd:)
javac -proc:none --release 21 -cp "$cp" -d "$out" PhantomObserver.java
jar cf "$out/phantom-probe.jar" -C "$out" molly -C . META-INF
```

On the test server, run a mixed event using the ocean selector, then a pure event with the same start time, duration, platform and connected survival player. Query the saved table to verify it actually ran. Retain turret state. Use the server log times of each encounter, not the entire instance lifetime. Player damage records only report the attacker type and a session-local phantom ID; keep raw coordinates and server logs private.

```sh
docker logs --since "$START" --until "$END" "$TEST_CONTAINER" 2>&1 |
  python3 summarize.py > "$PRIVATE_RESULTS/per-phantom.csv"
```

`track` is sampled on the first three ticks and every fifth tick of each eligible phantom. `target` is the live AI target type, `dist` the distance to the nearest player, and `sight` line of sight to that player (not necessarily to the AI target). `hit` is post-mitigation damage; `death` supplies the killing source and owner; `leave` supplies the engine's removal reason. A phantom still alive at cutoff is not a confirmed despawn. A phantom killed before its first tracked tick has no attributable flight record; audit damage-only IDs separately. `player_hits` counts positive player damage events with that phantom as owner, regardless of any later retaliation or death.
