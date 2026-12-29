from core.history import split_point
from tests.cli import CLI


class MergeTests(CLI):
    def test_fast_forward_and_ancestor(self):
        self.git("branch", "side")
        self.git("checkout", "side")
        tip = self.save("x", "data", "side-only")
        self.git("checkout", "master")
        self.assertEqual(self.git("merge", "side"), "Current branch fast-forwarded.\n")
        self.assertEqual(self.repo.head, tip)
        self.assertEqual(self.repo.state["current"], "master")
        self.assertIn("ancestor", self.git("merge", "side"))

    def test_errors(self):
        self.git("merge", "master", code=1)
        self.git("merge", "absent", code=1)
        self.git("branch", "side")
        self.put("a", "change")
        self.git("add", "a")
        self.assertEqual(self.git("merge", "side", code=1), "You have uncommitted changes.\n")

    def test_clean_merge(self):
        self.save("old", "remove me", "base")
        self.git("branch", "side")
        left = self.save("a", "A", "left")
        self.git("checkout", "side")
        self.git("rm", "old")
        right = self.save("b", "B", "right")
        self.git("checkout", "master")
        self.assertEqual(self.git("merge", "side"), "")
        r = self.repo
        self.assertEqual(r.commit(r.head)["parents"], [left, right])
        self.assertEqual(r.working(), {"a", "b"})
        self.assertEqual((r.read("a"), r.read("b")), (b"A", b"B"))
        log = self.git("log")
        self.assertIn(f"Merge: {left[:7]} {right[:7]}\n", log)
        self.assertNotIn("commit " + right, log)
        self.assertIn("ancestor", self.git("merge", "side"))

    def test_conflicts(self):
        self.save("d", "base", "base")
        self.git("branch", "side")
        self.save("d", "changed", "change")
        self.save("n", "ours\n", "add ours")
        self.git("checkout", "side")
        self.git("rm", "d")
        self.save("n", "theirs\n", "add theirs")
        self.git("checkout", "master")
        self.assertEqual(self.git("merge", "side"), "Encountered a merge conflict.\n")
        r = self.repo
        self.assertEqual(r.read("d"), b"<<<<<<< HEAD\nchanged=======\n>>>>>>>\n")
        self.assertEqual(r.read("n"), b"<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>>\n")
        self.assertEqual(r.commit(r.head)["message"], "Merged side into master.")
        self.assertEqual(r.blob(r.lookup(r.head, "n")), r.read("n"))

    def test_latest_not_nearest(self):
        r = self.repo
        old = r.head
        latest = r.make_commit({}, [old], "split")
        a = r.make_commit({}, [latest], "a")
        b = r.make_commit({}, [latest], "b")
        left = r.make_commit({}, [a, old], "left")
        right = r.make_commit({}, [b, old], "right")
        self.assertEqual(split_point(r, left, right), latest)
