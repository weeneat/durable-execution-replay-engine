import sqlite3
import unittest

from durable_agent.ui import diff, render


class Viewer(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("CREATE TABLE events(run_id,parent_run_id,seq,step,kind,"
                        "payload,payload_hash,token_usage,latency_ms,micros)")

    def test_tree(self):
        self.db.executemany("INSERT INTO events VALUES(?,?,0,-1,'RunStarted',?,NULL,0,0,0)",
                            [("<p>", None, "{}"), ("kid", "<p>", '{"fork_step":2}')])
        page = render(self.db)
        self.assertLess(page.index("&lt;p&gt;"), page.index("Fork at 2"))
        self.assertEqual(page.count("<details"), 2)

    def test_diff(self):
        self.db.executemany("INSERT INTO events VALUES(?,?,0,-1,'RunStarted',?,NULL,0,0,0)",
                            [("A", None, "{}"), ("B", "A", '{"fork_step":0}')])
        self.db.execute("""INSERT INTO events VALUES(
            'B','A',1,0,'ToolCompleted','{"name":"t","output":"<x>"}',NULL,0,0,0)""")
        self.assertEqual(diff(self.db, "A", "B"), {0: {"after": {"name": "t", "output": "<x>"}}})
        self.assertIn("&lt;x&gt;", render(self.db))
