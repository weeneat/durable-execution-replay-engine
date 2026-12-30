import random
import fcntl
import time

from . import store, ledger, providers


class Cursor:
    def __init__(self, db, run):
        self.db, self.run = db, run
        self.seq = self.step = self.tokens = self.micros = 0
        self.messages = []
        self.previous = None
        for row in store.history(db, run):
            self.parent = row["parent_run_id"]
            self.apply(row["kind"], row["payload"], row["token_usage"], row["micros"])
        if not self.seq:
            raise ValueError("unknown run")

    def apply(self, kind, data, tokens=0, micros=0):
        self.kind, self.data = kind, data
        self.seq += 1
        if kind == "RunStarted":
            self.config = data
        elif kind == "LlmCompleted":
            if self.step >= self.config.get("fork_step", 0):
                self.tokens += tokens
                self.micros += micros
            self.action = data["action"]
            self.messages.append({"assistant": self.action})
        elif kind == "ToolCompleted":
            self.previous = self.action
            self.messages.append({"tool": data["output"]})
            self.step += 1

    def emit(self, kind, data, **metrics):
        with self.db:
            store.append(self.db, self.run, self.parent, self.seq,
                         self.step, kind, data, **metrics)
        self.apply(kind, data, metrics.get("tokens", 0), metrics.get("micros", 0))


def elapsed(start):
    return (time.perf_counter() - start) * 1000


def resume(db, run, provider=providers.mock, *, approve=None):
    path = db.execute("PRAGMA database_list").fetchone()[2]
    with open(path + "." + store.digest(run) + ".lock", "a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        c = Cursor(db, run)
        if approve is not None:
            if type(approve) is not int or c.kind != "ApprovalPaused" or approve != c.step:
                raise ValueError("no matching pending approval")
            c.emit("Approved", {"step": c.step})
        return drive(c, provider)


def drive(c, provider):
    db, run = c.db, c.run
    price = c.config.get("price", 1)
    reserve = c.config.get("reserve", 10)
    if c.config.get("endpoint"):
        provider = providers.chat
        if c.kind == "LlmRequested":
            c.emit("RunFailed", {"reason": "uncertain HTTP completion"})
    if c.kind == "RunStarted" and c.config.get("wake"):
        c.emit("TimerPaused", {"until": c.config["wake"]})
    if c.kind == "TimerPaused":
        if time.time() < c.data["until"]:
            return c
        c.emit("TimerFired", c.data)
    while c.kind not in ("RunCompleted", "RunFailed"):
        if c.kind in ("RunStarted", "ToolCompleted", "TimerFired"):
            if c.step >= c.config.get("steps", 10000):
                c.emit("RunFailed", {"reason": "step limit"})
            elif c.tokens + reserve > c.config.get("tokens", 10000):
                c.emit("RunFailed", {"reason": "token limit"})
            elif c.micros + reserve * price > c.config.get("micros", 100000):
                c.emit("RunFailed", {"reason": "cost limit"})
            else:
                c.emit("LlmRequested", {"step": c.step, "reserve": reserve})
        elif c.kind == "RetryScheduled":
            time.sleep(max(0, c.data["until"] - time.time()))
            c.emit("LlmRequested", {"step": c.step, "reserve": reserve,
                                    "attempt": c.data["attempt"]})
        elif c.kind == "LlmRequested":
            complete(c, provider, reserve, price)
        elif c.kind == "ApprovalPaused":
            return c
        elif c.kind in ("LlmCompleted", "Approved"):
            route(c)
        elif c.kind == "ToolDispatched":
            start = time.perf_counter()
            expected = dict(c.action, key=ledger.key(run, c.step, **c.action))
            if expected != c.data:
                c.emit("RunFailed", {"reason": "dispatch mismatch"})
                continue
            output = ledger.invoke(db, run, c.step, **c.action)
            c.emit("ToolCompleted", dict(c.action, output=output), ms=elapsed(start))
        else:
            raise ValueError(c.kind)
    return c


def complete(c, provider, reserve, price):
    """Resolve one persisted request into completion, retry or failure."""
    start = time.perf_counter()
    try:
        faults = c.config.get("faults", [])
        index = c.data.get("attempt", 0)
        if c.step == 0 and index < len(faults):
            raise providers.Status(faults[index])
        action, tokens = provider(c.config, c.step, c.messages)
    except providers.Status as error:
        code = error.args[0]
        attempt = c.data.get("attempt", 0) + 1
        if attempt <= 3 and (code == 429 or 500 <= code < 600):
            delay = random.uniform(0.5, 1) * 2 ** (attempt - 1)
            c.emit("RetryScheduled", dict(code=code, attempt=attempt,
                   until=time.time() + delay), ms=elapsed(start))
        else:
            c.emit("RunFailed", {"reason": f"HTTP {code}"}, ms=elapsed(start))
        return
    except (ValueError, OSError, KeyError, IndexError, TypeError, RecursionError) as error:
        c.emit("RunFailed", {"reason": "provider " + type(error).__name__},
               ms=elapsed(start))
        return
    if type(tokens) is not int or not 1 <= tokens <= reserve:
        c.emit("RunFailed", {"reason": "invalid provider usage"}, ms=elapsed(start))
        return
    if not ledger.valid(action):
        action = None
    c.emit("LlmCompleted", {"action": action}, tokens=tokens,
           micros=price * tokens, ms=elapsed(start))


def route(c):
    """Decide whether to finish, simulate, request consent or dispatch."""
    if not ledger.valid(c.action):
        c.emit("RunFailed", {"reason": "invalid action"})
    elif c.action == c.previous:
        c.emit("RunFailed", {"reason": "repeated tool"})
    elif "override" in c.config and c.step == c.config["fork_step"]:
        if "answer" in c.action:
            c.emit("RunFailed", {"reason": "no tool to override"})
        else:
            c.emit("ToolCompleted", dict(c.action, overridden=True,
                   output=c.config["override"]))
    elif "answer" in c.action:
        c.emit("RunCompleted", c.action)
    else:
        if ((c.config.get("endpoint") or c.config.get("approval"))
                and ledger.MUTATING[c.action["name"]]
                and c.kind != "Approved"):
            c.emit("ApprovalPaused", dict(c.action, step=c.step))
            return
        key = ledger.key(c.run, c.step, **c.action)
        c.emit("ToolDispatched", dict(c.action, key=key))
