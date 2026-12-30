import json
from collections import defaultdict
from html import escape

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Run history</title><main><h1>Run history</h1>"""
EDGE = ('<svg width="24" height="22" aria-hidden="true">'
        '<path d="M3 0V9Q3 16 10 16H22" stroke="currentColor" fill="none"/></svg>')


def render(db):
    runs, children = defaultdict(list), defaultdict(list)
    sql = """SELECT run_id,parent_run_id,step,kind,payload,token_usage,latency_ms,micros
             FROM events ORDER BY run_id,seq"""
    for name, parent, step, kind, body, tokens, ms, cost in db.execute(sql):
        if kind == "RunStarted":
            children[parent].append(name)
        runs[name].append((step, kind, json.loads(body), tokens, ms, cost))
    parts = [PAGE, f"<p>{len(runs)} trajectories · Expand a run to inspect its steps</p>"]
    stack = [(name, 0) for name in reversed(children[None])]
    while stack:
        name, depth = stack.pop()
        events = runs[name]
        fork = events[0][2].get("fork_step", 0)
        branch = f"{EDGE}Fork at {int(fork)} · " if depth else ""
        parts.append(f'<details style="margin-left:{depth * 22}px"><summary>'
                     f'{branch}<strong>{escape(name)}</strong> <span>{escape(events[-1][1])}</span></summary>')
        parts.append("</details>")
        stack.extend((child, depth + 1) for child in reversed(children[name]))
    return "".join(parts) + "</main></html>"
