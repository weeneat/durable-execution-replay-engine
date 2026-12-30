# Build a durable agent, one commit at a time

A worker creates a ticket and dies before it can record the result. What fact must survive so the next worker can decide whether to try again?

Start with [the contract](001-0c650800c897.md). Read through chapter 010 to reconstruct that failure, or use [the complete worked example](SYSTEM.md) to orient yourself first. Follow the linked sequence below for the implementation. Each chapter gives the parent, a trace, evidence, an experiment and two questions with answers.

## Scope and progress

Pinned through `a5bcfa73708bb9b0cdf660a45eef4f10c956281e`. All 41 reachable commits in reverse topological order, one parent per commit after the root. All 41 chapters are complete. No unfinished revision.

The repository had no staged or unstaged implementation changes at inspection. The untracked input brief `01_agentic_durable_execution_replay_engine.pdf` is outside the Git history. This guide is separate, uncommitted material.

## How to read the evidence

Line numbers refer to the chapter revision unless a parent or later revision is named. To recover those exact lines from the repository root, try `git show 1a31ef7:durable_agent/store.py | nl -ba`. Use `git diff 486336e 1a31ef7 -- durable_agent/store.py` to see only that transition. Measurements come from the historical reports and include fixture overhead where indicated. Design alternatives and counterexamples are teaching analysis unless attributed to a recorded decision.

## Verification during this walkthrough

I reran the focused test named in each of the 39 historical performance reports using fresh exports of the matching code revisions. All 39 invocations passed, including the four loopback cases. Some revisions deliberately reuse an earlier test. I also checked the CLI examples and expected failures, recalculated the paired median from committed samples and ran both examples in [SYSTEM.md](SYSTEM.md). The published performance numbers remain historical. These checks did not repeat the full 50-trial benchmark or call an external model.

## Isolated experiments

The commands use Linux, Python 3.10+ and Git. Read the indicated snapshot first. Define the following helper in Bash or Zsh at the repository root. Each invocation exports only tracked files into a fresh temporary directory, runs one command there, then removes its own directory. Use a single `sh -c '...'` for multiple commands that need the same database. The helper isolates files only. Review code before running it. Socket labs require local loopback access. Crash labs terminate their own disposable subprocesses.

```sh
study() (
    set -eu
    revision=$(git rev-parse --verify "$1^{commit}")
    shift
    folder=$(mktemp -d)
    trap 'rm -rf -- "$folder"' EXIT
    git archive --output="$folder/source.tar" "$revision"
    tar -xf "$folder/source.tar" -C "$folder"
    cd "$folder"
    "$@"
)
```

## Reading order


### From an empty repository to a running agent

- [001 · docs: map the brief to six runnable milestones (PLAN)](001-0c650800c897.md) — `0c650800c897a18cfeb32e4272cc86a917140c05`
- [002 · store: require file-backed WAL and full sync (W1-01a)](002-486336eefe8b.md) — `486336eefe8b74e250b8b72c27badea231a4bbc9`
- [003 · store: append typed events and verify ordered history (W1-01b)](003-1a31ef7c4b06.md) — `1a31ef7c4b06212023bf1c9681ede3ef6d1ab8ab`
- [004 · tools: drive reads and ticket writes with deterministic decisions (W1-02a)](004-0dc21244e6f2.md) — `0dc21244e6f28bb63986dd82458955e4552d6978`
- [005 · runtime: fold persisted events into a message cursor (W1-02b)](005-0b7b54908935.md) — `0b7b54908935b079dc491b524c9b8a44946b625d`
- [006 · runtime: checkpoint model and tool transitions through final answer (W1-02c)](006-1aa59112b8c7.md) — `1aa59112b8c7a88de392d141e203fa0296b27ce3`
- [007 · cli: start inspect and resume mock workflows (W1-03)](007-61e4add0b02b.md) — `61e4add0b02b7b936af5ab10c45bf4031a92039c`

### Surviving process death

- [008 · ledger: commit tickets and keyed receipts atomically (W2-01a)](008-6fe5afe9bf38.md) — `6fe5afe9bf38ebf461e10aa78839c54c1b790dd9`
- [009 · runtime: serialize live execution per run with a process lock (W2-01b)](009-6396d47ea6e7.md) — `6396d47ea6e72001be185a9c77256eb59ab38f5e`
- [010 · chaos: verify SIGKILL recovery across ticket publication (W2-02)](010-0a7d163549df.md) — `0a7d163549df9152949df747c5502f64cabb470d`

### Budgets, retries and the model boundary

- [011 · runtime: check token and microdollar ceilings before each request (W3-01a)](011-e68df31e2399.md) — `e68df31e23996ac7198526a7c906022493867cfd`
- [012 · runtime: halt repeated calls and reject invalid model responses (W3-01b)](012-3c66bd38871a.md) — `3c66bd38871a12e06854dc49d1f80ef538ebfa2f`
- [013 · runtime: persist retry counts and jittered deadlines (W3-02a)](013-6616b7df2dcf.md) — `6616b7df2dcf65bc20fa49b4ef73254644ea1be9`
- [014 · cli: expose budgets and fault injection with bounded retries (W3-02b)](014-41b777be510f.md) — `41b777be510f3187aaa93e6b87ff31c2ed1b9da3`
- [015 · providers: add a bounded chat completions HTTP adapter (W3-03a)](015-e0d536e37adc.md) — `e0d536e37adca1c06058a302083a0c5f8a69b89b`
- [016 · runtime: select HTTP explicitly and fail closed on ambiguous recovery (W3-03b)](016-0649459ed549.md) — `0649459ed549df94a59c73852cedb9b67ba42938`

### Parking work and resuming it over HTTP

- [017 · approval: gate ticket mutations on durable step-specific consent (W4-01)](017-60e0caa06131.md) — `60e0caa06131aaa2087fe2315536f9ae8ee81979`
- [018 · runtime: suspend until a persisted start deadline (W4-02)](018-5fc9c00ae4d1.md) — `5fc9c00ae4d14e568949e30219b4c6e0d4464cfa`
- [019 · server: dispatch typed JSON approvals and resumes (W4-03a)](019-28a6f394473d.md) — `28a6f394473d08129eca3a5c6784cd7539f9ad2f`
- [020 · server: expose loopback approval and resume commands (W4-03b)](020-86409cb61449.md) — `86409cb61449aeaa16c8ab39651cb1cdee0bfa2d`
- [021 · tests: exercise chat transport with a loopback model (W4-03c)](021-7f625f63244e.md) — `7f625f63244ec10ef5f60c4fd1cadc32b141e140`

### Branching and comparing trajectories

- [022 · branch: copy complete prefixes and charge live decisions only (W5-01)](022-4dcac0c4570c.md) — `4dcac0c4570c422ff20eb4dea782fea750a75126`
- [023 · branch: run prompt and simulated tool overrides from the CLI (W5-02a)](023-8877e573e73c.md) — `8877e573e73c59134f69950e87f17224144928b8`
- [024 · ui: render escaped run ancestry with SVG connectors (W5-02b)](024-0016b1fe3a0d.md) — `0016b1fe3a0d65ef44b94b3c79faa8f98c762970`
- [025 · ui: compare tool outputs by logical step (W5-02c)](025-b7ecc50044da.md) — `b7ecc50044da5c65e1c8e602e0281e2a9ae1b318`
- [026 · cli: show parent and child tool differences as JSON (W5-02d)](026-7a6cea5103a9.md) — `7a6cea5103a9c43da5292cdf0b8f5c43e8294b0a`

### Reading the trace in a browser

- [027 · ui: display cached steps and active latency waterfalls (W6-01a)](027-4e9facce4f41.md) — `4e9facce4f41a9f5166e77cdaca5b5203c0d2142`
- [028 · server: serve the trace inspector with live usage and terminal results (W6-01b)](028-39a2570bbbf6.md) — `39a2570bbbf69bf19db1fa7c0a7889bda40d0a36`

### Building an acceptance harness

- [029 · bench: verify seeded crash recovery against actual ticket rows (W6-02a)](029-d4cbf3a614b7.md) — `d4cbf3a614b7e2303845c46cd234b24e1aaaf6cc`
- [030 · bench: isolate prefix replay and count mock token savings (W6-02b)](030-4f95193b01b5.md) — `4f95193b01b5d5c85052dd7051688e84f97b863c`
- [031 · bench: sample standalone server RSS across parked approvals (W6-02c)](031-1d9067e79de9.md) — `1d9067e79de9a4c7721c2750e57e0178ac3ed5a7`
- [032 · bench: reject incomplete workloads and missed thresholds (W6-02d)](032-601fbb4aaa14.md) — `601fbb4aaa14af884e0e820994585cb1dd2fcf0d`
- [033 · bench: run named or complete acceptance with isolated JSON evidence (W6-02e)](033-0289f78c50ab.md) — `0289f78c50ab29a6f7390f5df81ac400526cf0a5`

### Repairing assumptions and separating transitions

- [034 · store: version the schema and block event replacement (W6-03a)](034-90b849606f00.md) — `90b849606f0015cace9898a5d629e9c48f6f4d20`
- [035 · providers: preserve request bytes on replay and account for invalid answers (W6-03b)](035-91552b2ee87d.md) — `91552b2ee87d95e1825041b0fc6e935013566f8e`
- [036 · runtime: enforce remote approval and reject unsafe action data (W6-03c)](036-8f29925f3cc6.md) — `8f29925f3cc6961006f4fa950d142f7570d59fa5`
- [037 · runtime: reserve branch metadata and bound accounting inputs (W6-03d)](037-0f3fa6fea658.md) — `0f3fa6fea65872e7101eaa42014d32815c4996f0`
- [038 · bench: verify live outputs and receipt order against independent expectations (W6-03e)](038-3144b7eea875.md) — `3144b7eea8751745670be58b38a5b78e31cd8a72`
- [039 · runtime: isolate completion retries and retain failed call latency (W6-04a)](039-89a0fdc16eb8.md) — `89a0fdc16eb834a026c1ecb63099a0d39a8d0609`
- [040 · runtime: validate recovered dispatch against the recorded decision (W6-04b)](040-4973653f68c2.md) — `4973653f68c2956ad0a60744a5245d69a1128679`

### Publishing the evidence

- [041 · docs: publish verified recovery replay and memory measurements (W6-05)](041-a5bcfa73708b.md) — `a5bcfa73708bb9b0cdf660a45eef4f10c956281e`
