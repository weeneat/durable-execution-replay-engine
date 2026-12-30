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
            tickets = [msg["tool"]["ticket"] for msg in c.messages
                       if isinstance(msg.get("tool"), dict)]
            check(tickets == [1, 2, 3, 4], "wrong receipt order")
            samples.append(dict(cuts=cuts, ms=ms, effects=len(effects), decisions=len(steps)))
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
            check(reference.data == {"answer": "demo (22 messages)"}, "wrong answer")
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
            check(result.messages[:18] == original.messages[:18], "changed prefix")
            check(result.messages[18:] == reference.messages[18:], "different live results")
            check([result.messages[i]["tool"] for i in (19, 21)] == ["demo/9", "demo/10"],
                  "wrong echo output")
            check(calls == [10] * 3 and result.tokens == 30, "wrong billing")
            samples.append(dict(full_ms=full_ms, clone_ms=clone_ms, replay_ms=replay_ms,
                                resume_ms=resume_ms, full_tokens=reference.tokens,
                                live_tokens=sum(calls), saved=1 - sum(calls) / reference.tokens))
    return dict(samples=samples, worst_ms=max(s["replay_ms"] for s in samples),
                saved=min(s["saved"] for s in samples))


def memory(root, count=100):
    import json
    import select
    import subprocess
    from http.client import HTTPConnection
    from pathlib import Path

    path = root / "park.sqlite"
    cmd = ["./agentctl", "--db", str(path), "serve", "--port", "0"]
    with closing(store.connect(path)) as db, subprocess.Popen(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as daemon:
        try:
            check(select.select([daemon.stdout], [], [], 10)[0], "server startup timeout")
            port = int(daemon.stdout.readline())
            samples = []
            for i in range(count + 1):
                run = str(i)
                store.start(db, run, approval=True, steps=3 if i else 1)
                with closing(HTTPConnection("127.0.0.1", port, timeout=10)) as client:
                    client.request("POST", "/resume", json.dumps({"run": run}),
                                   {"Content-Type": "application/json"})
                    response = client.getresponse()
                    expected = "ApprovalPaused" if i else "RunCompleted"
                    check(response.status == 200 and json.load(response)["state"] == expected,
                          "unexpected server state")
                lines = Path(f"/proc/{daemon.pid}/status").read_text().splitlines()
                samples.append(next(int(x.split()[1]) for x in lines if x.startswith("VmRSS:")))
            for i in range(1, count + 1):
                check(runtime.Cursor(db, str(i)).kind == "ApprovalPaused", "missing pause")
            return dict(parked=count, rss_kib=samples, peak_kib=max(samples),
                        growth_kib=max(samples) - samples[0])
        finally:
            daemon.kill()


def validate(case, data):
    if case == "crashes":
        check(data["trials"] == 50 == len(data["samples"]) and data["kills"] == 150,
              "incomplete chaos")
        check(all(s["effects"] == 4 for s in data["samples"]), "effect count")
    elif case == "replay":
        check(len(data["samples"]) == 5 and data["worst_ms"] < 5, "replay target")
        check(data["saved"] >= 0.75, "savings target")
    elif case == "memory":
        check(data["parked"] == 100 and len(data["rss_kib"]) == 101, "missing runs")
        check(data["peak_kib"] * 1024 < 30000000, "RSS target")
        check(data["growth_kib"] <= 2048, "RSS growth")
    else:
        raise ValueError(case)


def measure(case, root, report):
    jobs = {"crashes": crashes, "replay": replay, "memory": memory}
    start = time.perf_counter()
    try:
        report.update(jobs[case](root))
        validate(case, report)
        report["passed"] = True
    except Exception as error:
        report.update(passed=False, error=repr(error))
    report["seconds"] = time.perf_counter() - start


def main(argv=None):
    import argparse
    import os
    import platform
    import sqlite3
    import tempfile
    from pathlib import Path

    parser = argparse.ArgumentParser()
    parser.add_argument("case", nargs="?", choices=["crashes", "replay", "memory"])
    case = parser.parse_args(argv).case
    cases = [case] if case else ["crashes", "replay", "memory"]
    Path(".bench").mkdir(exist_ok=True)
    root = Path(tempfile.mkdtemp(prefix=(case or "all") + "-", dir=".bench"))
    record = dict(run=root.name, unix=time.time(), python=platform.python_version(),
                  kernel=platform.release(), sqlite=sqlite3.sqlite_version,
                  affinity=sorted(os.sched_getaffinity(0)), cases=cases, results={})
    output = root / "results.json"
    print(output, flush=True)
    for name in cases:
        result = record["results"][name] = {}
        measure(name, root, result)
        output.write_text(store.canonical(record) + "\n")
        print(name, {k: v for k, v in result.items() if k not in ("samples", "rss_kib")},
              flush=True)
    return int(not all(record["results"][name]["passed"] for name in cases))


if __name__ == "__main__":
    raise SystemExit(main())
