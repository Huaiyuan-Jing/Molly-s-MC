# Molly's MC v3：八个候选模组兼容性审计

2026-12-03 静态核对。目标是[验收基线](v3-acceptance.md)的 Minecraft 1.21.1、NeoForge 21.1.267 和[锁文件](../packs/2.1.4.lock.json)中的 Spore 2.2.0j。八个文件都有对应游戏版本及加载器的发行记录；**均未据此判定运行通过**。Inquisition 由测试方单独验证；其余按[设计顺序](superpowers/specs/v3-apocalypse-warfare.md)评估。

表中 CF 指 CurseForge 数字文件 ID；MR 指 Modrinth 发行版本 ID（对应下表校验的主 JAR）。文件链接提供发行信息；项目链接提供许可信息。依赖交叉核对了发行页和实际 JAR 的 `META-INF/neoforge.mods.toml`。许可按项目标注，不据此捆绑第三方 JAR；发行仍用清单下载。ARR = All Rights Reserved。

| 项目 / 许可 | 候选版本 / 文件 ID | 除 Minecraft、NeoForge 外的依赖 | 未验证项 |
|---|---|---|---|
| [Spore Inquisition](https://www.curseforge.com/minecraft/mc-mods/spore-inquisition) · 项目页 MIT，JAR 元数据 ARR | `sporeinquisition-5.1.jar` · [CF 9454841](https://www.curseforge.com/minecraft/mc-mods/spore-inquisition/files/9454841)，内部自报 `5.0` | 必需 `spore [2.1.3,)`；Create 可选。基线满足 Spore 及 NeoForge `≥21.1.212` 声明 | 许可冲突待作者澄清；JAR 带 `configs/spore-common.toml`、`configs/spore-startup.toml`，需比较自动安装前后的配置，以及新旧世界初始化、袭击、Proto 区块卸载 |
| [The Undead Revamped](https://modrinth.com/mod/the-undead-revamped) · ARR | `1.8f+1.21.1-neoforge` · [MR yr1z8iQU](https://modrinth.com/mod/the-undead-revamped/version/yr1z8iQU) | 发行页要求 GeckoLib，JAR 将 `geckolib [0,)` 标为可选；按必需准备，未锁定库版本 | 双端实体及动画、自然生成、掉落、破坏工业方块 |
| [Mutants and Zombies](https://modrinth.com/mod/mutants-and-zombies) · ARR | `1.3.1-NeoForge-mc1.21` · [MR h1OOHldk](https://modrinth.com/mod/mutants-and-zombies/version/h1OOHldk) | 未声明其他必需依赖。虽文件名写 1.21，JAR 的 MC 范围是 `[1.21,1.21.2)` | 单独试装后记录实体、生成与掉落；验证重型单位是否适合仅由事件生成 |
| [The Hordes](https://modrinth.com/mod/the-hordes) · LGPL-2.1-only | `1.21.1-1.6.3f` · [MR gdHByusK](https://modrinth.com/mod/the-hordes/version/gdHByusK) | 必需 Atlas Lib；JAR 写 `atlaslib 1.21.0-1.1.14`。可选 Game Stages、JEI。**发行页的依赖链接指错 MC 版本**，见下 | 验证修正后的库组合、关闭重复感染、地面与海上基地刷点、多人和真菌袭击重叠时的并发与残留 |
| [In Control!](https://modrinth.com/mod/in-control) · MIT | `1.21-10.3.1` **Beta** · [MR 22Tx0R5U](https://modrinth.com/mod/in-control/version/22Tx0R5U) | 未声明其他必需依赖；可选 Lost Cities `≥1.21-8.2.1`、KubeJS `≥2101` | 分别证明自然生成、尸潮、真菌进化及特殊事件触发规则；检查属性不会重复叠加 |
| [Voiceless Survival](https://modrinth.com/mod/voiceless-survival) · ARR | `neoforge-2.0.1` · [MR 4jrtfbBA](https://modrinth.com/mod/voiceless-survival/version/4jrtfbBA) | 必需 Simple Voice Chat，JAR 写 `voicechat [1.21.1-2.6.0,)`；可选 Vic's Point Blank | 无麦克风登录、感知距离；以安静、TaCZ 单发、持续炮台分别作对照，不能从 Point Blank 的联动推断 TaCZ 兼容 |
| [Improved Mobs](https://modrinth.com/mod/improved-mobs) · ARR | `1.21.1-1.16.1-neoforge` · [MR KVvfBlMx](https://modrinth.com/mod/improved-mobs/version/KVvfBlMx) | 必需 TenshiLib `≥1.21.1-2.3.0` | 条件候选：确认能禁用库存偷窃和不可控破坏，与 In Control! 不重复加成 |
| [Mutant Monsters](https://modrinth.com/mod/mutant-monsters) · AGPL-3.0-only | `v21.1.1-1.21.1-NeoForge` · [MR dauEcrnZ](https://modrinth.com/mod/mutant-monsters/version/dauEcrnZ) | 必需 Puzzles Lib `≥21.1.10`；Forge Config Screens 可选 | 条件候选：测重型实体的生成限制、基地破坏、武器击杀时间，与 Mutants and Zombies 的定位是否重复 |

**The Hordes 的依赖不能照发行页自动锁定。** 它链接的 [Atlas Lib UekJfJ7l](https://modrinth.com/mod/atlas-lib/version/UekJfJ7l) 是 `1.12.2-1.1.11`；对应目标平台的候选是 [bpOrAZJe](https://modrinth.com/mod/atlas-lib/version/bpOrAZJe)，文件 `Atlas-Lib-1.21.0-1.1.14.jar`。该组合尚未启动验证。

## 主文件 SHA-256

试装依赖锁点（已下载并按 Modrinth 主文件 SHA-512 复核）：GeckoLib `k7D9pAsm`（4.9.6）、Atlas Lib `bpOrAZJe`、Simple Voice Chat `2s7zUspF`（2.6.22）。不代表运行验收通过。In Control! 项目标注仅服务端安装；不可直接将服务端目录作为客户端发行清单。

对以上链接的主 JAR 字节计算；用于复核选件，不是安装清单。新增依赖的具体文件、校验值及再分发条件仍须在锁定时核对。

| 文件 ID | SHA-256 |
|---|---|
| `9454841` | `8e66ee7e086e40d8f730b7eff602c43cb3e75c411fc0a5a5ae7f04947d9dd929` |
| `yr1z8iQU` | `b8ee3ddff5b0c14259c21200e36c8bf321e3ecdc3ab181bf8a2d90e2bf140206` |
| `h1OOHldk` | `e0631256277d4e7f595ed0d6bb1e46d3d6e7a1a830cc87c87d59d87f99fd5246` |
| `gdHByusK` | `4f4e308d4a412ffd9a2eee71bfb7cf729c306524ccac6b61ab4dcbca648a8574` |
| `22Tx0R5U` | `ed80956fdc224d5a5284eabd92fcb20a3c0b559e23e011296ff29057f62613c7` |
| `4jrtfbBA` | `1ec50b2a7e23ea1aab43df516835e99c85f3e579b6ecc6a2cf319d85e0ff60b0` |
| `KVvfBlMx` | `6c418d7686dea464a96d1d02355cc4bb358d7db46a3525db8dc0395b2a2a9f1b` |
| `dauEcrnZ` | `1e20340a6642dcd6e43399292825f8cd84a079e0b917e36cf7341e787b626a4f` |
