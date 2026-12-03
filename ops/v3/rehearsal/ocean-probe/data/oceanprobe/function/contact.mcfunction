scoreboard players add #valid oceanprobe 1
execute at @a[gamemode=survival,distance=..2,limit=1] if entity @e[tag=v3_current,distance=..160] run function oceanprobe:distance
execute as @a[gamemode=survival,distance=..2] on attacker if entity @s[tag=v3_current] run function oceanprobe:attacker
