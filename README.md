# Durable agent

Run from this directory with Python 3.10+ on Linux.

```sh
./agentctl start demo
./agentctl trace demo
./agentctl resume demo
python3 -m unittest
```

Each start needs a new ID. The default mock makes ten decisions including the final answer. See [design](docs/DESIGN.md) and [evidence](docs/RESUME.md).
