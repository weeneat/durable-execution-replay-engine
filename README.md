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
