execute as @e if data entity @s attributes[].modifiers[{id:"hordes:horde_range"}] run tag @s add v3_old
tag @e[tag=v3_current] remove v3_current
tag @e[tag=v3_attacked] remove v3_attacked
data modify storage oceanprobe:run positions set value []
scoreboard players set #ticks oceanprobe 0
scoreboard players set #sub oceanprobe 0
scoreboard players set #valid oceanprobe 0
scoreboard players set #peak oceanprobe 0
scoreboard players set #seen oceanprobe 0
scoreboard players set #air oceanprobe 0
scoreboard players set #attackSamples oceanprobe 0
scoreboard players set #phantomAttackSamples oceanprobe 0
scoreboard players set #active oceanprobe 1
