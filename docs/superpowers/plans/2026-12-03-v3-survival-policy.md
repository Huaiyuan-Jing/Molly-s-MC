# v3 生存规则实施计划

> **For agentic workers:** Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox syntax.

**Goal:** 保留旧世界和工业进度，让普通玩家及游玩中的管理员遵循同一套公平生存规则。

**Architecture:** 原版权限和游戏规则为服务端边界，FTB Essentials 管理有限指令，Waystones 管理设施交通，Corpse 管理死亡掉落。只用成熟模组和原生配置，不实现新权限系统。

**Tech Stack:** Minecraft 1.21.1、NeoForge 21.1.267、Java 21、FTB Essentials、Corpse、现有打包/迁移工具。

**Spec:** [v3 Apocalypse Warfare](../specs/v3-apocalypse-warfare.md) 的生存规则章节；本次用户已提供逐条验收条件。

## 全局约束与回归重点

- 生产只读直至 RC 通过；保留账号、白名单、Waypoints、Waystones、历史资产及无限设备迁移清单，不重置存档。
- 真实非 OP 连接是权限证据。配置、命令树或管理员操作均不能替代用玩家账号验证；用一个认证账号能做的项目先完成，缺少第二个客户端的双人动作不能冒充实测。
- 优先排查：掉落保存失败或复制；剧情维度的进出和死亡；命名空间、JEI/地图/模组 GUI 的旁路；冷却与重连绕过；迁移后白名单误锁合法玩家。

## 任务 1：基线、锁定依赖与配置

- [ ] 在 `docs/v3-acceptance.md` 记录生产 App 和最新归档的实际规则，仅公开 OP/白名单计数和游戏模式的汇总；不输出账号与库存。调查持续性创造方块/炮台并列入替换清单，不拆除设备。
- [ ] 用原版 JAR 元数据及生成文件核对候选 FTB Essentials `2101.1.10`、Corpse `1.1.22`；前者复用已有 FTB Library，不带 FTB Ranks。按实际安装判断额外装备栏及必要兼容，不为测试引入 Curios。
- [ ] 添加下一版开发锁和 `packs/<版本>/` 配置；用现有打包测试核对服务端/客户端文件、哈希及不内嵌 JAR。把原版 `Survival`、强制默认模式、Hard、关闭 PvP 和保留白名单写入迁移说明。仅在隔离副本撤销 OP、启用生存策略及关闭 KeepInventory。

## 任务 2：非 OP 权限与交通

- [ ] 按生成的 FTB 配置限定 1 Home、10 秒等待、Home 120 秒、TPA 60 秒、Spawn 120 秒；禁用 Back/RTP/Warp 和无关管理/作弊功能；以实际版本支持为准，记录移动/受伤取消及其他偏差。用原生维度限制隔离剧情维度，核对 Waystones 可否无经验、保持网络和正常跨维度。
- [ ] 在独立副本用普通账号测连接、Home 数量/等待/冷却、Spawn、TPA 待同意；对照管理指令、别名、JEI、Waypoint、Inquisition 菜单和 Corpse 传送入口。保留坐标与死亡标记，不允许任意坐标传送。进出 Finalitas 仅在可丢弃副本验证；原生不能把玩家安全带回时不动剧情代码，记录并划为发布缺口。

## 任务 3：死亡恢复、交付和回滚

- [ ] 启用 Corpse：多人可协助，非空尸体不定时销毁，岩浆与虚空需安全回收。先用隔离的标记物品做前后 NBT 对照，再测枪械/配件、背包内容及升级、附魔装备、副手和现有额外栏位。覆盖普通、爆炸、岩浆、虚空、跨维度、剧情死亡以及重启后回收。若观察到丢失、重复或无法访问，不在生产关闭 KeepInventory。
- [ ] 更新 `README.md`、`docs/server.md`、`docs/v3-upgrade.md`、`docs/releases.md`、`docs/v3-acceptance.md`。只有全部强制项合格，才在最新副本作 RC、部署前备份和回滚；启动后核对白名单、可访问存档、KeepInventory 和无常驻 OP。当前测试记录不代替最终发布包的复测。
