# Acceptance measurements

All three workloads passed on 2026-12-30 at code revision `4973653f68c2956ad0a60744a5245d69a1128679`. The [raw record](results/4973653.json) contains every sample from `all-38eq_pe1`. Reproduce with `./bench.sh` from the repository root. Each invocation creates a new directory in `.bench/` on the project filesystem. Named runs have separate directories. Keep enough space for the SQLite files and small lock files.

The workload used CPython 3.14.4, SQLite 3.46.1 with WAL and FULL synchronization, Linux 7.0.0-48-generic, i7-10750H, affinity 0–11, ext4 on NVMe, no artificial cap or CPU pinning. The [capacity estimate](DESIGN.md) records available resources and swap pressure. These are local measurements. The target laptop profile in the brief is smaller. No GPU or live model was used.

## Death and recovery

Before receipts, a repeated call to the same ticket step created tickets 1 and 2. After the [ledger change](perf/007-receipts.md), retry returns the original identifier. The acceptance workload uses seed 7301. Each of 50 fresh databases ran ten decisions. Three workers per database killed themselves with SIGKILL just before distinct event appends selected from sequences 1–39. The parent checked the exit signal and reopened the database. Together the samples covered all 39 boundaries. A separate [transaction test](perf/009-kill.md) killed the worker between the ticket and receipt inserts.

All 50 runs reached the expected answer. Each produced ten ordered completions, ticket IDs 1–4 and the exact expected text at steps 1, 3, 5 and 7. There were 200 actual ticket rows, zero missing or duplicate rows. A separate offline check of all 50 databases verified SQLite integrity, 40 contiguous events per run, each payload hash and four receipts. Time from initial setup through last resume, including subprocess startup and excluding final validation, ranged from 139.20 to 215.23 ms with a 183.50 ms median.

This exercises local process death. The mock can recompute an unpublished decision. A paid remote service may already have acted on a request when the process dies. The HTTP adapter fails a run with an unresolved request on recovery. Disk power failure and arbitrary external side effects remain unverified.

## Prefix replay and live rerun

Five serial comparisons used a completed 12-decision mock parent and a fresh child per trial. Each full comparison run started from an empty conversation. Its RunStarted was committed before timing. Each child cloned steps 0–8 and ran steps 9–11. A counting provider checked calls and charges. Validation checked exact prefix messages, live responses, two expected echoes and the final answer. Same process, open connection, warm page cache, fixed order with full rerun first.

| Operation in milliseconds | Minimum | Median | Maximum |
|---|---:|---:|---:|
| Full execution after start | 30.520 | 32.100 | 40.278 |
| Transactional prefix copy | 1.589 | 1.609 | 1.698 |
| Cursor reconstruction alone | 0.310 | 0.311 | 0.330 |
| Child resume including another reconstruction | 6.889 | 7.616 | 8.470 |

The 5 ms target applies to the cursor. A normal fork plus resume took 9.314 ms median across paired sums. The isolated cursor probe is excluded from that sum. The ideal number of new model calls for an unchanged nine-decision prefix is zero. The three remaining decisions cost 30 tokens at ten synthetic tokens per decision. Measured usage matched this practical minimum, 75% below the 120-token rerun. Real prompts, model outputs and prices vary. Child prompts still carry the history.

## Parked memory

The harness started a separate loopback CLI daemon, warmed it with one completed request, then issued 100 sequential resume requests on approval-gated runs. It verified all 100 persisted pauses independently. Sampled Linux VmRSS after 0, 25, 50, 75 and 100 pauses was 26,504, 26,552, 26,560, 26,564 and 26,580 KiB. The largest of 101 readings was 27,217,920 bytes, 76 KiB above warm-up. Both the 30,000,000-byte ceiling and the 2 MiB growth allowance passed.

No worker is retained per parked run. The measured server includes interpreter, modules and SQLite cache. It excludes the client, kernel page cache and short-lived peaks between samples. The main database after the run occupied 151,552 bytes for 804 events including the warm-up. Rendering the complete trace, very large payloads or contacting HTTPS providers can require additional memory.

## Where time goes

The numbered [evidence log](RESUME.md) links 39 focused studies. They include test fixtures and separate allocation and profiling passes. Only same-work comparisons support timing comparisons. The focused reports used /proc/self/io under sandbox ptrace restrictions. For a separate syscall measurement with tracing allowed, run `strace -f -c ./agentctl --db fresh.sqlite start sample` on a new database, then repeat with `resume sample`. Both printed the same answer.

| Process including shell and Python startup | Total calls | fdatasync | pwrite64 | fcntl | flock |
|---|---:|---:|---:|---:|---:|
| [Fresh execution](results/start.txt) | 2279 | 57 | 226 | 343 | 1 |
| [Terminal replay](results/resume.txt) | 1676 | 0 | 8 | 42 | 1 |

Terminal replay skips provider calls and event commits. SQLite can still write supporting files. Per-event synchronization is the main recurring cost of live mock runs. Batching would move the durable boundary. The implementation keeps individual commits, linear replay and prefix copies for this workload. Large histories would warrant measuring snapshots and paginated display.

## Review and negative controls

`python3 -m unittest discover -v` passed 34 tests. `python3 -m unittest -v tests.loopback` passed four real socket tests including a stub chat server. No skips. The harness rejected an unknown case and an incomplete result. A simulated wrong echo in both compared runs failed the independent output check. Isolated mutations also exposed duplicate writes, stale approvals, accidental rebilling, event replacement and reordered HTTP inputs. The first complete run at `8f29925` also passed with a 0.317 ms maximum cursor time and 26,740 KiB peak sampled RSS. Subsequent work strengthened validation and separated request handling from dispatch. Differences between runs are too small to infer a trend.
