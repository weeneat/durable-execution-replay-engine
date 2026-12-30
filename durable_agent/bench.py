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
