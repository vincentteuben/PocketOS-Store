import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from tools.chronicles import collect, write_reader, Chapter, NOTICE


class ChroniclesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.git("init", "-b", "main")
        self.git("config", "user.name", "Chronicles test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("commit", "--allow-empty", "-m", "Initial")

    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args],
                                       stderr=subprocess.DEVNULL).decode().strip()

    def journal(self, app, title, body="A story.", append=False):
        path = self.root / "apps" / app / "JOURNAL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        text = f"# {title}\n\n{NOTICE}\n\n{body}\n"
        if append:
            text = path.read_text(encoding="utf-8") + f"\n# {title}\n\n{body}\n"
        path.write_text(text, encoding="utf-8")
        self.git("add", str(path))

    def commit(self, title):
        self.git("commit", "-m", title)
        return self.git("rev-parse", "HEAD")

    def test_empty_and_example_ignored(self):
        fixture = self.root / "examples" / "sample"
        fixture.mkdir(parents=True)
        (fixture / "JOURNAL.md").write_text(f"# Example\n\n{NOTICE}\n\nNever canon.\n")
        self.git("add", ".")
        self.commit("Example")
        head, chapters = collect(self.root, "HEAD")
        self.assertEqual(chapters, [])
        out = self.root / "reader"
        write_reader(out, head, chapters)
        self.assertIn("No accepted chapters", (out / "index.html").read_text())

    def test_first_parent_order_and_updates(self):
        self.journal("zzz", "First")
        first = self.commit("Accept zzz")
        self.git("checkout", "-b", "draft-app")
        self.journal("aaa", "Draft title")
        self.commit("Draft")
        self.journal("aaa", "Second")
        self.commit("Final candidate")
        self.git("checkout", "main")
        self.git("merge", "--no-ff", "draft-app", "-m", "Accept aaa")
        second = self.git("rev-parse", "HEAD")
        self.journal("zzz", "Third", append=True)
        third = self.commit("Accept zzz update")
        head, chapters = collect(self.root, "main")
        self.assertEqual(head, third)
        self.assertEqual([x.title for x in chapters], ["First", "Second", "Third"])
        self.assertEqual([x.commit for x in chapters], [first, second, third])
        self.assertEqual([x.ordinal for x in chapters], [1, 1, 2])
        out = self.root / "reader"
        write_reader(out, head, chapters)
        index = json.loads((out / "index.json").read_text())
        self.assertEqual([x["page"] for x in index["chapters"]],
                         ["zzz-1.html", "aaa-1.html", "zzz-2.html"])
        middle = (out / "aaa-1.html").read_text()
        self.assertIn('rel="prev" href="zzz-1.html"', middle)
        self.assertIn('rel="next" href="zzz-2.html"', middle)
        with self.assertRaises(FileExistsError):
            write_reader(out, head, chapters)

    def test_unmerged_and_same_commit_ties(self):
        self.journal("zzz", "Z")
        self.journal("aaa", "A")
        shared = self.commit("Simultaneous acceptance")
        self.git("checkout", "-b", "unmerged")
        self.journal("bbb", "Not accepted")
        self.commit("Unmerged")
        _, chapters = collect(self.root, "main")
        self.assertEqual([x.title for x in chapters], ["A", "Z"])
        self.assertEqual([x.commit for x in chapters], [shared, shared])

    def test_shallow_history_rejected(self):
        self.journal("aaa", "First")
        self.commit("Accept")
        shallow = self.root / "shallow"
        subprocess.check_call(["git", "clone", "--depth=1", self.root.as_uri(), str(shallow)],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        with self.assertRaisesRegex(ValueError, "Complete Git history required"):
            collect(shallow, "HEAD")

    def test_removed_app_not_resurrected(self):
        self.journal("aaa", "Removed")
        self.commit("Accept")
        self.journal("bbb", "Retained")
        self.commit("Accept second")
        self.git("rm", "apps/aaa/JOURNAL.md")
        self.commit("Remove")
        self.assertEqual([c.title for c in collect(self.root, "HEAD")[1]], ["Retained"])
        self.journal("aaa", "New beginning")
        self.commit("Re-add")
        self.assertEqual([c.title for c in collect(self.root, "HEAD")[1]],
                         ["Retained", "New beginning"])

    def test_rewrite_rejected(self):
        self.journal("aaa", "Original")
        self.commit("Accept")
        self.journal("aaa", "Rewritten")
        self.commit("Rewrite")
        with self.assertRaisesRegex(ValueError, "accepted chapter rewritten"):
            collect(self.root, "HEAD")

    def test_append_to_previous_prose_rejected(self):
        self.journal("aaa", "Original")
        self.commit("Accept")
        path = self.root / "apps/aaa/JOURNAL.md"
        with path.open("a") as f:
            f.write("Changed the prior ending.\n")
        self.git("add", str(path))
        self.commit("Append without new chapter")
        with self.assertRaisesRegex(ValueError, "accepted chapter rewritten"):
            collect(self.root, "HEAD")

    def test_reader_escapes_all_contributed_text(self):
        out = self.root / "reader"
        write_reader(out, "0" * 40, [Chapter("aaa", 1, '<img src=x onerror=alert(1)>',
                     '<script>alert(1)</script> & hello', "0" * 40)])
        result = (out / "aaa-1.html").read_text()
        self.assertIn("&lt;script&gt;", result)
        self.assertIn("&lt;img", result)
        self.assertNotIn("<script>", result)
        self.assertNotIn("<img", result)
        self.assertIn("default-src", result)


if __name__ == "__main__":
    unittest.main()
