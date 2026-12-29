import tempfile
from pathlib import Path

from core.repo import Repo, Error
from tests.cli import CLI


class CoreTests(CLI):
    def test_init(self):
        self.assertIn("already exists", self.git("init", code=1))
        self.assertEqual(self.git("log"), "===\ncommit " + self.repo.head +
                         "\nDate: Thu Jan 1 00:00:00 1970 +0000\ninitial commit\n\n")
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(Error):
                Repo(Path(tmp))
            self.assertEqual(self.repo.head, Repo(Path(tmp), create=True).head)

    def test_input(self):
        for args in [(), ("nope",), ("commit",), ("commit", "   "), ("commit", "empty"),
                     ("add", "absent"), ("rm", "absent"), ("checkout",),
                     ("checkout", "bad", "a"), ("checkout", "--", "a"),
                     ("checkout", "master"), ("rm-branch", "master"),
                     ("branch", "master"), ("reset", "xyz"), ("find", "missing")]:
            self.assertTrue(self.git(*args, code=1))

    def test_path_guard(self):
        before = self.image()
        for name in ["../bad", ".gitlet", "dir/file", "a:b", ".git", "NUL", "foo\\bar"]:
            self.assertEqual(self.git("add", name, code=1), "Invalid file name.\n")
        self.assertEqual(self.image(), before)

    def test_index_snapshot_binary_and_prefix(self):
        raw = b"\x00\xff\x01"
        self.put("a", raw)
        self.git("add", "a")
        self.put("a", "new")
        self.git("commit", "binary")
        first = self.repo.head
        self.assertIn("a (modified)", self.git("status"))
        self.save("a", "other", "other")
        self.git("checkout", first[:10], "--", "a")
        self.assertEqual((self.root / "a").read_bytes(), raw)
        self.git("checkout", "--", "a")
        self.assertEqual((self.root / "a").read_bytes(), b"other")
        self.git("reset", first)
        self.assertEqual(self.repo.head, first)
        self.assertEqual((self.root / "a").read_bytes(), raw)

    def test_tree_and_dedup(self):
        names = list("ezabpqg")
        for name in names:
            self.put(name, "shared")
            self.git("add", name)
        self.git("commit", "tree")
        r = self.repo
        self.assertEqual(len(list((r.meta / "blobs").iterdir())), 1)
        self.assertEqual(sorted(r.snapshot(r.head)), sorted(names))
        for name in names:
            self.assertEqual(r.blob(r.lookup(r.head, name)), b"shared")

    def test_remove_and_status(self):
        self.save("b", "old", "save")
        self.git("rm", "b")
        self.put("b", "restored")
        self.put("a", "A")
        self.git("add", "a")
        (self.root / "a").unlink()
        self.assertEqual(self.git("status"), "=== Branches ===\n*master\n\n"
                         "=== Staged Files ===\na\n\n=== Removed Files ===\nb\n\n"
                         "=== Modifications Not Staged For Commit ===\na (deleted)\n\n"
                         "=== Untracked Files ===\nb\n\n")
        self.git("rm", "a")
        self.git("add", "b")
        self.put("b", "old")
        self.git("add", "b")
        self.assertEqual(self.git("commit", "empty", code=1), "No changes added to the commit.\n")

    def test_find_global_and_branch(self):
        first = self.save("a", "one", "repeat")
        self.git("branch", "side")
        second = self.save("a", "two", "repeat")
        self.git("checkout", "side")
        self.assertEqual(self.repo.head, first)
        self.git("rm-branch", "master")
        self.assertNotIn(second, self.git("log"))
        self.assertIn(second, self.git("global-log"))
        self.assertEqual(set(self.git("find", "repeat").splitlines()), {first, second})

    def test_untracked_preflight(self):
        self.git("branch", "empty")
        target = self.save("x", "x", "x")
        self.git("checkout", "empty")
        self.put("x", "precious")
        before = self.image()
        for args in [("checkout", "master"), ("reset", target), ("merge", "master")]:
            self.assertIn("untracked file", self.git(*args, code=1))
            self.assertEqual(self.image(), before)

    def test_damaged_blob(self):
        oid = self.save("a", "safe", "tracked")
        blob = self.repo.lookup(oid, "a")
        (self.repo.meta / "blobs" / blob).write_bytes(b"corrupt")
        self.assertIn("Damaged object", self.git("checkout", "--", "a", code=1))
        self.assertEqual((self.root / "a").read_bytes(), b"safe")

    def test_ambiguous(self):
        r = self.repo
        ids = [r.make_commit({}, [r.head], str(i)) for i in range(17)]
        prefix = next(k[0] for k in ids if sum(j.startswith(k[0]) for j in ids) > 1)
        self.assertEqual(self.git("reset", prefix, code=1), "Ambiguous commit id.\n")
