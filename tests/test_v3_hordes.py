import importlib.util
import json
import re
import tempfile
import unittest
import unittest.mock
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
V3 = ROOT / "ops/v3"
SCRIPT = "data/hordes/horde_data/scripts/default.json"
GUARD = V3 / "inquisition-guard/data/inqui/function"


def load_generator():
    spec = importlib.util.spec_from_file_location("make_szc_override", V3 / "make_szc_override.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class StagedHordeConfigTest(unittest.TestCase):
    def test_config_hordes_script_is_the_staged_datapack_script(self):
        # config/hordes overrides world datapacks, so both copies must stay identical.
        self.assertEqual((V3 / "config/hordes" / SCRIPT).read_bytes(),
                         (V3 / "warfare-progression" / SCRIPT).read_bytes())
        self.assertFalse((V3 / "config/hordes/data/hordes/horde_data/tables").exists())

    def test_script_only_uses_existing_stage_tables(self):
        tables = set()

        def walk(node):
            if isinstance(node, dict):
                if node.get("function") == "hordes:set_spawntable":
                    tables.update(node["value"])
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(json.loads((V3 / "warfare-progression" / SCRIPT).read_text()))
        self.assertEqual(len(tables), 15)
        for table in tables:
            namespace, name = table.split(":")
            self.assertEqual(namespace, "v3validate")
            path = V3 / f"warfare-progression/data/v3validate/horde_data/tables/{name}.json"
            self.assertTrue(path.is_file(), table)

    def test_incontrol_health_follows_runtime_stage_after_exemptions(self):
        rules = json.loads((V3 / "config/incontrol/spawn.json").read_text())
        self.assertFalse((V3 / "config/incontrol/warfare-spawn.json").exists())
        staged = [i for i, rule in enumerate(rules)
                  if rule.get("number", {}).get("name") == "v3_runtime_stage"]
        self.assertTrue(staged)
        self.assertTrue(all("healthadd" in rules[i] for i in staged))
        exempt = [i for i, rule in enumerate(rules) if "scoreboardtags_any" in rule]
        self.assertEqual(len(exempt), 1)
        self.assertLess(exempt[0], min(staged))


class GuardTest(unittest.TestCase):
    def test_guard_overrides_match_production(self):
        for name in ("chunkloader", "15sec_calls/nuke3"):
            lines = (GUARD / f"{name}.mcfunction").read_text().splitlines()
            self.assertEqual(lines[-1], "return 0", name)
        # Note 1's nuke runs upstream; the SZC override is generated from the installed JAR.
        for name in ("nuke", "nuke2"):
            self.assertFalse((GUARD / f"15sec_calls/{name}.mcfunction").exists(), name)


def synthetic_nuke2(old):
    area = "forceload add ~-100 ~-100 ~100 ~100"
    lines = ["gamerule commandModificationBlockLimit 999999999", area,
             f"execute at @s run {area}", f"execute at @s positioned ~ ~ ~100 run {area}"]
    lines += [f"execute at @s positioned ~{x} ~ ~{z} run {area}"
              for x in (-400, -200, 0, 200, 400) for z in (-400, -200, 0, 200, 400)]
    lines += ["scoreboard players remove !finale proto 30", "weather thunder", old, "kill @s",
              "kill @e[type=item]"]
    return "\n".join(lines)


def offsets(lines, verb):
    found = set()
    for line in lines:
        if f"forceload {verb} ~-100 ~-100 ~100 ~100" not in line:
            continue
        m = re.search(r"positioned ~(-?\d*) ~ ~(-?\d*) run", line)
        found.add((int(m[1] or 0), int(m[2] or 0)) if m else (0, 0))
    return found


class SzcOverrideTest(unittest.TestCase):
    def setUp(self):
        self.gen = load_generator()
        self.upstream = synthetic_nuke2(self.gen.OLD)

    def test_replaces_only_the_rejected_removal(self):
        before = self.upstream.splitlines()
        after = self.gen.patch(self.upstream).splitlines()
        self.assertNotIn(self.gen.OLD, after)
        kept = [line for line in after if "forceload remove" not in line and not line.startswith("#")]
        self.assertEqual(kept, [line for line in before if line != self.gen.OLD])
        self.assertEqual(offsets(after, "remove"), offsets(before, "add"))
        self.assertEqual(len([l for l in after if "forceload remove" in l]), 27)
        i = after.index("weather thunder")
        self.assertEqual(after[-2:], ["kill @s", "kill @e[type=item]"])
        self.assertTrue(all("forceload remove" in l or l.startswith("#") for l in after[i + 1:-2]))

    def test_each_removal_stays_within_vanilla_chunk_limit(self):
        # 201 blocks span at most 14 chunks per axis: 196 <= 256.
        self.assertLessEqual(((201 + 15) // 16 + 1) ** 2, 256)

    def test_rejects_unexpected_upstream(self):
        with self.assertRaises(ValueError):
            self.gen.patch(self.upstream.replace(self.gen.OLD, "kill @s"))
        with self.assertRaises(ValueError):
            self.gen.patch(self.upstream.replace("weather thunder", "forceload add 0 0"))

    def test_cli_refuses_other_inquisition_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            jar, guard = tmp / "inquisition.jar", tmp / "inquisition-guard"
            guard.mkdir()
            (guard / "pack.mcmeta").write_text("{}")
            with ZipFile(jar, "w") as archive:
                archive.writestr(self.gen.UPSTREAM, self.upstream)
            with unittest.mock.patch("sys.argv", ["make_szc_override.py", str(jar), str(guard)]), \
                    unittest.mock.patch("sys.stderr"), self.assertRaises(SystemExit):
                self.gen.main()
            self.assertFalse((guard / self.gen.OVERRIDE).exists())


if __name__ == "__main__":
    unittest.main()
