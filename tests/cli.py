"""Reusable CLI fixture. No working files are created outside a temporary directory."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from core.repo import Repo

SCRIPT = Path(__file__).resolve().parents[1] / "gitlet.py"


class CLI(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init")

    @property
    def repo(self):
        return Repo(self.root)

    def git(self, *args, code=0):
        p = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=self.root,
                           capture_output=True, encoding="utf-8", timeout=15,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        self.assertEqual(p.returncode, code, (args, p.stdout, p.stderr))
        self.assertEqual(p.stderr, "")
        return p.stdout

    def put(self, name, data):
        (self.root / name).write_bytes(data if isinstance(data, bytes) else data.encode())

    def save(self, name, data, message):
        self.put(name, data)
        self.git("add", name)
        self.git("commit", message)
        return self.repo.head

    def image(self):
        return {p.relative_to(self.root): p.read_bytes()
                for p in self.root.rglob("*") if p.is_file()}
