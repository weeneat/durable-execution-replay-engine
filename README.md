# Durable agent

Run from this directory with Python 3.10+ on Linux.

```sh
./agentctl start demo
./agentctl trace demo
./agentctl resume demo
python3 -m unittest
```

Each start needs a new ID. The default mock makes ten decisions including the final answer. See [design](docs/DESIGN.md) and [evidence](docs/RESUME.md).

Run `python3 -m unittest tests.test_engine.Engine.test_kill` to kill three sacrificial workers inside and after a ticket write and after a model completion. Keep the database, WAL and lock paths together. Never remove locks while workers run.

`./agentctl start retry --faults 429 500 --steps 1` injects unbilled errors. Defaults are 10,000 tokens and 100,000 µUSD at 1 µUSD/token. Change with `--tokens`, `--micros` and `--price`.

Optional chat completions adapter: `./agentctl start live --endpoint http://127.0.0.1:8081/v1/chat/completions --model local --prompt 'Say hello' --reserve 4096`. Use a trusted endpoint without query parameters. HTTPS sends AGENT_API_KEY if set. Only use a trusted database. No credentials belong in prompts or URLs. The model must return JSON as instructed and usage.total_tokens. The per-request total reservation assumes at most one input token per UTF-8 byte plus 128 framing tokens, max_tokens compliance, unbilled error statuses and a conservative upper-bound price. Set provider-side limits for real money. Invalid usage, ambiguous transport failure or restart on an outstanding HTTP request stops the run. Actual external charges in these cases are unknown.

`./agentctl start review --approval --steps 3` exits at step 1. Use `./agentctl approve review --step 1` or start `./agentctl serve` and POST JSON with curl.

```sh
curl -H 'Content-Type: application/json' -d '{"run":"review","step":1}' http://127.0.0.1:8080/approve
```

HTTP model tickets always need approval. For delayed starts use `--sleep 60`, then call resume after 60 seconds (or POST just the run ID to /resume). No scheduler runs in the background. The serial server is for a trusted single-user machine. It accepts unauthenticated loopback commands. Run `python3 -m unittest tests.loopback` for real socket checks.

```sh
./agentctl start original --steps 12
./agentctl fork original --step 9 --child edit --override-prompt revised
./agentctl diff original edit
./agentctl fork original --step 1 --override-output preview
```

Step K is zero-based. The child inherits complete decisions before K and reuses their messages without new charges. A prompt override changes future requests. A string output override simulates the tool at K and skips its effect. Later live decisions can create new tickets. At the completed end there is no suffix. Omit --child to generate an ID. Diff compares tool names and results only.
