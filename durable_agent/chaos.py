"""A sacrificial worker. Cut before event N, or during the next ticket's transaction."""
import os
import signal
import subprocess
import sys

from . import runtime, store


def interrupt(path, run, cut):
    cmd = [sys.executable, "-m", __name__, str(path), run, str(cut)]
    result = subprocess.run(cmd, timeout=15)
    if result.returncode != -signal.SIGKILL:
        raise RuntimeError(f"missed cut {cut}: {result.returncode}")


if __name__ == "__main__":
    path, run, cut = sys.argv[1:]
    db = store.connect(path)
    append = store.append

    def checkpoint(db, run, parent, seq, *args, **kwargs):
        if str(seq) == cut:
            os.kill(os.getpid(), signal.SIGKILL)
        append(db, run, parent, seq, *args, **kwargs)

    def transaction(sql):
        if sql.startswith("INSERT INTO receipts") and cut == "inside":
            os.kill(os.getpid(), signal.SIGKILL)

    db.set_trace_callback(transaction)
    store.append = checkpoint
    runtime.resume(db, run)
