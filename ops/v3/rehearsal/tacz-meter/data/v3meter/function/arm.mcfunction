execute store result score #initial v3meter run data get entity @a[tag=v3_shooter,limit=1] SelectedItem.components."minecraft:custom_data".GunCurrentAmmoCount
scoreboard players set #clock v3meter 0
scoreboard players set #hp v3meter 1
scoreboard players set #fired v3meter -1
scoreboard players set #ttk v3meter -1
scoreboard players set #rounds v3meter -1
scoreboard players set #active v3meter 1
