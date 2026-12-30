from .store import canonical, digest

MUTATING = {"echo": False, "ticket": True}


def key(run, step, name, args):
    return digest(canonical([run, step, name, args]))


def invoke(db, run, step, name, args):
    text = args["text"]
    if not MUTATING[name]:
        return text
    with db:
        db.execute("CREATE TABLE IF NOT EXISTS tickets(run_id,step,text)")
        row = db.execute("INSERT INTO tickets VALUES(?,?,?)", (run, step, text))
        return {"ticket": row.lastrowid}
