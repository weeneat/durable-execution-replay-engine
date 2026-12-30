import json
from collections import defaultdict
from html import escape

PAGE = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
*{box-sizing:border-box}body{background:#f6f5f1;color:#163733;font:16px/1.5 system-ui;margin:0}
main{padding:4vw;max-width:1050px;margin:auto}h1{letter-spacing:-.05em;margin:0;font-size:40px}
p{color:#556869}details{border:1px solid #cedbd7;border-radius:10px;padding:16px;margin-top:10px;
background:white;overflow-wrap:anywhere;box-shadow:0 1px 3px #264b4210}summary{cursor:pointer}summary:hover{color:#007365}
strong,del,ins{font:14px/1.6 monospace}span,ins{color:#046358;background:#e1f6ec;padding:4px 8px}
span{border-radius:6px;font-size:13px}del{color:#8c392c;background:#fff0eb;padding:4px 8px}
section{overflow:auto}table{border-collapse:collapse;min-width:550px;width:100%;font-size:14px}
td,th{text-align:left;padding:8px 6px;border-bottom:1px solid #dfebe7}td:last-child{width:32%}td{font-variant-numeric:tabular-nums}
tr.cached{color:#65767e;background:#f2f6f7}td svg{width:100%;height:10px;fill:#008375;background:#e0ece8;border-radius:3px}
</style>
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
        live = [event for event in events if event[0] >= fork]
        tokens = sum(event[3] or 0 for event in live)
        micros = sum(event[5] or 0 for event in live)
        parts.append(f"<p>Live usage · {tokens} tokens · {micros} µUSD</p>")
        if events[-1][1] in ("RunFailed", "RunCompleted", "ApprovalPaused", "TimerPaused"):
            result = escape(json.dumps(events[-1][2], ensure_ascii=False))
            parts.append(f"<code>{result}</code>")
        parts.extend(waterfall(events, fork))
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
    outputs = {}
    sql = """SELECT run_id,step,payload FROM events
             WHERE run_id IN (?,?) AND kind IN ('RunStarted','ToolCompleted')"""
    for run, step, payload in db.execute(sql, (before, after)):
        outputs.setdefault(run, {})
        if step >= 0:
            outputs[run][step] = tool(json.loads(payload))
    if before not in outputs or after not in outputs:
        raise ValueError("Unknown trajectory")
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


def waterfall(events, fork):
    rows = defaultdict(list)
    for step, kind, body, tokens, ms, cost in events:
        if step >= 0:
            rows[step].append((body.get("name", kind), tokens or 0, ms or 0, cost or 0))
    total = sum(ms or 0 for *_, ms, _ in events) or 1
    start = 0
    yield ("<section><table><tr><th>Step<th>Last event / tool<th>Tokens<th>µUSD"
           "<th>ms<th>Active time</tr>")
    for step, calls in rows.items():
        label = escape(str(calls[-1][0]))
        tokens = sum(call[1] for call in calls)
        elapsed = sum(call[2] for call in calls)
        cost = sum(call[3] for call in calls)
        tag = "cached" if step < fork else ""
        yield (f'<tr class="{tag}"><td>{step} {tag}<td>{label}<td>{tokens}<td>{cost}'
               f'<td>{elapsed:.3f}<td><svg aria-hidden="true">'
               f'<rect x="{100 * start / total}%" width="{100 * elapsed / total}%" '
               'height="10" rx="3"/></svg></tr>')
        start += elapsed
    yield "</table></section>"
