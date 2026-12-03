# TaCZ 与动态战斗平衡 — v3 技术调研

**决策已关闭：** 负责人批准方案 A；不引入动态难度模组或自定义系统。以下以报告原有证据为准，后续仅在[常规验收](v3-acceptance.md)补充实测。

**建议：v3.0.0 采用 A（现有模组的有限阶段），不加入新的动态难度模组。** 当前已有兵种与火力差异，真正缺的是对重型目标、后期真菌与有限弹药防御的实测曲线。按全服 TTK 自动补偿会先引入新的归因与叠加问题，并不能填补这些证据。以下区分 **静态证据**、**已有实测**、**推断/未知**。本次没有修改发行配置、存档或服务器。

## 现有系统实际如何增长

依据 [dev1 锁文件](../packs/3.0.0-dev1.lock.json)、[候选配置](../ops/v3/config/)、[运行验收](v3-acceptance.md)及锁定 JAR。权限改革不改变本报告的战斗样本；实测难度、装备和环境不能外推到最终 Hard 配置。

| 系统 | 已核实的增长输入与边界 |
|---|---|
| **Spore 2.2.0j + Inquisition 5.1** | 原生 `Infected.awardKillScore` 更新的是**感染者自身击杀数**，进化路径读取 `min_kills`、`min_kills_hyper`，不是统计玩家杀怪效率。`proto_count1` 每 1800 游戏秒按可查询的普通 Proto/十龄菌丘累计腐化；供奉也是输入。`20_sec_timers:31–35` 在 80/160/240/320 分分别给予 `#inqui:adaptations` 生命提升/力量/速度/抗性，并在 320 给灾厄打 `overcharged_calamity`。后者分实体写 `adaptation`、`ores`、`wood` 等，并叠加速度、抗性和专用属性；不是简单乘血量。候选关闭自动 Finalitas，腐化 396 封顶，仍高于全部强化阈值。Proto 试炼和 Eclipse 用各自的计时器；[世界生命周期](v3-inquisition-lifecycle-spike.md)另述。 |
| **Spore 高级单位伤害入口** | `Calamity.hurt` 对超过 `getDamageCap()` 的常规伤害进行截断；另有冻结伤害分支。隔离服 `spore-startup.toml` 的截断例：Stahlmorder 50、Howitzer 100、Hindenburg 40；Proto 有单独的上限配置 20。当前 `Should evolved and hyper have a damage cap on hard mode?` 为 `false`，不能假定所有高级怪都统一截断。`setDefaultAdaptation` 读取世界心智数与配置阈值；各种子类有自己的形态/机制。这里没有证明按枪械 DPS 学习；不能仅凭 `spore:ballistic` 等属性名推断 TaCZ 伤害减免。 |
| **Undead Revamped 1.8f / Mutants and Zombies 1.3.1** | `ThespitterEntity.createAttributes` 基础 8 HP、速度属性 0.30；不要和 75 HP、有远程攻击的 `mutantszombies:spitter` 混淆。`CrawlerEntity` 基础 6 HP、0.35；`ZombieBruteEntity` 为 100 HP、16 护甲、0.21；`MutantBruteEntity` 为 120 HP、18 护甲、0.20。主要是不同实体的固定属性和 AI，不是随玩家枪械增长。候选限制部分原生刷怪与破坏；参见[注册清单](v3-entity-audit.csv)。**Mutant Monsters / Improved Mobs 未安装**。 |
| **The Hordes 1.6.3f** | 玩家时间七天一轮；6 只/波，600 tick 间隔、2400 tick 持续，近邻活跃玩家影响波量（配置 0.5），不是读取击杀速度。I–V 是人工选择的固定兵种配比，当前 II，海洋覆盖提高幻翼比例。`hordeSpawnMax=24` 是单事件检查，不是全服硬上限。 |
| **In Control! 10.3.1** | 当前只对 Zombie Brute `finalize` 乘血量 1.5（此前 100→150 HP 运行验证）；对两个亡灵命名空间执行数量/位置过滤，拒绝 Bomber。不是持续 AI 或武器传感器；自然、命令、尸潮、进化路径的覆盖需分开确认。不能把 position 过滤当所有创建实体的全局限额。 |
| **Voiceless 2.0.1** | 配置监听者为僵尸、Crawler、The Spitter，范围 20/24/16；登记 `tacz:gun`。`SoundEventHandler.onPlaySound` 只处理匹配的客户端 `SimpleSoundInstance`，TaCZ 还用自有枪声实例。读到配置不是证明每次开火都会引怪；消音、仅服务端炮台及多客户端听到同一声音的行为仍未知。感知是压力手段，不是属性增长。 |

**六项答案：** ① 真菌会自动变强，普通亡灵没有全自动统一成长。② 输入主要是已加载感染节点、腐化、原生进化、玩家时间及邻近玩家数；不是有效枪械输出。③ 当前没有以实际 TaCZ DPS/TTK 调整难度的闭环。④ 类型有固定角色和部分原生阈值/伤害上限，没有统一的逐怪成长曲线。⑤ 当前已知 1.5× 规则只作用于 Zombie Brute，不与真菌定时强化直接重叠；同一真菌可同时受原生属性、腐化效果和形态影响，新增难度层会引入额外叠加。⑥ V 阶段加入重型成员，但现在只有 II 的接敌证据，**不能断言 V 能打穿工业基地**。

## TaCZ 代表武器：真实属性与估计输出

锁定 `tacz-neoforge-1.21.1-1.2.0-hotfix.jar` 中 `assets/tacz/custom/tacz_default_gun/data/tacz/data/guns/*_data.json` 的下列八份文件与隔离服实际导出文件逐字节相同。服务端伤害、护甲穿透和爆头倍率均为 1.0。`EntityKineticBullet.getDamage` 从距离阶梯选择值；下表用近距首段，不用 `bullet.damage` 直接替代（Glock/M107 两者不同）。数值为 **Minecraft 生命点**，不是现实枪械数据。

| 类别 / 游戏内武器 | 近伤 / 穿甲分量 | 首段→后段衰减（格:伤害） | RPM / 弹匣 / 空仓换弹秒 | 理论连射→含换弹 DPS |
|---|---:|---|---|---:|
| 基础 / Glock 17 | 7 / 0% | 18:7 → 45:5 → 尾段 4 | 400 / 17 / 1.88 | 46.7 → 26.9 |
| 常规步枪 / M4A1 | 7 / 20% | 32:7 → 64:6 → 4.5 | 800 / 30 / 2.20 | 93.3 → 47.2 |
| 高单发自动 / HCAR | 18 / 40% | 32:18 → 64:15 → 96:12 → 10 | 350 / 20 / 3.57 | 105.0 → 51.4 |
| 高射速 / Vector .45 | 8 / 20% | 15:8 → 36:6 → 50:5 → 4 | 1200 / 20 / 2.47 | 160.0 → 46.1 |
| 狙击 / M700 | 24 / 50% | 48:24 → 96:19 → 190:16 → 14 | 名义 180、含拉栓估为 ≤80 / 5 / 3.45 | ≤32.0 → ≤16.7 |
| 反器材 / M107 | 50 / 50% | 65:50 → 120:40 → 35 | 250 / 10 / 5.25 | 208.3 → 65.4 |
| 重火力 / Minigun | 8 / 50% | 50:8 → 95:7 → 6 | 名义 1200 / 库存供弹 / 有过热 | 名义 160.0，实际含热量修正；持续值未知 |
| 特种 / M320 | 10 直击 / 0% | 无伤害阶梯；另有配置爆炸 50 / 半径 6 | 150 / 1 / 3.0 | 直击 25.0 → 2.9；不把爆炸相加 |
| 自动炮台 | 由装入的枪与弹种决定 | 目标约束、可见性、跟踪、枪包共同决定 | 装 Glock 时参考对应行，不当作炮台实测 | 未实测持续 DPS；已实测拦截 |

口径：短时 `D × RPM/60`，稳态 `D × N / (N × 60/RPM + 空仓冷却秒)`，不计膛内额外一发、散布、找目标、点射、移动、TPS、部位、弹飞行和伤害免疫。首段阈值不是最大射程；弹丸寿命、速度、阻力和重力仍决定能否命中。样本中 M4A1 相对 Glock 有约 **1.76×** 理想稳态提升，M107 约 **2.43×**，而近距单发约 **7.14×**；这不是一条所有场景都单调的「等级线」。Vector 短时更快，却被小弹匣和近距离衰减约束；M700 用单发/距离换掉持续压制能力。

- **伤害不是原版护甲公式直接作用于枪面板。** `EntityKineticBullet.tacAttackEntity` 把命中拆为正常/绕甲部分，写入免疫时间并分别 `hurt`；`data/minecraft/tags/damage_type/bypasses_armor.json` 标记两条绕甲分支、`bypasses_invulnerability.json` 标记 `bullet_void` 两种，`data/tacz/tags/damage_type/bullets.json` 汇总四种。护甲绕过不等于绕过所有抗性、模组减伤或自定义伤害上限。对单次 `hurt` 的截断针对每个实际调用；不同弹种未必改变伤害类型，不能宣称换弹种必定解除适应。
- **命中来源有两层。** `createDamageSources` 通常以弹丸为 direct entity、弹丸 owner 为 causing entity；特殊目标标签可伪装近战直接来源或改用魔法/虚空路径。海洋服日志直接观察到炮台击杀的 owner 是 `tacz_turrets:turret`，而非炮台玩家。只匹配原版 `arrow` 或只看 direct entity 的候选会漏判；能通过 causing entity 匹配玩家的候选也不能据此证明整场 TTK 归因正确。
- **击退与配件不是同一个倍率。** 样本常规枪的 `knockback=0`；Minigun 为 0.1，M320 的爆炸字段另开击退。`extended_mag_3` 在支持它的 M4A1 上把 30 提至 60，理想稳态 47.2→62.7（约 +33%，不含瞄准代价）；`stock_m4ss` 的垂直/水平后坐倍率为 0.85/0.90；`muzzle_silencer_mirage` 以射程倍率 0.8、较慢瞄准等换取声音距离 −24 与爆头倍率修正。配件兼容和真实命中率须另测，不能把这些数直接加到 DPS。
- **弹药是成长约束。** TaCZ Unified 的 `recipe/` 中，9 mm、5.56、.45、.30-06 强调压制普通黄铜弹壳，6 壳 + 1 微量火药产 6 发；.308 另消耗青金石，40 mm 用大份火药。.50 BMG 每发用 1 重型壳、烈焰棒、火药、青金石，重型壳还需各 2 张硬化铁/黄铜板。是游戏配方比较，未测实际每小时吞吐。只实测过 [9 mm 工序和复产](v3-acceptance.md#基地结构抽样)；现有创造弹药箱不计为工业供应。

## 已有实测与剩余证据

| 样本 | 观察结果 | 不能推出 |
|---|---|---|
| [24 次配对客户端击杀](evidence/v3/zombie-weapons.csv) | dev1 无甲静止僵尸（8 格）：M4A1 4–9 tick / 3 发，Vector 3–4 tick / 4 发，M700 和 M107 均 1 tick / 1 发。 | 无法从单发门槛区分两支重枪的成长；目标不测护甲、主动接敌、换弹和枪声。 |
| [海洋混合波逐实体轨迹](evidence/v3/phantoms-mixed.csv) | 9 只幻翼均曾锁定玩家，3 次可归因平台命中（各 0.144 伤害），8 只被炮台击杀；最近 1.43 格。 | 不是阶段 V，也非有限弹药持久防御。不能把大量拦截当作怪物无威胁。 |
| [并发与单客户端稳定性](v3-acceptance.md) | 替身事件能叠加到 72 本轮实体；正常游戏时间推进的替身波有事件所有者边界故障。单旁观客户端两小时约 19.99 TPS，百 tick 样本均值 6.2–49.5 MSPT。 | 替身不是真实联机；旁观不是满载。无新增候选的性能对照，也无最高阶段攻势通过证据。 |

不重复普通僵尸实验。后续若需要补证，优先同条件对照 **Glock / M4A1 / M107** 对 **Crawler、两种 Spitter 中选一、Zombie/Mutant Brute、精英真菌、一个灾厄**；Boss 单列需完成原生机制，不用冻结的命令替身冒充。原始表记录每发最终伤害及类型、TTK、耗弹、首次接敌及有效攻击次数，再做一轮有限供弹混合波，比较相同在线人数的 MSPT/实体数。现有证据不足以给这些实体填入假设的 TTK。

## 可实现的成长与边界场景

**A 可以实现世界阶段 × 类型，但不是自动检测火力。** Hordes 表控制兵种，In Control! 的实体选择与生成规则控制少量指定属性，Spore 各自掌管进化、灾厄和剧情。平滑配置需要在生成端按实际可用条件分档；已有实体不会仅凭切换表自动改写。上限由固定表/有限倍率决定。新增武器包先复测代表目标及弹药供应，不要为每支枪调全世界或触碰上游源码。

### B · Improved Mobs：按时间成长，不按火力成长

[1.21.1-1.16.1 NeoForge 发行版](https://modrinth.com/mod/improved-mobs/version/KVvfBlMx) 要求 NeoForge ≥21.1.233、TenshiLib ≥1.21.1-2.3.0；当前加载器满足，但两套候选均未安装。静态检查基于相同哈希的发布 JAR、内置数据及对应作者源码。

- **难度信号。** 默认以实体周围约 256 格的玩家难度均值取值，也有附近最大值、总和、全局和距离模式。默认每超过 2400 个主世界日时 tick 增加 0.1，允许补算跳时，250 后默认曲线停止递增。AFK 配置注释说 0 禁用，但个人递推实际上在 `afkTick > 配置值` 时提前返回，默认 0 需实测，不能承诺挂机永远不长；全局递推不经此分支。死亡会怎样影响本服配置仍未实测。[默认曲线](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/main/java/io/github/flemmli97/improvedmobs/common/config/Config.java#L49-L72) · [AFK 实现](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/main/java/io/github/flemmli97/improvedmobs/common/difficulty/PlayerDifficulty.java#L40-L72)。
- **TaCZ 与裁剪。** [`TACZGuns`](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/main/java/io/github/flemmli97/improvedmobs/api/item/impl/integration/TACZGuns.java#L41-L80) 是让怪物持枪射击及换弹，不是识别玩家 TTK。可按实体 ID、标签或命名空间排除 `ATTRIBUTES` 等特性；按实体选择数据包公式，可把时间难度映射为非线性、封顶的属性值。默认公式对本模组附加量设上限：生命 +500% 基础值、攻击 +300%、速度 +0.1；这不是叠加其他模组后的上限。属性持久写入实体，不实时跟随玩家。全局属性可排除以避免与 In Control! 重复；但附魔及某些目标 AI 有独立入口，不能把单项过滤或 `ALL` 当作完整排除。若未来只试抗击退、机动和 AI，先隔离证明其余效果、掉落和破坏路径确已关闭。[默认属性](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/generated/resources/data/improvedmobs/improvedmobs/config/attributes.json) · [过滤](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/main/java/io/github/flemmli97/improvedmobs/common/config/values/EntityFeatureConfig.java#L30-L83) · [功能入口](https://github.com/Flemmli97/ImprovedMobs/blob/625271642b6a006dca22024b24a9bbe6b5c059d7/common/src/main/java/io/github/flemmli97/improvedmobs/common/events/EventCalls.java#L157-L241)。

### C · ddd’s harder mobs：有 TTK 回路，但不稳定归因枪械收益

[1.2.0+neoforge（1.21.1）](https://modrinth.com/mod/NunrKBiI/version/itbnvZf4) 标为服务端模组，无其他模组依赖，JAR 要求 NeoForge ≥21.1.227。以下是这一发行版的静态行为，不是与 dev1 联机的兼容性证明：

- **算法和下降。** 首次有效玩家伤害到死亡按墙钟计时，舍入到 0.5 秒；每玩家跨已登记类型共享指数加权 TTK 统计，用偏移和限幅后的 z 分数调级。快杀可升、慢杀可降，常规调整默认约 ±5，玩家级别 0–35；死亡清统计并按比例扣级。切回低级武器不会立即降级，空闲也没有实测的自动恢复保证。低等级样本检查先算 `requiredMobLevel = mobLevel - 非负容差`，再比较 `mobLevel < requiredMobLevel`，默认不能阻挡此类样本。农场/低级武器可能污染统计，不保证可稳健学习实际输出。[计时与等级](https://github.com/denialpan/danshardermobs/blob/e4daccbd533799998d6e57f6493cf9cd66f5a4f7/src/main/java/com/danpan1232/danshardermobs/scale/ScaleFactor.java#L60-L165) · [算法](https://github.com/denialpan/danshardermobs/blob/e4daccbd533799998d6e57f6493cf9cd66f5a4f7/src/main/java/com/danpan1232/danshardermobs/util/EvaluatePlayerLevel.java#L19-L69)。
- **伤害归因。** 首伤和死亡都要求 `DamageSource.getEntity()` 是 `Player`。因此直接由玩家持枪、由 TaCZ 记录其为造成者的命中符合来源条件；未验证单发击杀及双段伤害的事件顺序。现有炮台日志中的造成者是炮台实体，不能直接计作玩家；炮台削血、玩家补刀的混合战仍可能计入。记录不保存首击玩家，不按参与者分摊，整段 TTK 归最后一击玩家。多人集火和装备差距会污染个人样本。[事件入口](https://github.com/denialpan/danshardermobs/blob/e4daccbd533799998d6e57f6493cf9cd66f5a4f7/src/main/java/com/danpan1232/danshardermobs/event/ScaleEvents.java#L63-L100)。
- **逐怪配置及反馈风险。** 只处理精确 ID 数据白名单；原版发行只附 `minecraft`、`cataclysm` 条目，Spore 和两套亡灵不会自动获得逐怪曲线。生成时取模拟距离内最近玩家级别，加入 HP（默认每级 +1；Boss 可乘额外系数），支持逐类型最小/最大 HP。默认 `-1` 最大值回退为整数上限，不是一个有意义的平衡限制。改过的实体打持久标记；按类型的某些能力开关虽被解析，当前生成分支未消费。`disabled` 也不完全排除已登记实体进入 TTK 回调。生成侧与 In Control! 两次写属性的顺序、终局 Boss 的自定义伤害入口和存档退出均未实测。[生成与 HP](https://github.com/denialpan/danshardermobs/blob/e4daccbd533799998d6e57f6493cf9cd66f5a4f7/src/main/java/com/danpan1232/danshardermobs/event/ScaleEvents.java#L189-L269) · [默认数据](https://github.com/denialpan/danshardermobs/blob/e4daccbd533799998d6e57f6493cf9cd66f5a4f7/src/main/resources/data/danshardermobs/hostile/default.json)。

**可行性判断：** B 能用原生公式近似所需曲线形状，但输入是时间/位置，不是 `P`。C 有双向调级和逐怪 HP 上限，但默认并不保证玩家升级后的收益不会被补偿掉。C 可核对作者源码及发布包，**长期维护响应与永久多人服稳定性没有证据**；不因为可下载或宣称兼容枪械就判为成熟。两者均不纳入当前锁文件。

**D 的最接近原生替代是「世界阶段 + 类型 + 独立原生机制」。** 这能覆盖三个确定性维度，但不能把真实表现写成按实体 `H = min(H_max, P^α)`。若将来实现完整反馈，还需按玩家、目标角色、伤害来源维持带版本的滚动样本，排除炮台/刷怪机/生成替身，处理跨维度、掉线、协作、死亡后弱装备和重启；脚本或服务端模组的归因、存档迁移和监控是持续成本，不建议在 v3.0.0 引入。

如需以后验证公式，`P` 应使用同类目标上**含换弹与实际命中**的有效输出，不能用面板或历史最快 TTK；`H` 应使用同样条件下的有效生存能力，不能只看 HP。示例 `P=4`，分别用 α=0.10/0.35/0.50/0.65/0.80 时，无上限计算为 **1.15/1.62/2.00/2.46/3.03×**，始终小于玩家四倍增益。作为后续实验的**保守上限而非拟发布配置**：普通约 1.15×、特殊亡灵 1.5×、精英感染者 2×、重型变异体 2.5×；Boss 优先保留原生战斗阶段和伤害上限，若另测也不高于原生有效生存的 3×。已存在的原生抗性须纳入总预算，不叠加额外生命倍率去追到上限。用低样本回退、分段延迟和升降滞回避免可见的即时追平。

| 长期场景 | 风险与验收原则 |
|---|---|
| 新人进入工业服、装备差距 | 阶段 V 不能全图覆盖自然生成。保留普通怪、接近初始区域或无重型事件的生存路线。按不同装备玩家测，不以老玩家输出定所有人的难度。 |
| 多人集火 / 自动炮台 / 刷怪农场 | 区分直接玩家伤害、混合来源、炮台所有者与实体年龄；不能按最后一击把协同输出记到一个人，也不能让自动化稳定推高全服。当前没有这种反馈，未来测资质前默认排除。 |
| 挂机 / 死亡 / 降级装备 | 在线时间可能推进真菌、Hordes 或候选难度，却没提高装备。不给死亡另加增难；为后续动态方案检查离线与换枪后的下降，不允许用单个弱武器样本操纵全局。 |
| 新高伤害枪包 / 阶段封顶 | 先测穿甲、伤害截断、多投射物与炮台过滤；封顶后难度用站位、飞行、远程和补给保持，不用不停增加血量/数量。 |
| 腐化 396 / 真菌战役结束 | 396 已触发真菌最高配置阈值，不需再加额外全局难度层。结局后预计 Hordes 和独立怪物系统继续；[生命周期报告](v3-inquisition-lifecycle-spike.md)说明不是实测过的通关后负载。 |

**职责划分：** Inquisition 管真菌形态、腐化及原生抗性；Hordes 管队伍构成及事件节奏；In Control! 管少量明确归属的基础属性/刷点；Voiceless 只管感知；TaCZ 与工业线负责让装备、训练和补给产生真实收益。同一个属性或实体生成路径应只有一个外部系统负责调节。

## 成本与决策

以下为一名熟悉整合包的维护者的人工估算，不含等自然事件或组织玩家。只对实际引入的机制承诺回归，新增内容先用同一战斗样本筛查，而不是逐支枪重调。

| 方案 | 一次性实施 | 新枪包 / 新怪物模组 | 上游更新、日常运维与故障 |
|---|---|---|---|
| **A：现有阶段** | **低，1–2 人日**做代表目标、分类及配置回归；无新增依赖或代码。 | 枪包半天左右做极值与同靶对比；怪物半天至一天做注册、规则归属与进攻角色。 | **低**，通常只在整合包更新或攻击配置明显失衡时调；用相同阶段、实体属性和事件日志定位。性能风险主要来自真实兵种与数量，不新增滚动状态。 |
| **B：Improved Mobs** | **中，2–4 人日**查重叠、模板、物品或 AI 开关并测区分不同世界；另有 TenshiLib。 | 枪械需重筛兼容归因和配发；怪物需维护白/黑名单和属性所有权，约半天至一天/批。 | **中**，每次上游更新重测时间、死亡、叠加及 AI；旧实体的已写属性不应假定卸载模组即可还原。 |
| **C：TTK 自适应** | **中–高，3–6 人日**做数据、TaCZ 与炮台归因、学习前后和装备收益对照；不满足归因或上限时停止，不默认补代码。 | 新枪包需比较学习前后与降级恢复；新怪物须校验独立基准及多阶段机制，约 1 人日/批起。 | **中–高**，每版重测协作、击杀来源、刷怪场、存档与旧实体状态；易出现无法靠单条日志解释的调难。 |
| **D：完整混合反馈** | **高，1–3 人周起**，需有可验证的输出归因、每类曲线、持久化和迁移；仅做原生近似则回到 A。 | 每个新枪/怪物族都检查来源和分组，尤其多段伤害、切阶段及非玩家伤害。 | **高**，每版额外约 1–3 人日做性能、恢复、跨版本状态和协同；修复需考虑现存实体及历史数据。 |

**推荐路径：** v3.0.0 先保留 A，不把 B/C/D 当发布前置。B 只有在独立验证后证明某些机动/AI 能力能补足现有兵种缺口、且不覆盖 Spore 与已调属性时才值得另开候选；C 在输出归因、限幅和低装备玩家恢复未证实前不适合永久存档；D 等阶段实测显示确实需要玩家反馈再议。游戏内仍有明显装备收益，没必要先搭一个自动抵消它的系统。
