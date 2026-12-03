# Spore Inquisition 5.1：传送后，初始巢去哪了？

**玩家传送到巢，不会因此杀死巢。** 5.1 开局生成的 Rednight 是 `spore:mound`（`age:10,max_age:10`），不是 `spore:proto`。下面两条原版命令供有权限的玩家在聊天栏使用；`@s` 是被传送的玩家，后面的实体只是目的地。选择器只能找到当前维度已加载的匹配实体；找不到不等于死亡。

```mcfunction
/tp @s @e[type=spore:mound,nbt={age:10,max_age:10},sort=nearest,limit=1]
/tp @s @e[type=spore:proto,sort=nearest,limit=1]
```

**初始巢的位置和去向。** 以下相对路径均位于 `sporeinquisition-5.1.jar` 的 `data/inqui/function/` 下。

- **开局：** `data/minecraft/tags/function/load.json` 同时注册 `inqui:capullo` 和 `inqui:hour`。`capullo.mcfunction:2–14` 每次加载加一次计数，仅在计数为 1 时，于执行位置上方 2500 格生成缓降的十龄巢和八名使徒。第 5 行的 `kill` 只针对五龄巢。配置菜单的 `/function inqui:summon_primordial_mound` 则在上方 **500** 格另召一组，不能用来寻找原来的巢（`0_config.mcfunction:5`、`summon_primordial_mound.mcfunction:1–10`）。
- **从原址消失：** `hour.mcfunction:2,24–25` 在加载时执行，此后每 3600 游戏秒执行 `tp @e[type=spore:mound,nbt={age:10}] ~ 2000 ~`。它移动所有匹配的十龄巢；X/Z 相对函数执行位置，Y **固定为 2000**。这里没有 `kill`，也没有把玩家传过去。`proto_count1.mcfunction:20–21` 在未找到十龄巢且 `finalitas` 不为 `-1` 时生成的是 `age:1,max_age:4` 的普通巢，不是原巢重生。
- **真正清除初始巢：** 结局脚本 `lore2/20.mcfunction:3–8` 先将玩家送回主世界，再单独 `kill` 匹配的十龄巢并重置腐化分数。玩家回程与巢死亡是同一脚本里的两条不同命令。

**普通 Proto 为什么也会消失？**

- `proto_count2.mcfunction:2–4` 每秒检查：普通 Proto 没有非负计时分数时从 `884000` 开始；`tick.mcfunction:10–11` 调用 `tick/proto_timers.mcfunction:3,18–20`，每个有效 tick 减一，减到 `150000` 直接 `kill @s`。连续计时、20 TPS 下约 **10 小时 11 分 40 秒**。带 `proto_nai` 的从 `54000` 开始，减到 `5` 时在原位放置 `spore:outpost_watcher`，再把自身送到绝对 Y = −400（`calls/nunny.mcfunction:2–3`）。
- **终局清场另算：** `lore/6.mcfunction:5` 已开始把非十龄真菌实体送往执行位置下方 2000 格；`lore/17.mcfunction:3–6` 才把玩家分散到 `inqui:finalitas` 并置 `finalitas=1`。此状态下，`age4.mcfunction:3,7–9` 每 400 游戏秒将不带 `nunny` 的 Proto 和非十龄巢各自下移 2000 格。这是用传送清场，不是玩家 `/tp` 的副作用；`nunny` 和 `proto_nai` 是不同标签。
- **附近的小巢：** Proto 倒计时在七个指定分值调用清理函数，杀死其 175 格内的非十龄巢和 `scamper`，排除十龄巢（`tick/proto_timers.mcfunction:5–12`、`calls/mound_cleaner.mcfunction:1–2`、`calls/mound_cleaner2.mcfunction:1–2`）。
