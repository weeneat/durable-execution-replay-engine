from .store import canonical, digest

MUTATING = {"echo": False, "ticket": True}


def key(run, step, name, args):
    return digest(canonical([run, step, name, args]))


def invoke(db, run, step, name, args):
    text = args["text"]
    if not MUTATING[name]:
        return text
    with db:
        identity = key(run, step, name, args)
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY, ticket)")
        cached = db.execute("SELECT ticket FROM receipts WHERE id=?", (identity,))
        if previous := cached.fetchone():
            return {"ticket": previous[0]}
        db.execute("CREATE TABLE IF NOT EXISTS tickets(run_id,step,text)")
        row = db.execute("INSERT INTO tickets VALUES(?,?,?)", (run, step, text))
        db.execute("INSERT INTO receipts VALUES(?,?)", (identity, row.lastrowid))
        return {"ticket": row.lastrowid}


def valid_text(text):
    if not isinstance(text, str):
        return False
    try:
        text.encode("utf-8")
        return True
    except UnicodeEncodeError:
        return False


def valid(action):
    if not isinstance(action, dict):
        return False
    if set(action) == {"answer"}:
        return valid_text(action["answer"])
    args = action.get("args")
    return (set(action) == {"name", "args"} and isinstance(action["name"], str)
            and action["name"] in MUTATING and isinstance(args, dict)
            and set(args) == {"text"} and valid_text(args["text"]))
