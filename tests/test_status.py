import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from minigit.repository import init_repository
from minigit.index import add_file, remove_file, load_index
from minigit.status import compute_status, show_status


class TestStatus(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        with redirect_stdout(io.StringIO()):
            init_repository(self.root)
        (self.root / ".minigit" / "commits").mkdir(exist_ok=True)
        self.commit_counter = 0

    def tearDown(self):
        self.tmp.cleanup()

    def write_file(self, path, content):
        full = self.root / path
        full.parent.mkdir(parents=True, exist_ok=True)
        full.write_text(content)

    def add(self, path):
        with redirect_stdout(io.StringIO()):
            add_file(self.root, self.root / path)

    def remove(self, path):
        with redirect_stdout(io.StringIO()):
            remove_file(self.root, self.root / path)

    def commit(self):
        self.commit_counter += 1
        h = "commit" + str(self.commit_counter)
        data = {"parent": None, "message": "test", "timestamp": 0,
                "files": load_index(self.root)}
        (self.root / ".minigit" / "commits" / h).write_text(json.dumps(data))
        (self.root / ".minigit" / "refs" / "heads" / "main").write_text(h)

    def test_repo_nou_gol(self):
        s = compute_status(self.root)
        self.assertFalse(s["has_commits"])
        self.assertEqual(s["untracked"], [])
        self.assertEqual(s["staged"]["new"], [])

    def test_fisier_neurmarit(self):
        self.write_file("a.txt", "salut")
        s = compute_status(self.root)
        self.assertEqual(s["untracked"], ["a.txt"])

    def test_fisier_adaugat_in_index(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        s = compute_status(self.root)
        self.assertEqual(s["staged"]["new"], ["a.txt"])
        self.assertEqual(s["untracked"], [])
        self.assertEqual(s["unstaged"]["modified"], [])

    def test_modificat_dupa_add(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.write_file("a.txt", "altceva")
        s = compute_status(self.root)
        self.assertEqual(s["staged"]["new"], ["a.txt"])
        self.assertEqual(s["unstaged"]["modified"], ["a.txt"])

    def test_sters_de_pe_disc(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        (self.root / "a.txt").unlink()
        s = compute_status(self.root)
        self.assertEqual(s["unstaged"]["deleted"], ["a.txt"])
        self.assertEqual(s["untracked"], [])

    def test_stergere_inregistrata_cu_rm(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        (self.root / "a.txt").unlink()
        self.remove("a.txt")
        s = compute_status(self.root)
        self.assertEqual(s["staged"]["deleted"], ["a.txt"])
        self.assertEqual(s["unstaged"]["deleted"], [])
        self.assertEqual(s["untracked"], [])

    def test_dupa_commit_totul_curat(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        s = compute_status(self.root)
        self.assertTrue(s["has_commits"])
        self.assertEqual(s["staged"], {"new": [], "modified": [], "deleted": []})
        self.assertEqual(s["unstaged"], {"modified": [], "deleted": []})
        self.assertEqual(s["untracked"], [])
        buf = io.StringIO()
        with redirect_stdout(buf):
            show_status(self.root)
        self.assertIn("nothing to commit, working tree clean", buf.getvalue())

    def test_modificat_dupa_commit(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        self.write_file("a.txt", "modificat")
        s = compute_status(self.root)
        self.assertEqual(s["unstaged"]["modified"], ["a.txt"])
        self.assertEqual(s["staged"]["modified"], [])

    def test_modificat_si_adaugat_dupa_commit(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        self.write_file("a.txt", "modificat")
        self.add("a.txt")
        s = compute_status(self.root)
        self.assertEqual(s["staged"]["modified"], ["a.txt"])
        self.assertEqual(s["unstaged"]["modified"], [])

    def test_subdirector(self):
        self.write_file("src/a.py", "print(1)")
        s = compute_status(self.root)
        self.assertEqual(s["untracked"], ["src/a.py"])

    def test_minigit_nu_apare(self):
        s = compute_status(self.root)
        for p in s["untracked"]:
            self.assertFalse(p.startswith(".minigit"))


if __name__ == "__main__":
    unittest.main()
