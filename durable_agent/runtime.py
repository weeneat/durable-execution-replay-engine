import time

from . import store, ledger, providers


class Cursor:
    def __init__(self, db, run):
        self.db, self.run = db, run
        self.seq = self.step = 0
        self.messages = []
        for row in store.history(db, run):
            self.parent = row["parent_run_id"]
            self.apply(row["kind"], row["payload"])
        if not self.seq:
            raise ValueError("unknown run")

    def apply(self, kind, data):
        self.kind, self.data = kind, data
        self.seq += 1
        if kind == "RunStarted":
            self.config = data
        elif kind == "LlmCompleted":
            self.action = data["action"]
            self.messages.append({"assistant": self.action})
        elif kind == "ToolCompleted":
            self.messages.append({"tool": data["output"]})
            self.step += 1

    def emit(self, kind, data, **metrics):
        with self.db:
            store.append(self.db, self.run, self.parent, self.seq,
                         self.step, kind, data, **metrics)
        self.apply(kind, data)
