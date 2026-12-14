import os
import sys
import json
import io
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import common
import cmd_status


class TestStatus(unittest.TestCase):

    def setUp(self):
        self.old_cwd = os.getcwd()
        self.tmp = tempfile.TemporaryDirectory()
        os.chdir(self.tmp.name)
        os.makedirs(".minigit/commits")
        os.makedirs(".minigit/refs/heads")
        with open(".minigit/HEAD", "w") as f:
            f.write("ref: refs/heads/main")
        with open(".minigit/index", "w") as f:
            f.write("{}")
        open(".minigit/refs/heads/main", "w").close()
        self.commit_counter = 0

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.tmp.cleanup()

    def write_file(self, path, content):
        d = os.path.dirname(path)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(path, "w") as f:
            f.write(content)

    def add(self, path):
        index = common.read_index()
        with open(path, "rb") as f:
            index[path] = common.hash_content(f.read())
        with open(".minigit/index", "w") as f:
            json.dump(index, f)

    def remove_from_index(self, path):
        index = common.read_index()
        del index[path]
        with open(".minigit/index", "w") as f:
            json.dump(index, f)

    def commit(self):
        self.commit_counter += 1
        h = "commit" + str(self.commit_counter)
        data = {"parent": None, "message": "test", "timestamp": 0,
                "files": common.read_index()}
        with open(".minigit/commits/" + h, "w") as f:
            json.dump(data, f)
        with open(".minigit/refs/heads/main", "w") as f:
            f.write(h)

    def test_repo_nou_gol(self):
        s = cmd_status.compute_status()
        self.assertFalse(s["has_commits"])
        self.assertEqual(s["untracked"], [])
        self.assertEqual(s["staged"]["new"], [])

    def test_fisier_neurmarit(self):
        self.write_file("a.txt", "salut")
        s = cmd_status.compute_status()
        self.assertEqual(s["untracked"], ["a.txt"])

    def test_fisier_adaugat_in_index(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        s = cmd_status.compute_status()
        self.assertEqual(s["staged"]["new"], ["a.txt"])
        self.assertEqual(s["untracked"], [])
        self.assertEqual(s["unstaged"]["modified"], [])

    def test_modificat_dupa_add(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.write_file("a.txt", "altceva")
        s = cmd_status.compute_status()
        self.assertEqual(s["staged"]["new"], ["a.txt"])
        self.assertEqual(s["unstaged"]["modified"], ["a.txt"])

    def test_sters_de_pe_disc(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        os.remove("a.txt")
        s = cmd_status.compute_status()
        self.assertEqual(s["unstaged"]["deleted"], ["a.txt"])
        self.assertEqual(s["untracked"], [])

    def test_stergere_inregistrata_cu_add(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        os.remove("a.txt")
        self.remove_from_index("a.txt")
        s = cmd_status.compute_status()
        self.assertEqual(s["staged"]["deleted"], ["a.txt"])
        self.assertEqual(s["unstaged"]["deleted"], [])
        self.assertEqual(s["untracked"], [])

    def test_dupa_commit_totul_curat(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        s = cmd_status.compute_status()
        self.assertTrue(s["has_commits"])
        self.assertEqual(s["staged"], {"new": [], "modified": [], "deleted": []})
        self.assertEqual(s["unstaged"], {"modified": [], "deleted": []})
        self.assertEqual(s["untracked"], [])
        buf = io.StringIO()
        with redirect_stdout(buf):
            cmd_status.cmd_status()
        self.assertIn("nothing to commit, working tree clean", buf.getvalue())

    def test_modificat_dupa_commit(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        self.write_file("a.txt", "modificat")
        s = cmd_status.compute_status()
        self.assertEqual(s["unstaged"]["modified"], ["a.txt"])
        self.assertEqual(s["staged"]["modified"], [])

    def test_modificat_si_adaugat_dupa_commit(self):
        self.write_file("a.txt", "salut")
        self.add("a.txt")
        self.commit()
        self.write_file("a.txt", "modificat")
        self.add("a.txt")
        s = cmd_status.compute_status()
        self.assertEqual(s["staged"]["modified"], ["a.txt"])
        self.assertEqual(s["unstaged"]["modified"], [])

    def test_subdirector(self):
        self.write_file("src/a.py", "print(1)")
        s = cmd_status.compute_status()
        self.assertEqual(s["untracked"], ["src/a.py"])

    def test_minigit_nu_apare(self):
        s = cmd_status.compute_status()
        for p in s["untracked"]:
            self.assertFalse(p.startswith(".minigit"))


if __name__ == "__main__":
    unittest.main()
