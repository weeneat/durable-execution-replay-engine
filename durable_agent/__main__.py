import time
import argparse
import sqlite3
from contextlib import closing

from . import runtime, store


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="agent.sqlite")
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("--port", type=int, default=8080)
    start = commands.add_parser("start")
    start.add_argument("--steps", type=int, default=10)
    start.add_argument("--prompt", default="demo")
    start.add_argument("--tokens", type=int, default=10000)
    start.add_argument("--micros", type=int, default=100000)
    start.add_argument("--price", type=int, default=1)
    start.add_argument("--endpoint")
    start.add_argument("--model")
    start.add_argument("--reserve", type=int, default=4096)
    start.add_argument("--faults", nargs="+", type=int, default=[])
    start.add_argument("--approval", action="store_true")
    start.add_argument("--sleep", type=int, default=0)
    approval = commands.add_parser("approve")
    approval.add_argument("--step", required=True, type=int)
    diff = commands.add_parser("diff")
    diff.add_argument("before")
    diff.add_argument("after")
    fork = commands.add_parser("fork")
    fork.add_argument("--step", type=int, required=True)
    fork.add_argument("--child")
    fork.add_argument("--override-prompt")
    fork.add_argument("--override-output")
    for cmd in (start, fork, approval, commands.add_parser("resume"), commands.add_parser("trace")):
        cmd.add_argument("run")
    args = parser.parse_args()
    with closing(store.connect(args.db)) as db:
        if args.command == "serve":
            from .server import serve
            return serve(db, args.port)
        if args.command == "start":
            if args.steps < 1:
                parser.error("positive step count required")
            if min(args.tokens, args.micros, args.price) < 0:
                parser.error("negative budget or rate")
            if args.endpoint and (not args.model or args.reserve < 1):
                parser.error("HTTP requires model and positive reservation")
            if args.sleep < 0:
                parser.error("negative sleep")
            store.start(db, args.run, steps=args.steps, prompt=args.prompt,
                        tokens=args.tokens, micros=args.micros, price=args.price,
                        wake=time.time() + args.sleep if args.sleep else None,
                        approval=args.approval or bool(args.endpoint),
                        faults=args.faults, endpoint=args.endpoint, model=args.model,
                        reserve=args.reserve if args.endpoint else 10)
        if args.command == "diff":
            from .ui import diff
            print(store.canonical(diff(db, args.before, args.after)))
            return
        if args.command == "fork":
            import uuid
            from .branch import fork
            child = args.child or uuid.uuid4().hex
            fork(db, args.run, child, args.step, args.override_prompt, args.override_output)
            args.run = child
        if args.command == "trace":
            rows = store.history(db, args.run)
            first = next(rows, None)
            if first is None:
                parser.error("unknown run")
            print(store.canonical(first))
            for row in rows:
                print(store.canonical(row))
            return
        consent = args.step if args.command == "approve" else None
        c = runtime.resume(db, args.run, approve=consent)
        print(store.canonical(dict(run=c.run, state=c.kind, result=c.data)))
        return int(c.kind == "RunFailed")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (sqlite3.Error, ValueError, OSError) as error:
        raise SystemExit(str(error))
