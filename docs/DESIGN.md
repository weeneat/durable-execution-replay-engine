# Durable execution and time travel

The five-page local brief sets six milestones. Start a 10-decision mock run, kill its worker, then resume by ID. Expect ten recorded completions and four tickets. A second resume must return the same answer without a new request or ticket. Inspect the run, branch before decision 4 with a new prompt and compare the resulting tools.

## Data flow

`./agentctl --db demo.sqlite start demo` creates a RunStarted checkpoint. The worker reads ordered events into a cursor (messages, pending work, counters, state). A decision starts with LlmRequested, ends in either a tool result or a final answer, and can span many events. A raw HTTP adapter or deterministic mock returns a JSON action. A registry routes local reads and mutations. The worker returns on approval or timer suspension. Another invocation restores the cursor. A loopback inspector reads snapshots and accepts explicit approvals.

Each events row carries run_id, parent_run_id, zero-based seq within the run, logical step (-1 for start), kind, canonical JSON payload, its SHA-256, token_usage, latency_ms and integer microdollars. A child gets its own start and copies completed decisions [0,K) in one transaction. Preserve historical outputs even when changing the next prompt. Copying costs O(prefix bytes) but makes a child self-contained. Linear replay costs O(history bytes), avoiding a separately synchronized mutable snapshot. Keep histories small. SQLite WAL and FULL sync favor durable checkpoints over batched throughput.

## Invariants and roadmap

Each milestone closes with the listed demo, failure check and review of its invariant. Letter suffixes split steps for review. See RESUME for progress and measurements.

| Step | Risk and enforcement | Acceptance demo |
|---|---|---|
| W1-01 store, W1-02 decisions, W1-03 CLI | I1 lost or reordered events. Primary key, immutable log, verified payload and ordered scan | start demo, inspect ten decisions, reject conflicting append |
| W2-01 ledger, W2-02 recovery | I2 crash or racing workers duplicate tickets. Serialize writers, commit effect and receipt together, check receipt before mutation | kill worker, resume twice, count exactly four writes and ten successes |
| W3-01 limits, W3-02 retry, W3-03 HTTP | I3 persisted ceilings, previous call and bounded attempts prevent runaway spend and cycles | inject 429/500, replay retry, exhaust budget and stop consecutive duplicate |
| W4-01 approval, W4-02 timer, W4-03 webhook | I4 stale consent or premature wake. Match pending step and absolute deadline on disk | exit, approve via CLI or HTTP, reject stale approval, test wake boundary |
| W5-01 fork, W5-02 overrides and diff | I5 off-by-one copy or parent edits. Validate complete steps and transact copy | fork 12 at 9, inspect changed suffix, reject missing prefix |
| W6-01 viewer, W6-02 acceptance | I6 unsafe display or misleading benchmarks. Escape HTML and check independent effects, charges and RSS | inspect SVG, run ./bench.sh, negative controls |

Acceptance targets are 50 seeded 10-step workflows with three confirmed SIGKILLs each and zero extra effects, 9-step replay under 5 ms and at least 75% fewer billed mock tokens, 100 suspended approvals with server RSS below 30,000,000 bytes and growth within 2 MiB after warm-up. Count a final answer as a decision. Measure clone separately. A paused run retains no worker. No claim about power loss, arbitrary remote exactly-once delivery, untrusted local access, distributed coordination or live API performance.

## Capacity before implementation

Linux x86-64 i7-10750H, affinity 0–11, 7801 MiB RAM, 45055 MiB swap (44358 used at inspection), ext4 NVMe with 73 GiB available. Root cgroup exposes no memory.max and user.slice says max. No artificial cap. CPython 3.14.4 with SQLite 3.46.1 and http.server showed 19876 KiB VmRSS on import. Estimate 2 MiB SQLite cache plus a few MiB for request and interpreter objects. At 5 rows × 1 KiB × 100 parked runs expect around 500 KiB logical storage plus indexes and WAL. Check actual RSS separately. Large prompts and rendering full histories can exceed these estimates.
