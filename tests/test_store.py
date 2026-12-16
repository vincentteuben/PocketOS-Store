import json
from pathlib import Path
import shutil
import tempfile
import unittest

from tools import store

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.app = self.root / "lab-tap-grid"
        shutil.copytree(store.ROOT / "examples" / "lab-tap-grid", self.app)

    def test_build_real_runner_and_license(self):
        template = store.load_template()
        output = self.root / "out"
        info = store.build_app(self.app, output, template)
        html = (output / info["preview"]).read_bytes()
        self.assertEqual(info["sha256"], store.digest(html))
        before, body = template.split(store.BEGIN)
        _, after = body.split(store.END)
        self.assertIn(before + store.BEGIN, html)
        self.assertIn(b"MIT License", html)
        self.assertIn(b"RAITH runtime license", html)
        self.assertTrue(html.endswith(store.END + after))
        self.assertIn(b"const app =", html)
        journal = (output / info["journal"]).read_bytes()
        self.assertEqual(journal, (self.app / "JOURNAL.md").read_bytes())
        self.assertEqual(info["journal_sha256"], store.digest(journal))
        metadata = json.loads((output / info["id"] / "preview.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata["build_status"], "assembled-syntax-checked")
        self.assertEqual(metadata["runtime_execution"], "not-run")
        self.assertEqual(metadata["sha256"], info["sha256"])
        self.assertTrue((output / info["id"] / "README.txt").is_file())
        self.assertTrue((output / info["id"] / "RAITH-LICENSE").is_file())
        self.assertTrue((output / info["id"] / "LICENSE").is_file())

    def test_reject_id_mismatch(self):
        path = self.app / "app.json"
        m = json.loads(path.read_text())
        m["id"] = "../unsafe"
        path.write_text(json.dumps(m))
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_script_boundary(self):
        (self.app / "app.js").write_text("</ScRiPt><script>alert(1)</script>")
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_extra_files(self):
        (self.app / "secret.txt").write_text("extra")
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_missing_journal(self):
        (self.app / "JOURNAL.md").unlink()
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_journal_without_notice(self):
        (self.app / "JOURNAL.md").write_text("# Chapter\nReal result: green\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_active_journal_markup(self):
        (self.app / "JOURNAL.md").write_text("# Chapter\n" + store.JOURNAL_NOTICE + "\n<img src=x>\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_reject_oversized_journal(self):
        (self.app / "JOURNAL.md").write_text("# Chapter\n" + store.JOURNAL_NOTICE + "\n" + "x" * store.JOURNAL_MAX_BYTES, encoding="utf-8")
        with self.assertRaises(ValueError):
            store.read_app(self.app)

    def test_catalogue(self):
        data = store.build_catalog(self.root / "catalogue")
        ids = [app["id"] for app in data["apps"]]
        self.assertEqual(ids, sorted(set(ids)))
        self.assertNotIn("lab-tap-grid", ids)

if __name__ == "__main__":
    unittest.main()
