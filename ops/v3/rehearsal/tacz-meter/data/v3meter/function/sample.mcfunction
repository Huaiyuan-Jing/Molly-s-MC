scoreboard players add #clock v3meter 1
function v3meter:ammo
execute if score #fired v3meter matches -1 if score #ammo v3meter < #initial v3meter run scoreboard players operation #fired v3meter = #clock v3meter
execute as @e[tag=v3_range,limit=1] store result score #hp v3meter run data get entity @s Health 100
execute if score #fired v3meter matches 0.. if score @a[tag=v3_shooter,limit=1] v3zk > #priorKills v3meter run function v3meter:finish
execute if score #clock v3meter matches 600.. run scoreboard players set #active v3meter 0
