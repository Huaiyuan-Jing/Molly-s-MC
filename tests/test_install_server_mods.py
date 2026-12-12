from hashlib import sha256
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.pack import load_version


class ServerInstallerTests(unittest.TestCase):
    def test_312_removes_only_unified(self):
        from tools import install_server_mods as installer

        self.assertEqual(installer.DEFAULT_VERSION, "3.1.2")
        previous = load_version("3.1.1")["mods"]
        current = load_version(installer.DEFAULT_VERSION)
        self.assertEqual(current["mods"], [
            row for row in previous if row["name"] != "tacz_unified_compat-0.1.0-beta.1.jar"
        ])
        self.assertEqual(len(installer.server_mods(current)), 50)

    def test_311_server_delta(self):
        from tools import install_server_mods as installer

        old = installer.server_mods(load_version("3.1.0"))
        new = installer.server_mods(load_version("3.1.1"))
        self.assertEqual(len(old), 50)
        self.assertEqual(len(new), 51)
        self.assertEqual(
            [row["name"] for row in new if row not in old],
            ["JadeAddons-1.21.1-NeoForge-6.1.2.jar"],
        )

    def test_bridging_does_not_change_server_mods(self):
        from tools.install_server_mods import server_mods

        stable = server_mods(load_version("2.1.2"))
        self.assertEqual(len(stable), 33)
        self.assertEqual(server_mods(load_version("2.1.3")), stable)
        self.assertNotIn("zergatul.freecam-2.3.2-neoforge-1.21.jar", [row["name"] for row in stable])

    def test_214_server_adds_unified_and_lithium_without_sodium(self):
        from tools.install_server_mods import server_mods

        old = {row["name"]: row for row in server_mods(load_version("2.1.2"))}
        new = {row["name"]: row for row in server_mods(load_version("2.1.4"))}
        self.assertEqual({name: new[name] for name in old}, old)
        self.assertEqual(new.keys() - old.keys(), {
            "tacz_unified_compat-0.1.0-beta.1.jar", "lithium-neoforge-0.15.4+mc1.21.1.jar",
        })

    def test_downloads_only_server_mods_and_is_safe_to_repeat(self):
        from tools import install_server_mods as installer

        lock = {"mods": [self.row("server.jar", b"server", "server"),
                         self.row("common.jar", b"common", "both"),
                         self.row("client.jar", b"client", "client")]}
        with tempfile.TemporaryDirectory() as folder:
            data = Path(folder)
            with patch.object(installer, "urlopen", side_effect=[BytesIO(b"server"), BytesIO(b"common")]):
                installer.install_mods(lock, data)
            mods = data / "mods"
            self.assertEqual({p.name: p.read_bytes() for p in mods.iterdir()},
                             {"server.jar": b"server", "common.jar": b"common"})
            with patch.object(installer, "urlopen", side_effect=AssertionError("unexpected redownload")):
                installer.install_mods(lock, data)

    def test_download_identifies_client_to_upstream(self):
        from urllib.error import HTTPError

        from tools import install_server_mods as installer

        def upstream(request, *, timeout):
            if isinstance(request, str) or not request.get_header("User-agent", "").startswith("MollysMC/"):
                raise HTTPError("https://maven.ftb.dev/test.jar", 403, "Forbidden", {}, None)
            return BytesIO(b"locked")

        lock = {"mods": [self.row("test.jar", b"locked", "both")]}
        with tempfile.TemporaryDirectory() as folder, patch.object(installer, "urlopen", side_effect=upstream):
            data = Path(folder)
            installer.install_mods(lock, data)
            self.assertEqual((data / "mods/test.jar").read_bytes(), b"locked")

    def test_bad_size_or_hash_keeps_batch_out_of_mods(self):
        from tools import install_server_mods as installer

        lock = {"mods": [self.row("good.jar", b"good", "both"),
                         self.row("bad.jar", b"real", "both")]}
        for payload in (b"bad", b"fake", b"larger"):
            with self.subTest(payload=payload), tempfile.TemporaryDirectory() as folder:
                data = Path(folder)
                with patch.object(installer, "urlopen", side_effect=[BytesIO(b"good"), BytesIO(payload)]):
                    with self.assertRaisesRegex(ValueError, r"bad\.jar"):
                        installer.install_mods(lock, data)
                self.assertFalse(list((data / "mods").glob("*.jar")))

    def test_existing_mismatched_files_and_symlinks_are_not_replaced(self):
        from tools import install_server_mods as installer

        lock = {"mods": [self.row("existing.jar", b"locked", "both")]}
        for symlink in (False, True):
            with self.subTest(symlink=symlink), tempfile.TemporaryDirectory() as folder:
                data = Path(folder)
                mods = data / "mods"
                mods.mkdir()
                target = mods / "existing.jar"
                if symlink:
                    other = data / "outside.jar"
                    other.write_bytes(b"locked")
                    target.symlink_to(other)
                else:
                    target.write_bytes(b"forged")
                with patch.object(installer, "urlopen", side_effect=AssertionError("unexpected download")):
                    with self.assertRaisesRegex(ValueError, r"existing\.jar"):
                        installer.install_mods(lock, data)
                self.assertEqual(target.is_symlink(), symlink)
                self.assertEqual(target.read_bytes(), b"locked" if symlink else b"forged")

    @staticmethod
    def row(name, payload, side):
        return {"name": name, "side": side, "size": len(payload),
                "url": f"https://cdn.modrinth.com/{name}",
                "hashes": {"sha256": sha256(payload).hexdigest()}}
