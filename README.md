# Durable execution and time-travel replay

Stop a worker after it creates a ticket but before it records the result. On restart the engine finds the durable ticket receipt, completes the missing event and continues. You can also branch a run, change its prompt or simulate a different tool result.

## Quick start

Run from this directory on Linux with Python 3.10+ and SQLite WAL support. No package installs, model server or API key are needed for the default mock.

```sh
./agentctl start demo
./agentctl trace demo
./agentctl resume demo
python3 -m unittest
```

For a visual trace, run `./agentctl serve` and open [Run history](http://127.0.0.1:8080/). Expand a run to see its steps, active latency, reported costs and differences from its parent. Stop the server with Ctrl-C.

Each start needs a new ID. The default mock makes ten decisions including the final answer. See [design](docs/DESIGN.md) and [evidence](docs/RESUME.md).

## Verify the build

```sh
python3 -m unittest discover -v
python3 -m unittest -v tests.loopback
./bench.sh
```

Local results at `4973653` with Python 3.14.4 and SQLite 3.46.1 passed 34 default tests and four loopback tests. [Measurements and limits](docs/PERFORMANCE.md) include the [raw run](docs/results/4973653.json).

| Acceptance case | Observed |
|---|---|
| `./bench.sh crashes` | 50/50 ten-decision runs completed after 150 SIGKILLs. Exactly 200 expected local ticket writes |
| `./bench.sh replay` | Nine-step cursor reconstruction took 0.311 ms median and 0.330 ms maximum across five samples. Live mock usage fell from 120 to 30 tokens |
| `./bench.sh memory` | 100 parked approvals. Peak sampled server RSS was 27.22 MB, up 76 KiB from warm-up |

The benchmark isolates each run under `.bench/` and exits nonzero for failed targets. The memory case needs loopback sockets and Linux /proc. No remote calls are made.

## Architecture

```text
agentctl or loopback POST
          |
          v
   per-run file lock      SQLite WAL (FULL sync) <--- GET / inspector
          |                     ^     |
          v                     |     | ordered events
   runtime cursor <-------------+-----+
          |                     |
          +-- mock / HTTP ------+ request, result, retry, pause
          +-- echo / ticket ----+ dispatch, result, terminal state
                   |
                   +-- ticket + keyed receipt in one transaction

fork(parent, K) --> new start + complete prefix --> live child cursor
```

The event sequence counts checkpoints. The logical step counts model decisions, including the final answer. Only completed actions advance the history. A second resume of a terminal run reconstructs its answer from disk. Use `./agentctl --db work.sqlite start example` to select another database and supply the same global option to subsequent commands. The default is `agent.sqlite`.

A ticket and its SHA-256 receipt share one SQLite transaction. External systems would need their own idempotency support. The tests cover process death on local storage. They do not establish power-loss safety.

Run `python3 -m unittest tests.test_engine.Engine.test_kill` to kill three sacrificial workers inside and after a ticket write and after a model completion. Keep the database, WAL and lock paths together. Never remove locks while workers run.

## Budgets and providers

`./agentctl start retry --faults 429 500 --steps 1` injects unbilled errors. Defaults are 10,000 tokens and 100,000 µUSD at 1 µUSD/token. Change with `--tokens`, `--micros` and `--price`.

Each mock completion uses ten synthetic tokens. `--steps` sets the mock length and the maximum number of decisions for HTTP. Consecutive identical tool calls stop a run. A 429 or 5xx permits up to three retries with persisted randomized delays.

Try the optional chat completions adapter with `./agentctl start live --endpoint http://127.0.0.1:8081/v1/chat/completions --model local --prompt 'Say hello' --reserve 4096`. Use a trusted endpoint without query parameters. HTTPS sends AGENT_API_KEY if set. Only use a trusted database. No credentials belong in prompts or URLs. The model must return JSON as instructed and usage.total_tokens. The per-request total reservation assumes at most one input token per UTF-8 byte plus 128 framing tokens, max_tokens compliance, unbilled error statuses and a conservative upper-bound price. Set provider-side limits for real money. Invalid usage, ambiguous transport failure or restart on an outstanding HTTP request stops the run. Actual external charges in these cases are unknown.

## Approval and delayed starts

`./agentctl start review --approval --steps 3` exits at step 1. Use `./agentctl approve review --step 1` or start `./agentctl serve` and POST JSON with curl.

```sh
curl -H 'Content-Type: application/json' -d '{"run":"review","step":1}' http://127.0.0.1:8080/approve
```

HTTP model tickets always need approval. For delayed starts use `--sleep 60`, then call resume after 60 seconds (or POST just the run ID to /resume). No scheduler runs in the background. The serial server is for a trusted single-user machine. It accepts unauthenticated loopback commands. Run `python3 -m unittest tests.loopback` for real socket checks.

## Time travel

```sh
./agentctl start original --steps 12
./agentctl fork original --step 9 --child edit --override-prompt revised
./agentctl diff original edit
./agentctl fork original --step 1 --override-output preview
```

Step K is zero-based. The child inherits complete decisions before K and reuses their messages without new charges. A prompt override changes future requests. A string output override simulates the tool at K and skips its effect. Later live decisions can create new tickets. At the completed end there is no suffix. Omit --child to generate an ID. Diff compares tool names and results only.
