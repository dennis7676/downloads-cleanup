import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins/downloads-cleanup/scripts"))
import main
import settings


class CleanupTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        env = patch.dict(os.environ, {"HOME": str(self.root)}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        self.cfg = settings.load(str(self.root))
        self.folder = self.root / "Documents"
        self.folder.mkdir()
        self.file = self.root / "-report.png"
        self.file.write_text("sample")
        self.dest = self.folder / self.file.name

    def test_preview_move(self):
        self.assertEqual(list(main.plan(self.cfg)), [(self.file, self.dest, "name")])
        with self.assertRaises(ValueError):
            main.move(self.cfg, self.file.name, "Pictures")
        self.assertTrue(self.file.exists())
        main.move(self.cfg, self.file.name, "Documents")
        self.assertFalse(self.file.exists())
        self.assertEqual(self.dest.read_text(), "sample")

    def test_collision(self):
        self.dest.write_text("other")
        self.assertEqual(list(main.plan(self.cfg))[0][2], "conflict")
        with self.assertRaises(ValueError):
            main.move(self.cfg, self.file.name, "Documents")
        self.dest.write_text("sample")
        self.assertEqual(list(main.plan(self.cfg))[0][2], "duplicate")

    def test_exclusions(self):
        (self.root / ".hidden").touch()
        (self.root / "link").symlink_to(self.file)
        (self.root / "Pictures").symlink_to(self.folder)
        (self.root / "sky.jpg").touch()
        (self.root / "tiny.txt").touch()
        (self.folder / "nested.pdf").touch()
        self.assertEqual([r for _, _, r in main.plan(self.cfg)], ["name", "missing folder", "review only"])

    def test_resolution(self):
        with self.assertRaises(FileNotFoundError):
            settings.setup()
        settings.setup(str(self.root))
        path = settings.config_path()
        original = path.read_bytes()
        settings.setup(str(self.folder))
        self.assertEqual(original, path.read_bytes())
        self.assertEqual(settings.load()["directory"], str(self.root))
        os.environ["DOWNLOADS_CLEANUP_DIRECTORY"] = str(self.folder)
        self.assertEqual(settings.load()["directory"], str(self.folder))
        self.assertEqual(settings.load(str(self.root))["directory"], str(self.root))

    def test_upgrade(self):
        settings.setup(str(self.root))
        path = settings.config_path()
        cfg = json.loads(path.read_bytes())
        cfg["folders"] = {"documents": "Notes"}
        cfg["custom"] = False
        path.write_text(json.dumps(cfg))
        saved = path.read_bytes()
        self.assertEqual(settings.load()["folders"]["documents"], "Notes")
        self.assertEqual(settings.load()["folders"]["media"], "Pictures")
        self.assertFalse(settings.load()["custom"])
        self.assertEqual(path.read_bytes(), saved)
