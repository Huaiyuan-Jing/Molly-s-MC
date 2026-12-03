scoreboard players set #sub oceanprobe 0
execute as @e[distance=..160,tag=!v3_old,tag=!v3_current,type=!minecraft:player] if data entity @s attributes[].modifiers[{id:"hordes:horde_range"}] run function oceanprobe:identify
scoreboard players set #live oceanprobe 0
execute as @e[tag=v3_current] run scoreboard players add #live oceanprobe 1
scoreboard players operation #peak oceanprobe > #live oceanprobe
execute if entity @a[gamemode=survival,distance=..2] run function oceanprobe:contact
