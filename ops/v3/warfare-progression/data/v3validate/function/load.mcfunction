scoreboard objectives add v3validate dummy
execute unless score #ticks v3validate matches 0.. run scoreboard players set #ticks v3validate 0
execute unless score #started v3validate matches 0..1 run scoreboard players set #started v3validate 1
execute unless score #paused v3validate matches 0..1 run scoreboard players set #paused v3validate 0
scoreboard players reset #published v3validate
function v3validate:sync
