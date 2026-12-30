import sqlite3
import unittest

from durable_agent.ui import render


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
