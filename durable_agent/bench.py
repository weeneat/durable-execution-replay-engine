"""Acceptance workloads. All databases belong to a fresh scratch directory."""
import random
import time
from contextlib import closing

from . import branch, chaos, runtime, store


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def crashes(root, trials=50, seed=7301):
    samples = []
    rng = random.Random(seed)
    for index in range(trials):
        path = root / f"chaos-{index}.sqlite"
        cuts = sorted(rng.sample(range(1, 40), 3))
        start = time.perf_counter()
        with closing(store.connect(path)) as db:
            store.start(db, "r")
        for cut in cuts:
            chaos.interrupt(path, "r", cut)
        with closing(store.connect(path)) as db:
            c = runtime.resume(db, "r")
            ms = runtime.elapsed(start)
            check(c.kind == "RunCompleted" and c.data == {"answer": "demo (18 messages)"},
                  "wrong terminal answer")
            rows = db.execute("SELECT step,text FROM tickets ORDER BY rowid")
            effects = [tuple(r) for r in rows]
            check(effects == [(i, f"demo/{i}") for i in (1, 3, 5, 7)],
                  "missing, duplicate or wrong effect")
            events = list(store.history(db, "r"))
            steps = [e["step"] for e in events if e["kind"] == "LlmCompleted"]
            check(steps == list(range(10)) and c.tokens == 100, "wrong completions")
            samples.append(dict(cuts=cuts, ms=ms, effects=len(effects)))
    return dict(seed=seed, trials=len(samples), kills=3 * len(samples), samples=samples)


def replay(root, repeats=5):
    from .providers import mock
    samples = []
    with closing(store.connect(root / "fork.sqlite")) as db:
        store.start(db, "parent", steps=12)
        original = runtime.resume(db, "parent")
        for index in range(repeats):
            calls = []

            def count(*args):
                action, usage = mock(*args)
                calls.append(usage)
                return action, usage

            child, full = f"c{index}", f"f{index}"
            store.start(db, full, steps=12)
            start = time.perf_counter()
            reference = runtime.resume(db, full, count)
            full_ms = runtime.elapsed(start)
            check(calls == [10] * 12 and reference.tokens == 120, "bad baseline")
            calls.clear()
            start = time.perf_counter()
            branch.fork(db, "parent", child, 9)
            clone_ms = runtime.elapsed(start)
            start = time.perf_counter()
            cursor = runtime.Cursor(db, child)
            replay_ms = runtime.elapsed(start)
            check(cursor.step == 9 and cursor.messages == original.messages[:18], "bad prefix")
            start = time.perf_counter()
            result = runtime.resume(db, child, count)
            resume_ms = runtime.elapsed(start)
            check(result.kind == "RunCompleted" and result.data == reference.data, "bad suffix")
            check(calls == [10] * 3 and result.tokens == 30, "wrong billing")
            samples.append(dict(full_ms=full_ms, clone_ms=clone_ms, replay_ms=replay_ms,
                                resume_ms=resume_ms, saved=1 - sum(calls) / reference.tokens))
    return dict(samples=samples, worst_ms=max(s["replay_ms"] for s in samples),
                saved=min(s["saved"] for s in samples))
