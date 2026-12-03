scoreboard players add #ticks oceanprobe 1
scoreboard players add #sub oceanprobe 1
execute if score #sub oceanprobe matches 5.. at @e[type=minecraft:marker,tag=v3_platform,limit=1] run function oceanprobe:sample
execute if score #ticks oceanprobe matches 2450.. run function oceanprobe:finish
