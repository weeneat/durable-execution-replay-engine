def mock(config, step, messages):
    prompt = config.get("prompt", "demo")
    if step + 1 >= config.get("steps", 10):
        action = {"answer": f"{prompt} ({len(messages)} messages)"}
    else:
        name = "ticket" if step in (1, 3, 5, 7) else "echo"
        action = {"name": name, "args": {"text": f"{prompt}/{step}"}}
    return action, 10


class Status(Exception):
    """An HTTP response without a billable completion."""


def chat(config, step, messages):
    import http.client
    import json
    import os
    from urllib.parse import urlsplit

    url = urlsplit(config["endpoint"])
    if not url.hostname or url.username or url.query or url.fragment:
        raise ValueError("expected a plain endpoint URL with host and path")
    secure = url.scheme == "https"
    if not secure and (url.scheme != "http" or url.hostname != "127.0.0.1"):
        raise ValueError("use HTTPS or local HTTP")
    headers = {"Content-Type": "application/json"}
    if secure and (key := os.getenv("AGENT_API_KEY")):
        headers["Authorization"] = "Bearer " + key
    instruction = ('Return JSON only. Choose {"answer":"..."} or '
                   '{"name":"echo","args":{"text":"..."}}. Use ticket instead '
                   'of echo to create a ticket. History follows the task.')
    content = config["prompt"] + "\n" + json.dumps(messages, sort_keys=True)
    remaining = config["reserve"] - len(content.encode()) - len(instruction) - 128
    if remaining <= 0:
        raise ValueError("request exceeds reservation")
    body = json.dumps(dict(model=config["model"], max_tokens=remaining, messages=[
        dict(role="system", content=instruction), dict(role="user", content=content)]))
    connection = http.client.HTTPSConnection if secure else http.client.HTTPConnection
    conn = connection(url.hostname, url.port, timeout=15)
    try:
        conn.request("POST", url.path, body, headers)
        response = conn.getresponse()
        if response.status != 200:
            raise Status(response.status)
        result = json.loads(response.read(1048576))
        usage = result["usage"]["total_tokens"]
        try:
            action = json.loads(result["choices"][0]["message"]["content"])
        except (IndexError, KeyError, TypeError, ValueError, RecursionError):
            action = None
        return action, usage
    except http.client.HTTPException as error:
        raise ValueError("invalid HTTP response") from error
    finally:
        conn.close()
