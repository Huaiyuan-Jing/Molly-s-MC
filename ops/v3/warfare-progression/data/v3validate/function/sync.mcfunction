execute if score #ticks v3validate matches 4320001.. run scoreboard players set #ticks v3validate 4320000
execute unless score #started v3validate matches 1 run scoreboard players set #stage v3validate 1
execute if score #started v3validate matches 1 if score #ticks v3validate matches 0..863999 run scoreboard players set #stage v3validate 2
execute if score #started v3validate matches 1 if score #ticks v3validate matches 864000..2159999 run scoreboard players set #stage v3validate 3
execute if score #started v3validate matches 1 if score #ticks v3validate matches 2160000..4319999 run scoreboard players set #stage v3validate 4
execute if score #started v3validate matches 1 if score #ticks v3validate matches 4320000.. run scoreboard players set #stage v3validate 5
execute if score #stage v3validate matches 1 unless score #published v3validate matches 1 in minecraft:overworld run incontrol setnumber v3_runtime_stage 1
execute if score #stage v3validate matches 1 as @a[advancements={v3validate:s1=false}] run advancement grant @s only v3validate:s1
execute unless score #stage v3validate matches 1 as @a[advancements={v3validate:s1=true}] run advancement revoke @s only v3validate:s1
execute if score #stage v3validate matches 2 unless score #published v3validate matches 2 in minecraft:overworld run incontrol setnumber v3_runtime_stage 2
execute if score #stage v3validate matches 2 as @a[advancements={v3validate:s2=false}] run advancement grant @s only v3validate:s2
execute unless score #stage v3validate matches 2 as @a[advancements={v3validate:s2=true}] run advancement revoke @s only v3validate:s2
execute if score #stage v3validate matches 3 unless score #published v3validate matches 3 in minecraft:overworld run incontrol setnumber v3_runtime_stage 3
execute if score #stage v3validate matches 3 as @a[advancements={v3validate:s3=false}] run advancement grant @s only v3validate:s3
execute unless score #stage v3validate matches 3 as @a[advancements={v3validate:s3=true}] run advancement revoke @s only v3validate:s3
execute if score #stage v3validate matches 4 unless score #published v3validate matches 4 in minecraft:overworld run incontrol setnumber v3_runtime_stage 4
execute if score #stage v3validate matches 4 as @a[advancements={v3validate:s4=false}] run advancement grant @s only v3validate:s4
execute unless score #stage v3validate matches 4 as @a[advancements={v3validate:s4=true}] run advancement revoke @s only v3validate:s4
execute if score #stage v3validate matches 5 unless score #published v3validate matches 5 in minecraft:overworld run incontrol setnumber v3_runtime_stage 5
execute if score #stage v3validate matches 5 as @a[advancements={v3validate:s5=false}] run advancement grant @s only v3validate:s5
execute unless score #stage v3validate matches 5 as @a[advancements={v3validate:s5=true}] run advancement revoke @s only v3validate:s5
scoreboard players operation #published v3validate = #stage v3validate
