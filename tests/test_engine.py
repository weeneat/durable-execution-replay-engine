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

    def test_tools(self):
        from durable_agent import providers, ledger
        for step in range(10):
            action, tokens = providers.mock({}, step, [])
            self.assertEqual(tokens, 10)
            if step < 9:
                ledger.invoke(self.db, "r", step, **action)
        self.assertIn("answer", action)
        rows = self.db.execute("SELECT text FROM tickets ORDER BY rowid")
        self.assertEqual([r[0] for r in rows], ["demo/1", "demo/3", "demo/5", "demo/7"])

    def test_cursor(self):
        from durable_agent.runtime import Cursor
        with self.assertRaises(ValueError):
            Cursor(self.db, "missing")
        store.start(self.db, "r")
        c = Cursor(self.db, "r")
        c.emit("LlmCompleted", {"action": {"name": "echo"}})
        c.emit("ToolCompleted", {"output": 0})
        restored = Cursor(self.db, "r")
        self.assertEqual(restored.messages, [{"assistant": {"name": "echo"}}, {"tool": 0}])
        self.assertEqual((restored.step, restored.seq), (1, 3))
