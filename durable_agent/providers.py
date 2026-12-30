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
