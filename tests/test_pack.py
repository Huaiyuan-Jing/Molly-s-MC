import json
import subprocess
import sys
import tempfile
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
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "spore-industrial-survival-2.1.3-prism.mrpack"
            for _ in range(2):
                result = self.run_pack("2.1.3", "--output-dir", folder)
                self.assertEqual(result.returncode, 0, result.stderr)
                data = path.read_bytes()
                if _ == 0:
                    first = data
            self.assertEqual(first, data)
            with ZipFile(path) as archive:
                index = json.loads(archive.read("modrinth.index.json"))
            self.assertEqual(index["versionId"], "2.1.3")

    def test_unknown_versions_and_unsupported_variant_are_rejected(self):
        for args in (("../2.1.2",), ("2.1.3-bridging",), ("2.1.2", "--variant", "manual")):
            with self.subTest(args=args):
                result = self.run_pack(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn("invalid choice", result.stderr)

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
