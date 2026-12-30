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
    stack = [(name, 0, None) for name in reversed(children[None])]
    while stack:
        name, depth, parent = stack.pop()
        events = runs[name]
        fork = events[0][2].get("fork_step", 0)
        branch = f"{EDGE}Fork at {int(fork)} from {escape(parent)} · " if depth else ""
        parts.append(f'<details style="margin-left:{depth * 22}px"><summary>'
                     f'{branch}<strong>{escape(name)}</strong> <span>{escape(events[-1][1])}</span></summary>')
        if depth:
            parts.extend(compare(runs[parent], events))
        parts.append("</details>")
        stack.extend((child, depth + 1, name) for child in reversed(children[name]))
    return "".join(parts) + "</main></html>"


def changes(before, after):
    edits = {}
    for step in sorted(before.keys() | after.keys()):
        if json.dumps(before.get(step), sort_keys=True) != json.dumps(after.get(step), sort_keys=True):
            edits[step] = {key: src[step] for key, src in
                           (("before", before), ("after", after)) if step in src}
    return edits


def tool(body):
    return {"name": body["name"], "output": body["output"]}


def diff(db, before, after):
    outputs = {before: {}, after: {}}
    sql = """SELECT run_id,step,payload FROM events
             WHERE run_id IN (?,?) AND kind='ToolCompleted'"""
    for run, step, payload in db.execute(sql, (before, after)):
        outputs[run][step] = tool(json.loads(payload))
    return changes(outputs[before], outputs[after])


def compare(parent, child):
    def results(events):
        return {s: tool(body) for s, k, body, *_ in events if k == "ToolCompleted"}

    for step, edit in changes(results(parent), results(child)).items():
        yield f"<p>Step {step} · tool change<br>"
        for side, tag in [("before", "del"), ("after", "ins")]:
            if side in edit:
                value = escape(json.dumps(edit[side], ensure_ascii=False))
                yield f"<{tag}>{side} {value}</{tag}><br>"
        yield "</p>"
