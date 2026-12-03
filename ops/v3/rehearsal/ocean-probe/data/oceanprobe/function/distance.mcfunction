data modify storage oceanprobe:run positions append value {}
data modify storage oceanprobe:run positions[-1].mob set from entity @e[tag=v3_current,distance=..160,sort=nearest,limit=1] Pos
data modify storage oceanprobe:run positions[-1].player set from entity @p Pos
