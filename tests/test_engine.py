import sqlite3
import tempfile
import unittest
from pathlib import Path

from durable_agent import store


class Engine(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=".")
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "db.sqlite"
        self.db = store.connect(self.path)
        self.addCleanup(self.db.close)

    def test_wal(self):
        self.assertEqual(self.db.execute("pragma synchronous").fetchone()[0], 2)
        self.assertEqual(self.db.execute("pragma journal_mode").fetchone()[0], "wal")
        with self.assertRaises(ValueError):
            store.connect(":memory:")
