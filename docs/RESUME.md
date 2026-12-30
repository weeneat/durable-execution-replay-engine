# Durable execution and time-travel replay engine

## Demonstrated work

- Built a Python agent runtime with SQLite WAL event sourcing and SHA-256 receipts. Recovered 50/50 workflows after 150 SIGKILLs with zero duplicate local tickets across 200 expected writes.
- Implemented time-travel forks and deterministic replay. Reconstructed nine cached decisions in 0.311 ms median across five samples and cut billed mock tokens 75% on a 12-step workflow.
- Added durable approval gates, retry deadlines and a loopback SVG inspector. Parked 100 runs with 27.22 MB peak sampled server RSS.

[Acceptance evidence](PERFORMANCE.md) · [Raw measurements](results/4973653.json)

## Targets

50 crash trials, 75% mock token savings, sub-5 ms replay and a parked server below 30 MB. See DESIGN for denominators.

## Skills

Python standard library, SQLite WAL transactions and migration, event sourcing, Linux advisory locking, fault injection, raw HTTP, JSON, HTML/SVG, profiling and test design. W1–W2 cover storage and recovery, W3–W4 cover reliability and control, W5–W6 cover branching, inspection and qualification.

## Evidence log

- 2026-12-30 [W1-01a](perf/001-wal.md) Opened a file-backed WAL with FULL synchronization and rejected memory databases. `tests.test_engine.Engine.test_wal` passed, 1 total. Local fixture median 5.9303 ms including setup.

- 2026-12-30 [W1-01b](perf/002-history.md) Detected a sequence gap and rejected duplicate starts and deletes. `tests.test_engine.Engine.test_log` passed, 2 total. Local fixture median 7.3447 ms including setup.

- 2026-12-30 [W1-02a](perf/003-mock.md) Executed four ticket mutations, five echoes and a final mock answer. `tests.test_engine.Engine.test_tools` passed, 3 total. Local fixture median 9.2756 ms including setup.

- 2026-12-30 [W1-02b](perf/004-cursor.md) Reconstructed a tool result of zero and the next logical step from three events. `tests.test_engine.Engine.test_cursor` passed, 4 total. Local fixture median 7.7256 ms including setup.

- 2026-12-30 [W1-02c](perf/005-react.md) Completed ten decisions and reread all 40 events without calling the provider again. `tests.test_engine.Engine.test_run` passed, 5 total. Local fixture median 34.6078 ms including setup.

- 2026-12-30 [W1-03](perf/006-cli.md) Ran a one-decision command and rejected a zero-length run. `tests.test_engine.Engine.test_cli` passed, 6 total. Local fixture median 116.6314 ms including setup.

- 2026-12-30 [W2-01a](perf/007-receipts.md) Deduplicated reordered nested arguments and allowed a distinct step. `tests.test_engine.Engine.test_receipt` passed, 7 total. Local fixture median 7.0578 ms including setup.

- 2026-12-30 [W2-01b](perf/008-owner.md) Rejected a concurrent resume in the middle of a provider call and released ownership on return. `tests.test_engine.Engine.test_owner` passed, 8 total. Local fixture median 8.6793 ms including setup.

- 2026-12-30 [W2-02](perf/009-kill.md) Recovered one workflow after three confirmed process deaths and a terminal reread. `tests.test_engine.Engine.test_kill` passed, 9 total. Local fixture median 156.3225 ms including setup.

- 2026-12-30 [W3-01a](perf/010-limits.md) Stopped unaffordable requests before provider entry and reconstructed exact charges. `tests.test_engine.Engine.test_limits` passed, 10 total. Local fixture median 15.5142 ms including setup.

- 2026-12-30 [W3-01b](perf/011-cycles.md) Prevented consecutive identical effects and rejected malformed actions and out-of-contract usage. `tests.test_engine.Engine.test_loop` passed, 11 total. Local fixture median 16.5687 ms including setup.

- 2026-12-30 [W3-02a](perf/012-retry.md) Resumed the same persisted deadline after interruption and doubled the jitter interval on 429 then 500. `tests.test_engine.Engine.test_retry` passed, 12 total. Local fixture median 12.0913 ms including setup.

- 2026-12-30 [W3-02b](perf/013-exhaust.md) Capped 503 responses at four attempts and stopped immediately on 400. `tests.test_engine.Engine.test_exhaust` passed, 13 total. Local fixture median 14.3074 ms including setup.

- 2026-12-30 [W3-03a](perf/014-chat.md) Issued a mock HTTP POST, surfaced 429, closed the connection and rejected nonlocal plaintext. `tests.test_engine.Engine.test_chat` passed, 14 total. Local fixture median 6.6976 ms including setup.

- 2026-12-30 [W3-03b](perf/015-uncertain.md) Stopped an uncertain HTTP checkpoint without issuing a second request and made a timeout terminal. `tests.test_engine.Engine.test_uncertain` passed, 15 total. Local fixture median 10.2549 ms including setup.

- 2026-12-30 [W4-01](perf/016-approval.md) Paused before mutation, committed one approved ticket and rejected stale consent at the next gate. `tests.test_engine.Engine.test_approval` passed, 16 total. Local fixture median 18.5114 ms including setup.

- 2026-12-30 [W4-02](perf/017-timer.md) Parked a run before its first decision and fired exactly at its absolute deadline. `tests.test_engine.Engine.test_timer` passed, 17 total. Local fixture median 9.7132 ms including setup.

- 2026-12-30 [W4-03a](perf/018-submit.md) Resumed and approved a three-step workflow through the request dispatcher and rejected a Boolean step. `tests.test_engine.Engine.test_submit` passed, 18 total. Local fixture median 16.0435 ms including setup.

- 2026-12-30 [W4-03b](perf/019-webhook.md) Served three actual loopback requests, completing one approval and rejecting its replay with 409. `tests.loopback.Network.test_post` passed, 18 total. Local fixture median 20.167 ms including setup.

- 2026-12-30 [W4-03c](perf/020-local-model.md) Sent the exact prompt and history over loopback and checkpointed the stub response and 41 reported tokens. `tests.loopback.Network.test_provider` passed, 18 total. Local fixture median 10.4831 ms including setup.

- 2026-12-30 [W5-01](perf/021-fork.md) Forked a 12-decision parent at 9 and billed 30 instead of 120 mock tokens. `tests.test_engine.Engine.test_fork` passed, 19 total. Local fixture median 52.844 ms including setup.

- 2026-12-30 [W5-02a](perf/022-override.md) Substituted a simulated result on a paused branch without creating a ticket. `tests.test_engine.Engine.test_override` passed, 20 total. Local fixture median 18.7941 ms including setup.

- 2026-12-30 [W5-02b](perf/023-tree.md) Rendered a two-run parent and child in order and escaped markup in the ID. `tests.test_ui.Viewer.test_tree` passed, 21 total. Local fixture median 0.5744 ms including setup.

- 2026-12-30 [W5-02c](perf/024-diff.md) Exposed a child-only result in both structured and escaped HTML diffs. `tests.test_ui.Viewer.test_diff` passed, 22 total. Local fixture median 0.666 ms including setup.

- 2026-12-30 [W5-02d](perf/025-compare.md) Verified CLI start, fork and diff against one exact changed ticket. `tests.test_engine.Engine.test_compare` passed, 23 total. Local fixture median 191.8813 ms including setup.

- 2026-12-30 [W6-01a](perf/026-waterfall.md) Aggregated one step into five tokens, 18 microdollars and three milliseconds across two events. `tests.test_ui.Viewer.test_cost_and_latency` passed, 24 total. Local fixture median 0.5767 ms including setup.

- 2026-12-30 [W6-01b](perf/027-inspector.md) Served parent and child history over loopback with cached rows excluded from live totals, escaped script text and a 404 boundary. `tests.loopback.Network.test_page` passed, 24 total. Local fixture median 15.8083 ms including setup.

- 2026-12-30 [W6-02a](perf/028-chaos.md) Checked four ordered ticket writes and ten completed decisions after three seeded process kills in one workflow. `tests.test_engine.Engine.test_chaos` passed, 25 total. Local fixture median 211.5903 ms including setup.

- 2026-12-30 [W6-02b](perf/029-replay.md) Counted 12 actual mock completions on a fresh rerun versus three on the child. `tests.test_engine.Engine.test_replay_cost` passed, 26 total. Local fixture median 87.8967 ms including setup.

- 2026-12-30 [W6-02c](perf/030-rss.md) Sampled a standalone server after a warm-up and each of two HTTP suspensions, then checked both parked cursors on disk. `tests.loopback.Network.test_memory` passed, 26 total. Local fixture median 93.1287 ms including setup.

- 2026-12-30 [W6-02d](perf/031-thresholds.md) Rejected 5 ms at the strict boundary, 99 parked runs and 49 crash trials. `tests.test_engine.Engine.test_threshold` passed, 27 total. Local fixture median 5.8663 ms including setup.

- 2026-12-30 [W6-02e](perf/032-harness.md) Rejected an unknown command and recorded a failed empty replay workload. `tests.test_engine.Engine.test_harness` passed, 28 total. Local fixture median 66.4608 ms including setup.

- 2026-12-30 [W6-03a](perf/033-immutability.md) Closed an INSERT OR REPLACE bypass reproduced on the original update and delete triggers. `tests.test_engine.Engine.test_version` passed, 29 total. Local fixture median 11.7034 ms including setup.

- 2026-12-30 [W6-03b](perf/034-wire.md) Matched live and restored HTTP request bytes and counted reported usage even on missing choices. `tests.test_engine.Engine.test_wire` passed, 30 total. Local fixture median 10.8677 ms including setup.

- 2026-12-30 [W6-03c](perf/035-remote-guard.md) Required approval for HTTP tickets from the Python API and enforced the step ceiling across providers. `tests.test_engine.Engine.test_remote_guard` passed, 31 total. Local fixture median 18.4656 ms including setup.

- 2026-12-30 [W6-03d](perf/036-config.md) Rejected forged inherited usage and invalid budget inputs at the Python entry point. `tests.test_engine.Engine.test_raw_config` passed, 32 total. Local fixture median 12.5965 ms including setup.

- 2026-12-30 [W6-03e](perf/037-suffix.md) Caught identical wrong step-nine echoes in both the parent and fork using independently expected outputs. `tests.test_engine.Engine.test_bad_suffix` passed, 33 total. Local fixture median 93.0129 ms including setup.

- 2026-12-30 [W6-04a](perf/038-completion.md) Isolated one request transition and checked both HTTP statuses survive replay. `tests.test_engine.Engine.test_retry` passed, 33 total. Local fixture median 13.6207 ms including setup.

- 2026-12-30 [W6-04b](perf/039-dispatch.md) Rejected a mismatched dispatch before any ticket could be created. `tests.test_engine.Engine.test_dispatch_identity` passed, 34 total. Local fixture median 10.4996 ms including setup.

- 2026-12-30 [W6-05](PERFORMANCE.md) Verified revision 4973653 with 34 default and four loopback tests, plus all three acceptance workloads. Synthetic usage, local SQLite effects and sampled daemon RSS only.
