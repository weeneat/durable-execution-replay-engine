import hashlib
import json
import sqlite3


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    if db.execute("PRAGMA journal_mode=WAL").fetchone()[0] != "wal":
        db.close()
        raise ValueError("WAL required")
    db.execute("PRAGMA synchronous=FULL")
    version = db.execute("PRAGMA user_version").fetchone()[0]
    if version > 1:
        db.close()
        raise ValueError("unsupported database version")
    db.execute("""CREATE TABLE IF NOT EXISTS events(
        run_id TEXT, parent_run_id TEXT, seq INTEGER, step INTEGER, kind TEXT,
        payload TEXT, payload_hash TEXT, token_usage INTEGER, latency_ms REAL,
        micros INTEGER, PRIMARY KEY(run_id,seq))""")
    for op in ("UPDATE", "DELETE"):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS forbid_{op} BEFORE {op}
            ON events BEGIN SELECT RAISE(ABORT,'immutable'); END""")
    if version == 0:
        db.execute("""CREATE TRIGGER IF NOT EXISTS forbid_replace BEFORE INSERT ON events
            WHEN EXISTS(SELECT 1 FROM events WHERE run_id=NEW.run_id AND seq=NEW.seq)
            BEGIN SELECT RAISE(ABORT,'immutable'); END""")
        db.execute("PRAGMA user_version=1")
    return db


def history(db, run):
    rows = db.execute("SELECT * FROM events WHERE run_id=? ORDER BY seq", (run,))
    for seq, row in enumerate(rows):
        if seq != row["seq"] or digest(row["payload"]) != row["payload_hash"]:
            raise ValueError(f"invalid checkpoint {run}/{seq}")
        yield dict(row, payload=json.loads(row["payload"]))


def append(db, run, parent, seq, step, kind, data, tokens=0, ms=0, micros=0):
    payload = canonical(data)
    db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?,?,?)",
               (run, parent, seq, step, kind, payload, digest(payload), tokens, ms, micros))


def start(db, run, **config):
    if not isinstance(run, str) or not run or {"fork_step", "override"} & config.keys():
        raise ValueError("invalid run or reserved branch metadata")
    for field in ("price", "tokens", "micros", "steps", "reserve"):
        if field in config:
            value = config[field]
            lower = 1 if field in ("steps", "reserve") else 0
            if type(value) is not int or not lower <= value < 2**63:
                raise ValueError(f"invalid {field}")
    with db:
        append(db, run, None, 0, -1, "RunStarted", config)
