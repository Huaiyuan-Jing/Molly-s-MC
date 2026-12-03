execute store result score #ammo v3meter run data get entity @a[tag=v3_shooter,limit=1] SelectedItem.components."minecraft:custom_data".GunCurrentAmmoCount
execute if data entity @a[tag=v3_shooter,limit=1] SelectedItem.components."minecraft:custom_data"{HasBulletInBarrel:1b} run scoreboard players add #ammo v3meter 1
