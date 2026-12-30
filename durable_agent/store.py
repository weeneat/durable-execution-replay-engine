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
    db.execute("""CREATE TABLE IF NOT EXISTS events(
        run_id TEXT, parent_run_id TEXT, seq INTEGER, step INTEGER, kind TEXT,
        payload TEXT, payload_hash TEXT, token_usage INTEGER, latency_ms REAL,
        micros INTEGER, PRIMARY KEY(run_id,seq))""")
    for op in ("UPDATE", "DELETE"):
        db.execute(f"""CREATE TRIGGER IF NOT EXISTS forbid_{op} BEFORE {op}
            ON events BEGIN SELECT RAISE(ABORT,'immutable'); END""")
    return db
