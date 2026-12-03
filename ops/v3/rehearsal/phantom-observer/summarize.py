"""Summarize PHOBS records from one matched encounter (private server log on stdin)."""

import csv
import sys
from collections import Counter, defaultdict


def summarize(lines):
    tracks = defaultdict(list)
    damage = defaultdict(list)
    attacks = Counter()
    leaves = {}
    for line in lines:
        if "PHOBS " not in line:
            continue
        kind, *items = line.split("PHOBS ", 1)[1].strip().split()
        row = dict(item.split("=", 1) for item in items)
        key = int(row["id"])
        if kind == "track":
            tracks[key].append(row)
        elif kind in ("hit", "death") and key != -1:
            damage[key].append((kind, row))
        elif kind == "hit" and row["victim"] == "minecraft:player" and float(row["amount"]) > 0:
            attacks[int(row["ownerId"])] += 1
        elif kind == "leave":
            leaves[key] = row["reason"]
    index = 0
    for key, rows in tracks.items():
        # Prior-round phantoms may still be loaded. A new observation starts by age three.
        if int(rows[0]["age"]) > 3:
            continue
        index += 1
        target = Counter(r["target"] for r in rows)
        distances = [float(r["dist"]) for r in rows if float(r["dist"]) >= 0]
        ys = [float(r["y"]) for r in rows]
        hits = Counter(f"{r['source']}:{r['direct']}:{r['owner']}" for k, r in damage[key]
                       if k == "hit" and float(r["amount"]) > 0)
        deaths = [r["source"] for k, r in damage[key] if k == "death"]
        acquired = next((r for r in rows if r["target"] == "minecraft:player"), None)
        yield {
            "phantom": index, "samples": len(rows), "first_y": round(ys[0], 2),
            "min_y": round(min(ys), 2), "max_y": round(max(ys), 2),
            "min_player_distance": round(min(distances), 2) if distances else "",
            "last_age_ticks": int(rows[-1]["age"]),
            "first_player_target_age": int(acquired["age"]) if acquired else "",
            "first_player_target_y": round(float(acquired["y"]), 2) if acquired else "",
            "sight_samples": sum(r["sight"] == "true" for r in rows),
            "targets": ";".join(f"{t}={n}" for t, n in sorted(target.items())),
            "incoming_damage": ";".join(f"{t}={n}" for t, n in sorted(hits.items())) or "none-observed",
            "player_hits": attacks[key], "death_source": ";".join(deaths) or "none-observed",
            "death_owner": ";".join(r["owner"] for k, r in damage[key] if k == "death") or "none-observed",
            "removal": leaves.get(key, "not-observed"),
        }


def flight_paths(lines):
    """Publish heights/distances, not absolute player/base coordinates or runtime IDs."""
    ids = {}
    for line in lines:
        if "PHOBS track " not in line:
            continue
        row = dict(item.split("=", 1) for item in line.split("PHOBS track ", 1)[1].split())
        key, age = row["id"], int(row["age"])
        if key not in ids and age <= 3:
            ids[key] = len(ids) + 1
        if key in ids:
            yield {"phantom": ids[key], "age_ticks": age, "y": round(float(row["y"]), 2),
                   "nearest_player_blocks": round(float(row["dist"]), 2),
                   "target": row["target"], "line_of_sight": row["sight"], "hp": row["hp"]}


if __name__ == "__main__":
    rows = list((flight_paths if sys.argv[1:] == ["--paths"] else summarize)(sys.stdin))
    if not rows:
        sys.exit("No newly created horde phantoms in input window")
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
