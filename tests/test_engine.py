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

    def test_log(self):
        store.start(self.db, "r", prompt="hi")
        with self.assertRaises(sqlite3.IntegrityError):
            store.start(self.db, "r")
        with self.assertRaises(sqlite3.IntegrityError), self.db:
            self.db.execute("DELETE FROM events")
        self.assertEqual(next(store.history(self.db, "r"))["payload"], {"prompt": "hi"})
        with self.db:
            store.append(self.db, "r", None, 2, 0, "LlmRequested", {})
        with self.assertRaisesRegex(ValueError, "r/1"):
            list(store.history(self.db, "r"))
