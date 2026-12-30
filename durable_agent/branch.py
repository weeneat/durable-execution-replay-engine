from . import store


def fork(db, parent, child, step, prompt=None, output=None):
    """Atomically inherit complete decisions in [0, step)."""
    with db:
        db.execute("BEGIN IMMEDIATE")
        rows = store.history(db, parent)
        first = next(rows, None)
        if (first is None or type(step) is not int or step < 0
                or not isinstance(child, str) or not child):
            raise ValueError("invalid parent or step")
        config = dict(first["payload"], fork_step=step, wake=None, faults=[])
        config.pop("override", None)
        if prompt is not None:
            config["prompt"] = prompt
        if output is not None:
            config["override"] = output
        store.append(db, child, parent, 0, -1, "RunStarted", config)
        completed = 0
        for row in rows:
            if row["step"] >= step:
                break
            store.append(db, child, parent, row["seq"], row["step"], row["kind"],
                         row["payload"], row["token_usage"], row["latency_ms"], row["micros"])
            if row["kind"] in ("ToolCompleted", "RunCompleted"):
                completed += 1
        if completed != step:
            raise ValueError("incomplete prefix")
