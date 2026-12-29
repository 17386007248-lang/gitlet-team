"""Immutable content-addressed objects, snapshot trees and mutable refs."""
import hashlib
import json
import os
import re
import tempfile
import time
from pathlib import Path, PureWindowsPath


class Error(Exception):
    """Expected command or repository error."""


def require(ok, message):
    if not ok:
        raise Error(message)


def digest(data: bytes) -> str:
    return hashlib.sha1(data, usedforsecurity=False).hexdigest()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def check_id(oid):
    require(isinstance(oid, str) and re.fullmatch("[0-9a-f]{40}", oid),
            "Invalid object ID.")


def filename(name):
    require(isinstance(name, str) and name and name.lower() not in
            {".", "..", ".gitlet", ".git"} and not name.endswith((" ", "."))
            and not re.search(r'[<>:"/\\|?*\x00-\x1f]', name)
            and not PureWindowsPath(name).drive
            and not re.fullmatch(r"(?i)(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?", name),
            "Invalid file name.")
    return name


def plain(path):
    require(not path.is_symlink() and not getattr(path, "is_junction", lambda: False)(),
            "Links are not supported.")
    return path


def atomic(path, data):
    plain(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temp = Path(f.name)
        try:
            f.write(data)
            f.close()
            os.replace(temp, path)
        finally:
            f.close()
            temp.unlink(missing_ok=True)


class Repo:
    def __init__(self, root: Path, create=False):
        self.root = root.resolve()
        self.meta = plain(self.root / ".gitlet")
        if create:
            require(not self.meta.exists(),
                    "A Gitlet version-control system already exists in the current directory.")
            self.meta.mkdir()
            for kind in ("commits", "trees", "blobs"):
                (self.meta / kind).mkdir()
            first = self.make_commit({}, [], "initial commit")
            self.state = {"current": "master", "branches": {"master": first},
                          "add": {}, "remove": []}
            self.save()
        else:
            require(self.meta.is_dir(), "Not in an initialized Gitlet directory.")
            self.state = json.loads(plain(self.meta / "state.json").read_bytes())
            require(isinstance(self.state, dict) and isinstance(self.state["branches"], dict)
                    and isinstance(self.state["add"], dict)
                    and isinstance(self.state["remove"], list), "Invalid repository state.")
            check_id(self.head)

    @property
    def head(self):
        return self.state["branches"][self.state["current"]]

    def save(self):
        atomic(self.meta / "state.json", encode(self.state))

    def _put(self, kind, data):
        oid = digest(data)
        path = plain(plain(self.meta / kind) / oid)
        if path.exists():
            require(path.read_bytes() == data, "Damaged object: " + oid)
        else:
            atomic(path, data)
        return oid

    def _get(self, kind, oid):
        check_id(oid)
        path = plain(plain(self.meta / kind) / oid)
        require(path.is_file(), "Missing object: " + oid)
        data = path.read_bytes()
        require(digest(data) == oid, "Damaged object: " + oid)
        return data

    def store(self, data: bytes):
        return self._put("blobs", data)

    def blob(self, oid) -> bytes:
        return self._get("blobs", oid)

    def ids(self):
        return sorted(p.name for p in plain(self.meta / "commits").iterdir()
                      if re.fullmatch("[0-9a-f]{40}", p.name))

    def resolve(self, prefix):
        matches = [oid for oid in self.ids() if prefix and oid.startswith(prefix)]
        require(matches, "No commit with that id exists.")
        require(len(matches) == 1, "Ambiguous commit id.")
        return matches[0]

    def commit(self, oid):
        c = json.loads(self._get("commits", oid))
        require(isinstance(c, dict) and isinstance(c["parents"], list)
                and len(c["parents"]) <= 2 and isinstance(c["message"], str)
                and isinstance(c["time"], int), "Invalid commit.")
        for parent in c["parents"]:
            check_id(parent)
        return c

    def make_commit(self, files, parents, message):
        # Build a canonical balanced binary search tree by sorted filename.
        items = sorted(files.items())
        require(len({name.casefold() for name in files}) == len(files),
                "File names differ only by case.")

        def build(lo, hi):
            if lo >= hi:
                return None
            mid = (lo + hi) // 2
            name, blob = items[mid]
            check_id(blob)
            node = [filename(name), blob, build(lo, mid), build(mid + 1, hi)]
            return self._put("trees", encode(node))

        record = {"tree": build(0, len(items)), "parents": parents,
                  "message": message, "time": time.time_ns() if parents else 0}
        return self._put("commits", encode(record))

    def snapshot(self, oid):
        files = {}
        stack = [self.commit(oid)["tree"]]
        while stack:
            node = stack.pop()
            if node is not None:
                name, blob, left, right = json.loads(self._get("trees", node))
                require(filename(name) not in files, "Duplicate tree entry.")
                check_id(blob)
                files[name] = blob
                stack.extend((left, right))
        return files

    def lookup(self, oid, name):
        node = self.commit(oid)["tree"]
        while node is not None:
            key, blob, left, right = json.loads(self._get("trees", node))
            if name == key:
                return blob
            node = left if name < key else right
        raise Error("File does not exist in that commit.")

    def path(self, name):
        return plain(self.root / filename(name))

    def working(self):
        return {p.name for p in self.root.iterdir() if p.is_file()
                and not p.is_symlink() and p.name.lower() not in {".git", ".gitlet"}}

    def read(self, name):
        p = self.path(name)
        require(p.is_file(), "File does not exist.")
        return p.read_bytes()

    def staged(self):
        files = self.snapshot(self.head)
        for name in self.state["remove"]:
            files.pop(name, None)
        files.update(self.state["add"])
        return files

    def advance(self, oid):
        s = self.state
        s["branches"][s["current"]] = oid
        s["add"], s["remove"] = {}, []
        self.save()

    def update(self, old, new, *, changed_only=False):
        """Preflight every affected path and object before changing files."""
        writes = {k: v for k, v in new.items() if not changed_only or old.get(k) != v}
        deletes = old.keys() - new.keys()
        require(len({k.casefold() for k in new}) == len(new), "File names differ only by case.")
        for name in writes.keys() | deletes:
            p = self.path(name)
            require(not p.exists() or (p.is_file() and name in old),
                    "There is an untracked file in the way; delete it, or add and commit it first.")
        content = {name: self.blob(oid) for name, oid in writes.items()}
        for name in deletes:
            self.path(name).unlink(missing_ok=True)
        for name, data in content.items():
            atomic(self.path(name), data)
