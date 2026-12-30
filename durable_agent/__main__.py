import argparse
import sqlite3
from contextlib import closing

from . import runtime, store


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="agent.sqlite")
    commands = parser.add_subparsers(dest="command", required=True)
    start = commands.add_parser("start")
    start.add_argument("--steps", type=int, default=10)
    start.add_argument("--prompt", default="demo")
    for cmd in (start, commands.add_parser("resume"), commands.add_parser("trace")):
        cmd.add_argument("run")
    args = parser.parse_args()
    with closing(store.connect(args.db)) as db:
        if args.command == "start":
            if args.steps < 1:
                parser.error("positive step count required")
            store.start(db, args.run, steps=args.steps, prompt=args.prompt)
        if args.command == "trace":
            for row in store.history(db, args.run):
                print(store.canonical(row))
            return
        c = runtime.resume(db, args.run)
        print(store.canonical(dict(run=c.run, state=c.kind, result=c.data)))
        return int(c.kind == "RunFailed")


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (sqlite3.Error, ValueError, OSError) as error:
        raise SystemExit(str(error))
