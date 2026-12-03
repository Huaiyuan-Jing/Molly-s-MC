function v3meter:ammo
scoreboard players operation #initial v3meter = #ammo v3meter
scoreboard players set #priorKills v3meter 0
execute if score @a[tag=v3_shooter,limit=1] v3zk matches 0.. run scoreboard players operation #priorKills v3meter = @a[tag=v3_shooter,limit=1] v3zk
scoreboard players set #clock v3meter 0
scoreboard players set #hp v3meter 1
scoreboard players set #fired v3meter -1
scoreboard players set #ttk v3meter -1
scoreboard players set #rounds v3meter -1
scoreboard players set #active v3meter 1
