execute if score #started v3validate matches 1 if score #paused v3validate matches 0 if score #ticks v3validate matches 0..4319999 if entity @a[gamemode=survival] run scoreboard players add #ticks v3validate 1
function v3validate:sync
