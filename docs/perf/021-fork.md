# W5-01 · fork

Forked a 12-decision parent at 9 and billed 30 instead of 120 mock tokens. Invalid step 13 rolled back. Counting cached completions in a scratch copy failed the 30-token assertion. One write transaction re-encodes O(prefix bytes) with per-row index maintenance. The fixture includes full parent, suffix and failed copy.

Base `7f625f6`. Full discovery passed 19 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_fork`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [50.8992, 55.9846, 52.4783, 53.4323, 52.844].

Ideal harness floor proxy 0.0128 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 50.8992 ms (best complete sample). Current median 52.844 ms,
1.9448 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 180281 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [19, 312] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 39.502, <method 'execute' of 'sqlite3.Connection' objects> 4.302, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.547.
dis of `durable_agent.branch.fork` found 165 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_NONE, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL_KW, FOR_ITER_GEN. Static counts do not measure execution frequency.
