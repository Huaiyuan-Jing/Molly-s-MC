# Apocalypse Warfare v3.0.0 — 验收记录

状态：开发中。生产部署、RC、正式标签和发行包均须等待迁移、战斗和性能验收。

## Phase 0：2026-12-03 现场核对

- GitHub 当前稳定版为 `v2.1.4`，标签指向 `e2975a9`。开发分支从该标签建立。该基线的 `python3 -m unittest discover -s tests` 通过 12 项测试；这些测试验证发行工具，不验证游戏平衡。
- TrueNAS `app.get_instance` 报告 `minecraft-spore` 正在运行，是绑定 `/data` 的自定义 App。`app.config` 指定 Minecraft 1.21.1、NeoForge 21.1.267、JVM 初始 2 GiB / 最大 6 GiB、容器上限 9 GiB。宿主机报告可见内存 30 GiB，采样时可用约 5.7 GiB。测试负载应放在独立主机。
- `filesystem.listdir` 与 `packs/2.1.4.lock.json` 对比：35 个服务端锁定 JAR 全部存在且字节数相同；另有 `Chunky-NeoForge-1.4.23.jar` 和 `dawnvaults-neoforge-1.0.3.jar`。名称与大小匹配不能代替哈希验证。迁移必须保留这两个生产附加组件。
- TrueNAS 报告定时备份任务已启用。发现 `mc-20261203T103701Z.tar`（1,331,660,800 字节）及其 SHA-256 校验文件。仅发现归档不能证明其可恢复。
- [v2.1.4 的压测](releases.md#v214)来自本地合成负载。不得用它代替生产 MSPT、旧版武器 TTK 或三轮混合袭击结果。

### 隔离恢复演练

- 归档传输中断后续传；完整文件通过原始 SHA-256 校验（`96b1ca4a2bf32b29b1e891551c476bd301e405fa3c213177ffd20676c1502b6e`）。在测试主机的私有目录解包，35 个锁定服务端 JAR 的 SHA-256 全部匹配。
- 使用生产镜像摘要、相同 JVM 及容器内存限额，无端口映射。新世界日志：`Preparing level "world"`、`Done (4.950s)`；恢复副本日志：`Preparing level "world-v2"`、`Done (1.412s)`。后者的四个玩家数据文件启动后均与归档逐字节相同。
- 存档 NBT：`keepInventory=true`、难度 2、世界第 220 天，已启用 `file/spore-qol`、`file/spore-v2-balance`。归档与隔离副本均为 `white-list=false`；不要根据仓库的自建模板推断生产白名单已开启。
- 以上只验证 **v2.1.4 恢复**。不代表 v3 迁移、客户端登录、机器功能、战斗或多人性能通过。
- 隔离旧版服 UTC 19:56:06–20:27:04：一次启动、0 次重启、0 次玩家加入，结束时仍是 0/10 人。Spark 的 5 s、10 s、1 min、5 min、15 min TPS 均为 20.0；最后 100 tick 平均 1.9 ms，P50/P95/P99 为 1.7/3.8/4.7 ms。期间无 `Can't keep up!`，但有 7 条 WARN、16 条 LootDataType ERROR 及 1 条 Spark profiler ERROR，不应报告为零错误。测试主机还运行其他副本，不作为线上多人性能或 v3 验收数据。

### Phase 1 初测：Inquisition

使用[兼容矩阵](v3-mod-compatibility.md)中的 CF 9454841。加载器报告的内部版本为 5.0，不能仅凭文件名判断已安装文件。

- 上游安装器在首次启动时报告 `Installed bundled spore config` 两次。按 TOML 键比较，生产与打包值有 63 项 startup、20 项 common 差异；两个原生区块加载开关均为 true，但两项地表放置行为由 true 变成 false。
- 隔离生产副本首次加载前加入[保护数据包](../ops/v3/README.md)。启动日志 `Done (1.135s)`。控制台仍报告 9 个主世界强制区块，`commandModificationBlockLimit=32768`。这两个结果不能证明实体数量已有上限。
- 首测有三个上游函数因可选模组不存在而解析失败。覆盖这三个函数并执行 `/reload` 后，日志的函数解析错误数为 0，控制台可执行 `inqui:wsp` 与 `inqui:chunkloader`。不需要为此安装额外模组。
- 正常停止保护副本后，将两项地表放置恢复为 true，并设置 `automaticFinalitas=false`。再次启动日志 `Done (1.079s)`；从容器重新读取 TOML，两个地表选项与原生 Proto chunkloader 均为 true，`automaticFinalitas` 仍为 false。此结果只适用于相同 JAR 与其已生成的 config marker。
- 不加保护的独立对照中，新世界及迁移世界分别报告 `Done (4.600s)` 和 `Done (1.099s)`。两者均实测到 196 个主世界强制加载区块、方块修改上限 999999999；迁移前是 9 个区块。这验证了保护数据包的必要性。

### Phase 2–3 兼容性冒烟测试

在同一生产副本依次安装 Undead Revamped + GeckoLib、Mutants and Zombies、The Hordes + Atlas Lib；每次独立启动成功（分别为 1.121 s、1.138 s、1.065 s）。NeoForge 实体注册表包含 53 个 `undead_revamp2` ID 和 8 个 `mutantszombies` ID，包含投射物和辅助实体，不能把 61 个 ID 当成 61 种敌人。

命令生成 `mutantszombies:crawler` 与 `undead_revamp2:thespitter` 成功，属性查询返回基础最大生命 6 和 8，清理命令返回 `Killed 2 entities`。未据此判定自然生成或 TTK 通过。启动后曾记录 3415 ms 的落后告警；测试主机当时运行多个候选实例，不作为生产性能结果。[五套候选尸潮](v3-difficulty.md)使用的 ID 均已与运行时注册表核对。

Hordes 日志依次确认五张 `hordes:warfare_*` 表及 `hordes:default` 脚本加载。重启后读取配置：`enableMobInfection=false`、`spawnAmount=6`、`hordeSpawnMultiplier=1.0`、`hordeSpawnMax=24`。这不证明多人全服硬上限。

### Phase 4 初测与开发包

- 单独加入 In Control! 后启动 `Done (1.077s)`；随后加入 Voiceless Survival 和 Simple Voice Chat，启动 `Done (1.080s)`。两者为实际专服启动，不等于客户端已登录。
- In Control! 保持真菌属性归属 Spore，仅对 Zombie Brute 在 finalize 时提高最大生命。旧规则下命令生成值为 100；新规则启动后同一实体类型实测 150。其他路径仍待验证，不得据此宣称 Hordes 也触发 finalize。
- Voiceless 的生成配置包含 `tacz:gun`，不代表能捕获每种射击。实验配置只启用三类听者、枪声及铁砧声，重启重读确认 `tacz:gun.enabled=true`。Simple Voice Chat 生成配置为 `force_voice_chat=false`。
- `packs/3.0.0-dev1.lock.json` 为内部客户端/服务端试装清单，沿用 v2.1.4 并锁定九个新增主件及依赖（合计 57 项）。客户端排除服务端专用的 In Control!。可运行 `python3 tools/pack.py 3.0.0-dev1` 生成链接清单；服务端演练另用 `ops/v3/config/` 和世界保护包。此构建不是 RC，不可用来直接升级生产服。
- 隔离 Prism 实例通过本机回环转发登录迁移副本。服务端记录 `joined the game`，未要求麦克风或映射语音 UDP 端口。首次命令触发阶段 II 后，Hordes 同时按第 0 天和玩家第 145 天解析相同五种候选，副本存档 `hordes.dat` 出现一条事件记录：`timer=1285`、`spawnAmount=6`。这证明**有客户端时可以启动事件**，不是七天自然触发或多人测试。初次采样玩家约在 Y=77，还不是 Y=90 平台接敌验证。

### 单客户端入侵观测

- 第一轮（Y≈77）：未发送 `hordes stop`。保存后读取 `hordes.dat`，`timer` 从 1285 降至 0，`spawnData` 不再存在。按本版 Hordes 添加的永久跟随范围修饰符 `hordes:horde_range` 清点已加载主世界实体：剩 1 只 Phantom。这只能说明事件正常结束，不能说怪物全部消失。第二轮采样排除此实体。
- 第二轮（Y=90）：从存档查到露天平台，运行时再次核对脚下石块和两格净空，再传送唯一客户端并启动 2400 tick 的阶段 II 事件。玩家继承存档中的**创造模式**。此轮用于观测刷点、构成及成本，不用于评估生存玩家是否遭到攻击。
- 第二轮 UTC 20:23:56–20:25:40：记录到 53 条带尸潮标记的位置样本（不是 53 只怪），包含僵尸、蜘蛛、Crawler、The Spitter 和幻翼。观测 Y=54.40–63.49；距平台最近约 67.37 格。一个波次首次观测到三个僵尸与三只蜘蛛同在海面 Y≈62.35。位置采样不是生成事件钩子，不能把首次观测坐标当作每只怪的精确出生位置。
- 上述区间 9 个 `/tick query` 的百 tick 窗口：平均 MSPT 6.1–8.9，窗口 P95 为 8.7–13.7 ms。这些窗口不是整轮逐 tick 分布，也不是多人负载。
- 第二轮结束后 `timer=0`，`spawnData` 已移除。每 5 tick 给首次检测到的该轮实体加临时身份标记；累计 24 个，采样峰值 6，采样内 4 格接触次数及该轮攻击者样本均为 0。探针在 375/481 次后没有继续调度：峰值和接触统计仅为观测值。结束后另行实时查询，已加载区块内该轮标记实体为 0，第一轮标记的幻翼仍有 1 只。不能据此判定所有卸载区块均无残留。

**第三轮：同平台、生存模式、阶段 II，2400 tick。** 开始前排除旧尸潮实体。`v3surv:raid first` 记录 24 次首次观测；下表使用相对于平台的水平位移，不含玩家或基地绝对位置。

| 首次检测的探针序号 | ΔX / ΔZ（格） | Y | 数量 |
|---:|---:|---:|---:|
| 2 | +11 / +63 | 63.27 | 6 |
| 122 | +63 / +2 | 63.27 | 6 |
| 242 | +12 / −62 | 63.27 | 6 |
| 362 | −20 / +60 | 63.27 | 6 |

- 末次计分板为 `samples=370`、`valid=369`（在平台两格内且处于生存模式）、`seen=24`、`peak=6`、`near4=0`、`hurt_samples=0`。采样提前停止，末次 `now=6` 是旧值。结束后重新查询：目标客户端仍在平台且为生存模式；已加载主世界内第三轮标记实体为 0，旧轮标记实体为 1。刷新后的事件记录 `timer=0`，无 `spawnData`。
- 13 次独立生命检查均为 32，`HurtTime` 均为 0。没有观察到来自第三轮的攻击；10 条稀疏的实体位置记录距平台最近约 67.39 格，不是整个事件的最小距离。14 个百 tick 查询窗口平均 5.6–7.7 MSPT，窗口 P95 7.8–13.3 ms。采样峰值 6 不是硬上限。
- **阶段 II 的海上高空接敌未通过。** 四波都在海面附近首次出现。该轮不能证明所有飞行单位都无法接敌：应在相同夜间平台单独强制选择飞行单位，区分刷点高度、选中概率与飞行 AI 的影响。

## 后续验收关卡

| 阶段 | 通过所需证据 | 当前结果 |
|---|---|---|
| 0 基线 | 备份校验、隔离恢复启动、生产性能及武器基线 | 进行中 |
| 1 感染 | 新世界与迁移世界的初始化、进化、袭击及火器适应 | 未验收 |
| 2 内容 | 分别启动两个候选，导出实体、生成及掉落记录 | 未验收 |
| 3 入侵 | 地面、海上 Y≈90、多人及重叠事件；记录峰值与结束后残留 | 未验收 |
| 4 平衡 | 四类生成路径、枪声及炮台感知、分武器 TTK 与弹耗 | 未验收 |
| 5 增强 | 根据前四阶段实测记录两个条件候选的取舍 | 待前序结论 |
| 6 RC | 最新副本迁移、客户端与工业回归、30 分钟常规、三轮袭击、两小时稳定运行及回滚演练 | 未验收 |
| 7 发布 | 最终离线备份、正式制品、上线快检、标签与 GitHub Release | 未发布 |
