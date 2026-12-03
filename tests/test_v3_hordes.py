import json
import unittest
from pathlib import Path


DATA = (Path(__file__).resolve().parents[1] / "ops/v3/config/hordes"
        / "data/hordes/horde_data")


class OceanStageTest(unittest.TestCase):
    def test_land_keeps_baseline_and_only_ocean_changes_flight_weight(self):
        land, ocean = json.loads((DATA / "scripts/default.json").read_text())
        self.assertEqual(land["conditions"], [])
        self.assertEqual(ocean["conditions"], [
            {"name": "hordes:biome", "value": "#minecraft:is_ocean"}
        ])

        def weights(rule):
            self.assertEqual(rule["function"], "hordes:set_spawntable")
            table, = rule["value"]
            namespace, name = table.split(":")
            self.assertEqual(namespace, "hordes")
            entries = json.loads((DATA / "tables" / f"{name}.json").read_text())
            result = {}
            for entry in entries:
                entity, weight, start, end = entry.rsplit("-", 3)
                self.assertNotIn(entity, result)
                self.assertEqual((start, end), ("0", "0"))
                result[entity] = int(weight)
            return result

        land_weights, ocean_weights = weights(land), weights(ocean)
        self.assertEqual(land_weights.pop("minecraft:phantom"), 5)
        self.assertEqual(ocean_weights.pop("minecraft:phantom"), 50)
        self.assertEqual(land_weights, ocean_weights)
        self.assertEqual(len(land_weights), 4)
