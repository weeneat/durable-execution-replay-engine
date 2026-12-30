# Durable execution and time-travel replay engine

## Demonstrated work

Pending verification.

## Targets

50 crash trials, 75% mock token savings, sub-5 ms replay and a parked server below 30 MB. See DESIGN for denominators.

## Skills

Evidence follows implementation.

## Evidence log

- 2026-12-30 [W1-01a](perf/001-wal.md) Opened a file-backed WAL with FULL synchronization and rejected memory databases. `tests.test_engine.Engine.test_wal` passed, 1 total. Local fixture median 5.9303 ms including setup.
