import json
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class PackTests(unittest.TestCase):
    def run_pack(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/pack.py"), *args],
            capture_output=True, text=True,
        )

    def test_v1_variants(self):
        with tempfile.TemporaryDirectory() as folder:
            for variant, version, count in (
                ("prism", "1.0.0-prism", 27), ("manual", "1.0.0", 25)
            ):
                with self.subTest(variant=variant):
                    result = self.run_pack("1.0.0", "--variant", variant, "--output-dir", folder)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    path = Path(folder) / f"spore-industrial-survival-1.0.0-{variant}.mrpack"
                    with ZipFile(path) as archive:
                        self.assertEqual(archive.namelist(), ["modrinth.index.json"])
                        index = json.loads(archive.read("modrinth.index.json"))
                    self.assertEqual(index["versionId"], version)
                    self.assertEqual(len(index["files"]), count)
                    self.assertEqual(index["dependencies"], {"minecraft": "1.21.1", "neoforge": "21.1.267"})

    def test_repeat_build_is_byte_identical(self):
        for version in ("2.1.3", "2.1.4"):
            with self.subTest(version=version), tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / f"spore-industrial-survival-{version}-prism.mrpack"
                result = self.run_pack(version, "--output-dir", folder)
                self.assertEqual(result.returncode, 0, result.stderr)
                first = path.read_bytes()
                result = self.run_pack(version, "--output-dir", folder)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(first, path.read_bytes())
                with ZipFile(path) as archive:
                    index = json.loads(archive.read("modrinth.index.json"))
                self.assertEqual(index["versionId"], version)

    def test_unknown_versions_and_unsupported_variant_are_rejected(self):
        for args in (("../2.1.2",), ("2.1.3-bridging",), ("2.1.2", "--variant", "manual")):
            with self.subTest(args=args):
                result = self.run_pack(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("invalid choice", result.stderr)

    def test_v3_prism_archive_uses_apocalypse_warfare_name(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_pack("3.0.0", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            path = Path(folder) / "apocalypse-warfare-3.0.0-prism.mrpack"
            self.assertTrue(path.is_file(), result.stdout)
            with ZipFile(path) as archive:
                index = json.loads(archive.read("modrinth.index.json"))
            self.assertEqual(index["name"], "Molly's MC — Apocalypse Warfare")
            self.assertEqual(index["versionId"], "3.0.0")

    def test_v31_prism_pack_adds_botany_and_excludes_server_only_ranks(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_pack("3.1.0", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            path = Path(folder) / "apocalypse-warfare-3.1.0-prism.mrpack"
            self.assertTrue(path.is_file(), result.stdout)
            with ZipFile(path) as archive:
                index = json.loads(archive.read("modrinth.index.json"))
                names = set(archive.namelist())
        files = {row["path"]: row for row in index["files"]}
        self.assertEqual(index["versionId"], "3.1.0")
        self.assertEqual(index["name"], "Molly's MC — Apocalypse Warfare")
        self.assertEqual(len(files), 57)
        planned = {
            "mods/bookshelf-neoforge-1.21.1-21.1.81.jar",
            "mods/botanypots-neoforge-1.21.1-21.1.44.jar",
            "mods/botanytrees-neoforge-1.21.1-21.1.7.jar",
            "mods/prickle-neoforge-1.21.1-21.1.11.jar",
        }
        self.assertLessEqual(planned, files.keys())
        self.assertNotIn("mods/ftb-ranks-neoforge-2101.1.5.jar", files)
        for name in planned:
            self.assertEqual(files[name]["env"], {"client": "required", "server": "required"})
        self.assertEqual(names, {
            "modrinth.index.json",
            "overrides/config/tacz_unified_compat-common.toml",
            "server-overrides/config/lithium.properties",
            "server-overrides/config/elements_utilities/features.toml",
            "server-overrides/config/elements_utilities/settings.toml",
        })

    def test_v31_repeat_build_is_byte_identical(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "apocalypse-warfare-3.1.0-prism.mrpack"
            result = self.run_pack("3.1.0", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            first = path.read_bytes()
            result = self.run_pack("3.1.0", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(first, path.read_bytes())

    def test_v31_server_lock_adds_only_planned_jars(self):
        from tools.install_server_mods import server_mods
        from tools.pack import load_version

        old = {row["name"]: row for row in server_mods(load_version("3.0.0"))}
        new = {row["name"]: row for row in server_mods(load_version("3.1.0"))}
        self.assertEqual({name: new[name] for name in old}, old)
        self.assertEqual(new.keys() - old.keys(), {
            "bookshelf-neoforge-1.21.1-21.1.81.jar",
            "botanypots-neoforge-1.21.1-21.1.44.jar",
            "botanytrees-neoforge-1.21.1-21.1.7.jar",
            "prickle-neoforge-1.21.1-21.1.11.jar",
            "ftb-ranks-neoforge-2101.1.5.jar",
        })

    def test_214_prism_pack_preserves_client_mods_and_adds_only_planned_jars(self):
        from tools.pack import client_index, load_version

        with tempfile.TemporaryDirectory() as folder:
            result = self.run_pack("2.1.4", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            with ZipFile(Path(folder) / "spore-industrial-survival-2.1.4-prism.mrpack") as archive:
                index = json.loads(archive.read("modrinth.index.json"))
        baseline = client_index(load_version("2.1.3"), "prism")
        self.assertEqual(index["versionId"], "2.1.4")
        self.assertEqual(index["dependencies"], baseline["dependencies"])
        old = {row["path"]: row for row in baseline["files"]}
        new = {row["path"]: row for row in index["files"]}
        self.assertEqual({path: new[path] for path in old}, old)
        self.assertEqual({path: new[path]["env"] for path in new.keys() - old.keys()}, {
            "mods/tacz_unified_compat-0.1.0-beta.1.jar": {"client": "required", "server": "required"},
            "mods/lithium-neoforge-0.15.4+mc1.21.1.jar": {"client": "required", "server": "required"},
            "mods/sodium-neoforge-0.8.13+mc1.21.1.jar": {"client": "required", "server": "unsupported"},
        })

    def test_214_prism_pack_includes_unified_module_settings(self):
        with tempfile.TemporaryDirectory() as folder:
            result = self.run_pack("2.1.4", "--output-dir", folder)
            self.assertEqual(result.returncode, 0, result.stderr)
            with ZipFile(Path(folder) / "spore-industrial-survival-2.1.4-prism.mrpack") as archive:
                self.assertEqual(archive.namelist(), [
                    "modrinth.index.json", "overrides/config/tacz_unified_compat-common.toml",
                    "server-overrides/config/lithium.properties",
                ])
                config = tomllib.loads(archive.read(archive.namelist()[1]).decode())
                lithium = archive.read("server-overrides/config/lithium.properties").decode()
        self.assertEqual(config["modules"], {
            "create": True, "sophisticated_backpacks": False, "jade": True,
            "pillagers": False, "minecolonies": False, "mca": False,
            "recruits": False, "millenaire": False, "aero": False,
        })
        self.assertEqual(
            [line for line in lithium.splitlines() if line and not line.startswith("#")],
            ["mixin.chunk.entity_class_groups=false"],
        )

    def test_v311_qol_consolidation_inventory(self):
        from tools.pack import load_version

        lock = load_version("3.1.1")
        client = [row for row in lock["mods"] if row["side"] != "server"]
        server = [row for row in lock["mods"] if row["side"] in ("both", "server")]
        names = {row["name"] for row in lock["mods"]}

        self.assertEqual(len(client), 61)
        self.assertEqual(len(server), 51)
        self.assertNotIn("zergatul.freecam-2.3.2-neoforge-1.21.jar", names)
        for name in (
            "tweakerge-0.4.3+mc1.21.1.jar",
            "forgematica-0.4.3+mc1.21.1.jar",
            "bocchud-0.4.1+mc1.21.1.jar",
            "mafglib-0.4.3+mc1.21.1.jar",
            "JadeAddons-1.21.1-NeoForge-6.1.2.jar",
        ):
            self.assertIn(name, names)
        self.assertFalse(any("sources.jar" in row["name"] for row in lock["mods"]))
        self.assertEqual(
            next(row["side"] for row in lock["mods"] if row["name"] == "JadeAddons-1.21.1-NeoForge-6.1.2.jar"),
            "both",
        )

    def test_v311_default_config_consolidation(self):
        base = ROOT / "packs/3.1.1/overrides/config"
        tweakeroo = json.loads((base / "tweakeroo.json").read_text())
        litematica = json.loads((base / "litematica.json").read_text())
        bocchud = json.loads((base / "minihud.json").read_text())
        ipn = json.loads((base / "inventoryprofilesnext/inventoryprofiles.json").read_text())

        self.assertEqual(tweakeroo["TweakHotkeys"]["tweakFreeCamera"]["keys"], "F6")
        for name in (
            "tweakFreeCamera",
            "tweakHandRestock",
            "tweakToolSwitch",
            "tweakSwapAlmostBrokenTools",
            "tweakInventoryPreview",
            "tweakShulkerBoxDisplay",
        ):
            self.assertTrue(tweakeroo["TweakToggles"][name])
        self.assertEqual(litematica["Hotkeys"]["openGuiMainMenu"]["keys"], "L")
        self.assertNotEqual(litematica["Hotkeys"]["openGuiMainMenu"]["keys"], "M")
        self.assertFalse(bocchud["Generic"]["shulkerBoxPreview"])
        self.assertFalse(bocchud["Generic"]["inventoryPreviewEnabled"])
        self.assertFalse(ipn["ModSettings"]["enable_auto_refill"])
        self.assertFalse(ipn["AutoRefillSettings"]["refill_before_tool_break"])
        self.assertEqual(ipn["Hotkeys"]["scroll_to_chest"]["main"]["keys"], "")
        self.assertEqual(ipn["Hotkeys"]["scroll_to_inventory"]["main"]["keys"], "")

    def test_lock_rejects_unsafe_or_inconsistent_dependency_rows(self):
        from tools.pack import load_lock

        lock = json.loads((ROOT / "packs/2.1.2.lock.json").read_text())
        row = lock["mods"][0]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "invalid.json"
            for changes in (
                {"name": "../outside.jar"},
                {"url": "https://example.org/file.jar"},
                {"url": row["url"] + "?token=test"},
                {"hashes": {"sha256": "broken"}},
                {"size": -1},
                {"side": "unknown"},
                {"localPath": "/private/not-for-publication"},
            ):
                with self.subTest(changes=changes):
                    path.write_text(json.dumps({**lock, "mods": [{**row, **changes}]}))
                    with self.assertRaises(ValueError):
                        load_lock(path)
