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

    def test_run(self):
        from durable_agent.runtime import resume
        store.start(self.db, "r")
        result = resume(self.db, "r")
        self.assertEqual(result.data, {"answer": "demo (18 messages)"})
        rows = list(store.history(self.db, "r"))
        self.assertEqual(len(rows), 40)
        self.assertEqual(sum(r["token_usage"] for r in rows), 100)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 4)
        cached = resume(self.db, "r", lambda *_: self.fail("unexpected call"))
        self.assertEqual(cached.messages, result.messages)
        self.assertEqual(cached.seq, 40)

    def test_cli(self):
        import subprocess
        cmd = ["./agentctl", "--db", str(self.path), "start", "a", "--steps"]
        ok = subprocess.check_output(cmd + ["1"], timeout=10)
        self.assertIn(b"RunCompleted", ok)
        bad = subprocess.run(cmd + ["0"], capture_output=True, timeout=10)
        self.assertIn(b"positive", bad.stderr)

    def test_receipt(self):
        from durable_agent.ledger import invoke, key
        first = {"text": "x", "meta": {"a": 1, "b": 2}}
        second = {"meta": {"b": 2, "a": 1}, "text": "x"}
        self.assertEqual(key("r", 1, "ticket", first), key("r", 1, "ticket", second))
        for args in (first, second):
            self.assertEqual(invoke(self.db, "r", 1, "ticket", args), {"ticket": 1})
        self.assertEqual(invoke(self.db, "r", 2, "ticket", first), {"ticket": 2})
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 2)

    def test_owner(self):
        from durable_agent.runtime import resume
        from durable_agent.providers import mock
        store.start(self.db, "r", steps=1)

        def racing(config, step, messages):
            with self.assertRaises(BlockingIOError):
                resume(self.db, "r")
            return mock(config, step, messages)

        self.assertEqual(resume(self.db, "r", racing).kind, "RunCompleted")
        self.assertEqual(resume(self.db, "r").seq, 4)

    def test_kill(self):
        from durable_agent import chaos, runtime
        store.start(self.db, "r")
        chaos.interrupt(self.path, "r", "inside")
        self.assertEqual(runtime.Cursor(self.db, "r").kind, "ToolDispatched")
        chaos.interrupt(self.path, "r", 8)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 1)
        chaos.interrupt(self.path, "r", 11)
        self.assertEqual(runtime.Cursor(self.db, "r").kind, "LlmCompleted")
        self.assertEqual(runtime.resume(self.db, "r").seq, 40)
        self.assertEqual(runtime.resume(self.db, "r").seq, 40)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 4)

    def test_limits(self):
        from durable_agent.runtime import resume
        for limit, reason in (("tokens", "token limit"), ("micros", "cost limit")):
            store.start(self.db, limit, **{limit: 0})
            self.assertEqual(resume(self.db, limit, lambda *_: self.fail("unexpected call")).data["reason"], reason)
        store.start(self.db, "r", tokens=20, micros=40, price=2)
        c = resume(self.db, "r")
        self.assertEqual((c.tokens, c.micros, c.step), (20, 40, 2))
        self.assertEqual(resume(self.db, "r", lambda *_: self.fail("unexpected call")).tokens, 20)

    def test_loop(self):
        from durable_agent.runtime import resume
        ticket = {"name": "ticket", "args": {"text": "x"}}
        for action, usage, reason in [(ticket, 2, "repeated tool"),
                                      ({"name": []}, 1, "invalid action"),
                                      (ticket, 11, "invalid provider usage")]:
            store.start(self.db, reason)
            c = resume(self.db, reason, lambda *_: (action, usage))
            self.assertEqual(c.data["reason"], reason)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 1)

    def test_retry(self):
        from unittest.mock import Mock, patch
        from durable_agent import runtime, providers
        store.start(self.db, "r")
        model = Mock(side_effect=[providers.Status(429), providers.Status(500),
                                  ({"answer": "ok"}, 1)])
        with patch("time.time", return_value=10), patch("time.sleep") as wait:
            wait.side_effect = InterruptedError
            with self.assertRaises(InterruptedError):
                runtime.resume(self.db, "r", model)
            wait.side_effect = None
            self.assertEqual(runtime.resume(self.db, "r", model).kind, "RunCompleted")
            first, again, second = [x.args[0] for x in wait.call_args_list]
            self.assertEqual(first, again)
            self.assertTrue(0.5 <= first <= 1 <= second <= 2)
            rows = list(store.history(self.db, "r"))
            self.assertEqual([row["payload"]["code"] for row in rows
                              if row["kind"] == "RetryScheduled"], [429, 500])

    def test_exhaust(self):
        from unittest.mock import patch
        from durable_agent.runtime import resume
        for code, count in [(400, 1), (503, 4)]:
            run = str(code)
            store.start(self.db, run, faults=[code] * 5)
            with patch("time.sleep"):
                c = resume(self.db, run)
            self.assertEqual(c.kind, "RunFailed")
            requests = [e for e in store.history(self.db, run) if e["kind"] == "LlmRequested"]
            self.assertEqual(len(requests), count)

    def test_chat(self):
        from unittest.mock import patch
        from durable_agent.providers import chat, Status
        config = dict(endpoint="http://127.0.0.1/chat", model="m", prompt="x", reserve=512)
        with patch("http.client.HTTPConnection") as http:
            http.return_value.getresponse.return_value.status = 429
            with self.assertRaises(Status):
                chat(config, 0, [])
            http.return_value.close.assert_called_once()
        with self.assertRaises(ValueError):
            chat(dict(config, endpoint="http://example.org"), 0, [])

    def test_uncertain(self):
        from unittest.mock import patch
        from durable_agent import runtime
        with patch("durable_agent.providers.chat", side_effect=TimeoutError) as chat:
            store.start(self.db, "unknown", endpoint="x")
            runtime.Cursor(self.db, "unknown").emit("LlmRequested", {})
            c = runtime.resume(self.db, "unknown")
            self.assertIn("uncertain", c.data["reason"])
            chat.assert_not_called()
            store.start(self.db, "live", endpoint="x")
            self.assertEqual(runtime.resume(self.db, "live").kind, "RunFailed")
            chat.assert_called_once()

    def test_approval(self):
        from durable_agent.runtime import resume
        store.start(self.db, "r", approval=True)
        first = resume(self.db, "r")
        self.assertEqual(first.kind, "ApprovalPaused")
        self.assertEqual(resume(self.db, "r").seq, first.seq)
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("SELECT * FROM tickets")
        self.assertEqual(resume(self.db, "r", approve=1).step, 3)
        with self.assertRaises(ValueError):
            resume(self.db, "r", approve=1)
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 1)

    def test_timer(self):
        from unittest.mock import patch
        from durable_agent.runtime import resume
        store.start(self.db, "r", wake=20, steps=1)
        with patch("time.time", return_value=19):
            self.assertEqual(resume(self.db, "r").kind, "TimerPaused")
            self.assertEqual(resume(self.db, "r").seq, 2)
        with patch("time.time", return_value=20):
            self.assertEqual(resume(self.db, "r").kind, "RunCompleted")

    def test_submit(self):
        from durable_agent.server import submit
        store.start(self.db, "a", steps=3, approval=True)
        self.assertEqual(submit(self.db, "/resume", {"run": "a"}).kind, "ApprovalPaused")
        with self.assertRaises(ValueError):
            submit(self.db, "/approve", {"run": "a", "step": True})
        result = submit(self.db, "/approve", {"run": "a", "step": 1})
        self.assertEqual(result.kind, "RunCompleted")

    def test_fork(self):
        from durable_agent import runtime, branch
        store.start(self.db, "r", steps=12)
        parent = runtime.resume(self.db, "r")
        branch.fork(self.db, "r", "c", 9, "changed")
        child = runtime.resume(self.db, "c")
        self.assertEqual(child.tokens, 30)
        self.assertEqual(child.messages[:18], parent.messages[:18])
        self.assertEqual(child.messages[19], {"tool": "changed/9"})
        self.assertEqual(self.db.execute("SELECT count(*) FROM tickets").fetchone()[0], 4)
        self.assertEqual(runtime.resume(self.db, "r").tokens, 120)
        with self.assertRaises(ValueError):
            branch.fork(self.db, "r", "bad", 13)
        self.assertFalse(list(store.history(self.db, "bad")))

    def test_override(self):
        from durable_agent import runtime, branch
        store.start(self.db, "r", approval=True, steps=3)
        runtime.resume(self.db, "r")
        with self.assertRaises(ValueError):
            branch.fork(self.db, "r", "bad", 2)
        branch.fork(self.db, "r", "c", 1, output="simulated")
        self.assertEqual(runtime.resume(self.db, "c").messages[3], {"tool": "simulated"})
        self.assertEqual(runtime.resume(self.db, "r").kind, "ApprovalPaused")
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("SELECT * FROM tickets")
        branch.fork(self.db, "c", "end", 3)
        self.assertEqual(runtime.resume(self.db, "end").tokens, 0)
        branch.fork(self.db, "r", "zero", 0)
        self.assertEqual(runtime.Cursor(self.db, "zero").messages, [])

    def test_compare(self):
        import subprocess
        import json
        cmd = ["./agentctl", "--db", str(self.path)]

        def run(*args):
            return json.loads(subprocess.check_output(cmd + list(args), timeout=10))

        run("start", "a", "--steps", "3")
        run("fork", "a", "--step", "1", "--child", "b", "--override-output", "preview")
        diff = run("diff", "a", "b")
        self.assertEqual(list(diff), ["1"])
        self.assertEqual(diff["1"]["after"]["output"], "preview")
        self.assertEqual(diff["1"]["before"]["output"], {"ticket": 1})

    def test_chaos(self):
        from durable_agent.bench import crashes
        result = crashes(self.path.parent, trials=1)
        self.assertEqual(result["kills"], 3)
        self.assertEqual(result["samples"][0]["effects"], 4)

    def test_replay_cost(self):
        from durable_agent.bench import replay
        result = replay(self.path.parent, repeats=1)
        self.assertEqual(result["saved"], 0.75)
        self.assertGreater(result["worst_ms"], 0)

    def test_threshold(self):
        from durable_agent.bench import validate
        data = dict(samples=[{}] * 5, saved=0.75, worst_ms=4.999)
        validate("replay", data)
        with self.assertRaisesRegex(AssertionError, "replay target"):
            validate("replay", dict(data, worst_ms=5))
        with self.assertRaisesRegex(AssertionError, "missing runs"):
            validate("memory", dict(parked=99))
        with self.assertRaisesRegex(AssertionError, "incomplete chaos"):
            validate("crashes", dict(trials=49))

    def test_harness(self):
        import subprocess
        from unittest.mock import patch
        from durable_agent.bench import measure
        bad = subprocess.run(["./bench.sh", "missing"], capture_output=True, timeout=10)
        self.assertNotEqual(bad.returncode, 0)
        report = {}
        with patch("durable_agent.bench.replay", return_value=dict(samples=[])):
            measure("replay", self.path.parent, report)
        self.assertFalse(report["passed"])
        self.assertIn("replay target", report["error"])

    def test_version(self):
        from contextlib import closing
        store.start(self.db, "r")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "immutable"), self.db:
            self.db.execute("INSERT OR REPLACE INTO events SELECT * FROM events")
        self.db.execute("DROP TRIGGER forbid_replace")
        self.db.execute("PRAGMA user_version=0")
        with closing(store.connect(self.path)) as migrated:
            self.assertEqual(migrated.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(next(store.history(migrated, "r"))["kind"], "RunStarted")
        self.db.execute("PRAGMA user_version=2")
        with self.assertRaisesRegex(ValueError, "unsupported"):
            store.connect(self.path)

    def test_wire(self):
        import json
        from unittest.mock import patch
        from durable_agent import runtime, providers
        config = dict(endpoint="http://127.0.0.1/chat", model="m", prompt="x", reserve=512)
        store.start(self.db, "r", **config)
        with patch("http.client.HTTPConnection") as http:
            conn = http.return_value
            response = conn.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"usage":{"total_tokens":8},"choices":[]}'
            live = [{"assistant": {"name": "echo", "args": {"text": "hi"}}}]
            for history in (live, json.loads(store.canonical(live))):
                providers.chat(config, 1, history)
            self.assertEqual(*conn.request.call_args_list)
            c = runtime.resume(self.db, "r")
            self.assertEqual((c.kind, c.tokens), ("RunFailed", 8))
        with self.assertRaises(ValueError):
            providers.chat(dict(config, endpoint="https:///chat"), 0, [])

    def test_remote_guard(self):
        from unittest.mock import patch
        from durable_agent import runtime
        bad = {"name": "ticket", "args": {"text": "\ud800"}}
        for i, action in enumerate((bad, float("nan"))):
            store.start(self.db, str(i))
            c = runtime.resume(self.db, str(i), lambda *_: (action, 1))
            self.assertEqual((c.kind, c.tokens), ("RunFailed", 1))
        store.start(self.db, "remote", endpoint="x", steps=1)
        action = {"name": "ticket", "args": {"text": "ok"}}
        with patch("durable_agent.providers.chat", return_value=(action, 1)) as chat:
            self.assertEqual(runtime.resume(self.db, "remote").kind, "ApprovalPaused")
            result = runtime.resume(self.db, "remote", approve=0)
            self.assertEqual(result.data["reason"], "step limit")
            chat.assert_called_once()

    def test_raw_config(self):
        from durable_agent import runtime
        for config in (dict(fork_step=5), dict(price=-2), dict(micros=2**63),
                       dict(tokens=True), dict(reserve=0)):
            with self.assertRaises(ValueError):
                store.start(self.db, "r", **config)
        store.start(self.db, "r", approval=True)
        self.assertEqual(runtime.resume(self.db, "r").kind, "ApprovalPaused")
        with self.assertRaises(ValueError):
            runtime.resume(self.db, "r", approve=True)

    def test_bad_suffix(self):
        from unittest.mock import patch
        from durable_agent import bench, ledger
        original = ledger.invoke

        def corrupted(db, run, step, name, args):
            if step == 9:
                return "incorrect"
            return original(db, run, step, name, args)

        with patch.object(ledger, "invoke", corrupted):
            with self.assertRaisesRegex(AssertionError, "wrong echo output"):
                bench.replay(self.path.parent, repeats=1)

    def test_dispatch_identity(self):
        from durable_agent import runtime
        store.start(self.db, "a", steps=1)
        c = runtime.Cursor(self.db, "a")
        action = {"name": "ticket", "args": {"text": "pending"}}
        c.emit("LlmCompleted", {"action": action}, tokens=1)
        c.emit("ToolDispatched", dict(action, key="wrong"))
        result = runtime.resume(self.db, "a")
        self.assertEqual(result.data["reason"], "dispatch mismatch")
        with self.assertRaises(sqlite3.OperationalError):
            self.db.execute("SELECT * FROM tickets")
