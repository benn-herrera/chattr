"""a0lite/install.py, run as shipped, against a throwaway a0lite home."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INSTALLER = ROOT / "a0lite" / "install.py"
SOURCE = ROOT / "a0lite" / "chattr"


def file_set(root):
    return {p.relative_to(root) for p in root.rglob("*")
            if p.is_file() and "__pycache__" not in p.relative_to(root).parts}


def all_files(root):
    return {p.relative_to(root) for p in root.rglob("*") if p.is_file()}


def tree(root):
    return {p.relative_to(root): p.read_text(encoding="utf-8") for p in root.rglob("*") if p.is_file()}


class A0liteInstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.a0home = Path(tmp.name)
        self.plugins = self.a0home / "config" / ".a0lite" / "plugins"

    def run_command(self, argv, cwd=None, timeout=30):
        try:
            result = subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=True,
                                    text=True, encoding="utf-8", timeout=timeout)
        except subprocess.TimeoutExpired as exc:
            self.fail(f"{argv} still running after {timeout}s: {exc.stdout!r} {exc.stderr!r}")
        self.assertEqual(result.returncode, 0, f"{argv}: {result.stderr}")
        return result

    def install(self, *args):
        return self.run_command([sys.executable, str(INSTALLER), "--a0home", str(self.a0home), *args])

    def git(self, *args):
        return self.run_command(["git", *args], cwd=ROOT).stdout

    def add_stale(self):
        stale = self.plugins / "chattr" / "stale" / "x"
        stale.parent.mkdir(parents=True)
        stale.write_text("stale", encoding="utf-8")

    def add_pycache_probe(self):
        pycache = SOURCE / "extensions" / "__pycache__"
        created = not pycache.exists()
        pycache.mkdir(exist_ok=True)
        probe = pycache / f"install-probe-{os.getpid()}.txt"
        probe.write_text("probe", encoding="utf-8")

        def cleanup():
            probe.unlink(missing_ok=True)
            if created and not any(pycache.iterdir()):
                pycache.rmdir()

        self.addCleanup(cleanup)

    def test_install_replaces_folder_without_caches(self):
        self.add_stale()
        self.add_pycache_probe()

        self.install()

        installed = self.plugins / "chattr" / "chattr"
        self.assertFalse((self.plugins / "chattr" / "stale").exists())
        self.assertEqual(all_files(installed), file_set(SOURCE))
        source_meta = json.loads((SOURCE / "plugin.json").read_text(encoding="utf-8"))
        copied_meta = json.loads((installed / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual({k: v for k, v in copied_meta.items() if k != "version"},
                         {k: v for k, v in source_meta.items() if k != "version"})
        expected = self.git("rev-parse", "--short", "HEAD").strip()
        if self.git("status", "--porcelain", "a0lite/chattr").strip():
            expected += "-dirty"
        self.assertEqual(copied_meta.get("version"), expected)

    def test_uninstall_removes_only_the_plugin_folder(self):
        self.install()
        mcp_meta = self.plugins / "malaga82" / "a0_mcp_plugin" / "plugin.json"
        mcp_meta.parent.mkdir(parents=True)
        mcp_meta.write_text('{"name": "malaga82/a0_mcp_plugin"}', encoding="utf-8")

        self.install("--uninstall")

        self.assertFalse((self.plugins / "chattr").exists())
        self.assertEqual(mcp_meta.read_text(encoding="utf-8"), '{"name": "malaga82/a0_mcp_plugin"}')

    def test_dry_run_changes_nothing(self):
        self.add_stale()
        before = tree(self.a0home)

        result = self.install("--dry-run")

        self.assertEqual(tree(self.a0home), before)
        self.assertIn(str(Path("plugins", "chattr", "chattr")), result.stdout)


if __name__ == "__main__":
    unittest.main()
