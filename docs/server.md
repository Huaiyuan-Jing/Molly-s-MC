# Host your own Minecraft server

These instructions create a **new world**. The default `3.1.1` server lock installs **51 JARs** for Minecraft **1.21.1** and NeoForge **21.1.267**. The pinned container image includes Java 21. Players should import the `3.1.1` client pack into Prism. Sodium, Bridging Mod, and Bridging Mod's dependency are client-only; FTB Ranks is server-only. The template does not include the original server's world, quest book, data packs, balance tweaks, or player settings.

## Docker Compose (Linux)

1. Install Docker, Compose v2, and Python 3.11 or later. The host must be able to reach the container registry and mod download sites. The example limits the container to 9 GiB and Java to 6 GiB; leave additional memory for the host OS.
2. Clone the repository and run these commands from its root:

   ```sh
   cp .env.example .env
   id -u
   id -g
   ```

3. Edit `.env`. Set `MC_EULA=TRUE` only if you accept the [Minecraft EULA](https://aka.ms/MinecraftEULA). Set `MC_UID` and `MC_GID` to the non-root server account's IDs and set `MC_WHITELIST` to a comma-separated list of Minecraft Java profile names. The default bind address is localhost. For LAN access, set `MC_BIND_IP` to the host's LAN address and check its firewall. Do not expose RCON or management ports.
4. With the default `MC_DATA_DIR=./data`, run the commands below from the repository root. If you change it, use an **absolute path outside the repository**, set the same path in `.env` and the installer command, and give the configured UID/GID read and write access. Git only ignores the default `./data` directory; keep worlds, logs, and player data out of other checkout directories.

   ```sh
   python3 tools/install_server_mods.py --data-dir ./data
   mkdir -p ./data/config
   cp -n packs/3.1.1/overrides/config/tacz_unified_compat-common.toml ./data/config/
   cp -n packs/3.1.1/server-overrides/config/lithium.properties ./data/config/
   mkdir -p ./data/config/elements_utilities
   cp -n packs/3.1.1/server-overrides/config/elements_utilities/*.toml ./data/config/elements_utilities/
   docker compose config --quiet
   docker compose up -d
   docker compose logs -f minecraft
   ```

5. To let ordinary players use `/forceload`, stop the server after its first start, create `./data/world/serverconfig/ftbranks/`, copy `ops/forceload/ranks.snbt` into it, and start the server again. For a different `level-name`, also copy the same file to `./data/<level-name>/serverconfig/ftbranks/`; FTB Ranks 2101.1.5 has been observed reading the legacy `world` path at startup. Verify the rank from the console with `ftbranks list_all_ranks` after a restart. The rank file grants only the vanilla forceload command nodes; see [ops/forceload](ops/forceload/README.md) for scope and rollback.
6. Wait for `Done (...)! For help, type "help"` in the logs, then sign in with a whitelisted account. If a download fails, check upstream connectivity rather than substituting a similar JAR. The installer verifies file sizes and SHA-256 hashes and stops instead of overwriting a mismatched file.

## TrueNAS SCALE (Custom App via YAML)

1. Create a dedicated dataset and note the absolute path to its empty data directory, for example `/mnt/YOUR_POOL/molly-mc/data`. Give the intended container UID/GID read and write access, and make sure the mount's ACL permits directory traversal.
2. On a machine with Python 3.11 or later and access to that dataset, install the locked mods and copy the Unified, Lithium, and Elements: Utilities configurations as shown in the Compose instructions, substituting the dataset's data path for `./data`. Alternatively, stage them in an **empty directory** on another machine and copy `mods/` and `config/` to the dataset. Do not use an existing production dataset for the first test.
3. In Apps, select **Install via YAML** and create a Custom App. The menu name may vary by SCALE version. Paste `compose.yaml` and replace every `${VARIABLE:-default}` with an explicit value: use an absolute `volumes.source` path, set `UID` and `GID` to the IDs allowed on the dataset, set `ports` to the intended bind address (for example `"<NAS_LAN_IP>:25565:25565/tcp"` with the placeholder replaced), and set the whitelist. Set `EULA` to `"TRUE"` only after accepting it. TrueNAS does not use the `.env` file in your local checkout.
4. Deploy the app, check the logs, and test a first login with a whitelisted account. The repository does not configure public forwarding, tunnels, or scheduled backups.

## Stop and maintain the server

Use `docker compose stop minecraft` for Docker Compose, or stop the app from the TrueNAS Apps interface. Back up the entire data directory while the server is stopped. Before upgrading, take an offline snapshot and test on a separate copy. The installer does not remove old JARs, so do not use it for in-place upgrades or downgrades. Do not open an upgraded world with an older pack version.

For an existing `3.1.0` server, the `3.1.1` lock adds only `JadeAddons-1.21.1-NeoForge-6.1.2.jar`; it does not add any other server-side JAR and does not replace the world, datapacks, OPAC claim settings, or unrelated configuration. The client pack removes Freecam and adds the four client-only QoL JARs, so players should update their client to `3.1.1`. Jade Addons is the only `3.1.1` server-side change.

For an existing `3.0.0` server, the `3.1.0` lock adds only Bookshelf, Botany Pots, Botany Trees, Prickle, and the server-only FTB Ranks JAR. It does not remove or replace existing locked JARs. Stage those five JARs and copy `ops/forceload/ranks.snbt` to `<level-name>/serverconfig/ftbranks/ranks.snbt`; do not replace the world, datapacks, OPAC claim settings, or unrelated configuration. The client pack adds the four Botany JARs, so players must update to `3.1.0` before placing or viewing the new blocks. FTB Ranks is not required on clients.
