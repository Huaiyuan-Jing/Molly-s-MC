# Apocalypse Warfare：迁移与回滚

> **3.1.2 update:** Stop the server and back up the entire instance before upgrading. Remove `mods/tacz_unified_compat-0.1.0-beta.1.jar` and `config/tacz_unified_compat-common.toml` on both sides. The installer does not delete old files. Items in the `tacz_unified_compat` namespace disappear on load; restore the backup with the old pack to recover them. Keep TaCZ and Create. Set the server MOTD to `Molly's MC - Apocalypse Warfare v3.1.2` without changing the world directory.

> **3.1.1 update:** add only `JadeAddons-1.21.1-NeoForge-6.1.2.jar` to an existing `3.1.0` server. The client pack removes Freecam and adds client-side QoL configuration; no world, datapack, or game-rule change is required. See [3.1.1 release notes](v3.1.1-release-notes.md).
>
> **3.1.0 update:** this is an additive update to a `3.0.0` world. Keep the existing world, datapacks, OPAC claim settings, and `inquisition-guard`. Add the five JARs from `packs/3.1.0.lock.json`, install `ops/forceload/ranks.snbt`, and update clients. Do not repeat the full v3 world migration for 3.1.0. See [3.1.0 release notes](v3.1-release-notes.md).

`3.0.0-dev1` 仅供隔离试验。发行状态见[验收记录](v3-acceptance.md)。不要在生产 `/data` 上直接运行开发版安装器。

正式候选使用 [`3.0.0` 依赖锁](../packs/3.0.0.lock.json)及其 `server-overrides`。在迁移副本现有 `config/openpartiesandclaims-server.toml` 中，仅将 `[serverConfig.claims]` 段的 `enabled` 改为 `false`，不要用只含该段的文件覆盖现有配置。不要移除 Xaero 或修改原版强加载数据。已知风险、未完成的玩法验收见 [3.0.0 发行说明](v3-release-notes.md)。

安装 `ops/v3/warfare-progression/` 到世界 `datapacks/`，不安装 `rehearsal/`。`ops/v3/config/` 是生产基线，其中 `incontrol/spawn.json` 是分阶段 HP 规则，`hordes/data/hordes/horde_data/scripts/default.json` 与数据包内的同名脚本逐字节相同。The Hordes 把 `config/hordes` 作为优先级最高的内置数据包加载，会覆盖世界数据包里的同名脚本；安装后用 `sha256sum` 核对两份脚本一致，否则尸潮会退回模组默认的僵尸表。保留 `warfare-progression` 内部资源命名空间，让阶段、波次和 HP 规则保持一致。按 [`ops/v3/README.md`](../ops/v3/README.md) 安装保护包、生成 SZC 覆盖，并设置 `MAX_TICK_TIME=600000`。

## 迁移副本

1. 从 TrueNAS `app.get_instance minecraft-spore` 读取实时 `/data` 挂载和镜像；从 App 配置记录游戏、加载器、JVM、内存、端口及网络策略。不要导出凭据。自建模板不是生产配置。
2. 校验完整生产归档的 SHA-256，解包到私有空目录。核对实际 `level-name`。本次副本为 `world-v2`，原始归档另存且只读。不要在原档上测试。
3. 按锁文件逐项校验升级文件，核对[兼容矩阵](v3-mod-compatibility.md)；单独保留生产自有 JAR、枪包、数据包、配置、权限及玩家数据。本次生产自有 JAR 为 Chunky 和 DawnVaults；不要从开发锁重新创建一个空服来代替迁移。
4. 首次加载 Inquisition **之前**，在该世界的 `datapacks/` 安装[保护包](../ops/v3/README.md)，同时保留原有两个世界数据包。安装对应版本的服务端配置；不要把 `ops/v3/rehearsal/` 的测量包放入发布环境。
5. 使用无公网端口的隔离实例启动。首次生成配置后正常停服，按测试记录恢复地表设置、核对原生 Proto 加载策略并关闭自动 Finalitas。保留该版本生成的配置 marker；不要手写它来绕过安装器。重启并重新读取设置。
6. 核对实体、维度、KeepInventory、玩家数据、工业网络、炮台及强制加载区块。比对的是同一份存档的迁移前后值。安装器不会删除过期 JAR，也不代为迁移世界。最终 RC 需在**最新**副本上重新验证。

## 正式切换

待所有强制项通过并有可恢复的匹配版本后，公布兼容性与停机时间，确认无人进行关键操作。保存并正常停止生产 App；创建最终离线备份并校验。分开保留旧镜像或摘要、App 配置、服务端发布文件与完整旧世界。使用经过验收的同一批文件切换，保持现有转发、权限及内存限额。启动后先完成连接、库存、存储、生产线与防御设施快检，再恢复游玩。

### 生存规则切换（待验收，不用于 dev1 生产部署）

- 保留并先核对白名单中的实际玩家，再启用白名单；当前生产有名单但服务端未启用。保留 `online-mode=true`。在 TrueNAS App 环境变量与生成的 `server.properties` 两处核对 `gamemode=survival`、`force-gamemode=true`、`difficulty=hard`、`pvp=false`，避免重启时被旧模板覆盖。强制默认模式使离线玩家在下次连接时进入生存，不必离线改写玩家 NBT。
- 权限切换前备份 `ops.json` 与 `whitelist.json`（不进 Git）；移除常驻 OP，通过控制台维护。临时 OP 必须记录目的并在结束后撤销。正常游玩不得借维护权限生成物品；仅在确认 Bug、核实损失与排除重复后补偿。
- FTB Essentials 的实际生效文件为 `/data/config/ftbessentials.snbt`，不是旧 `world-v2/serverconfig` 占位文件。使用 [候选配置](../ops/v3/config/ftbessentials.snbt)；Waystones 配置分别验证经验费用、原生冷却与剧情维度进出。保留现有数据、石碑激活、地图目录与认领，不用重建客户端实例代替迁移。
- Corpse 的服务端配置为 `/data/config/corpse-server.toml`。在隔离副本完成死亡、重启与回收测试前，不在生产关闭 `keepInventory`。成功切换后用 `gamerule keepInventory false` 并保存世界，重启读回。回滚须同时恢复旧版本程序、配置、名单、游戏规则和同一恢复点的世界，不能只把 `keepInventory` 改回去后沿用新存档。

## Finalitas 与长期存档

服务器采用原生单次战役，关闭自动入场，不关闭真菌扩张、进化、Proto 试炼或 Eclipse。玩家可一直留在终局前。腐化自然上限为 396/400（99%）；在 `automaticFinalitas=false` 下，**有效供奉结算后的腐化分数为 396，且 `fin_lock` 未锁定时**仍可启动最终剧情。不要把接近上限后的供奉当成普通补给操作。

决战是**全服共同决定**，不是个人副本。确认玩家同意、另行约定不在线玩家的安排，并在**触发供奉之前**保存并正常停服，保全并校验整个世界（含维度、计分板、调度任务、玩家数据和进度）及匹配的程序、模组和配置。保留一份独立的决战前快照。终局可移动在线玩家、改写重生点、授予进度并改变全服感染状态；通关判定还需要进入出口。不要在生产上试触发。

原生结局清掉脚本所匹配的十龄菌丘、停用腐化计分并削弱残存真菌，但不是清空整张地图。通关后的防守与长期游玩由 The Hordes、其他怪物、工业和自由建设维持。菜单 **Reactivate the infection** 只改变世界状态分数，不保证恢复计分目标、菌丘、战场、延时任务或玩家钥匙进度。**不支持完整二周目**；不把召唤新菌丘当作完整恢复。[版本脚本及决策依据](v3-inquisition-lifecycle-spike.md)。

## 回滚

出现世界或玩家数据异常、关键机器损坏、无法连接、失控感染、无限生成或持续性能退化时，停止新服务器，保留故障数据目录与日志。将最终上线前备份恢复至**另一个空目录**，还原匹配的旧版程序、模组、配置、世界和外部秘密，再重新指向旧目录。归档已脱敏的 RCON 凭据从原秘密来源恢复，不纳入制品。不要用旧程序打开已迁移世界。先在隔离端口测试，再恢复原端口和转发；记录回退时间点及由此丢失的上线后进度。
