# W6-02d · thresholds

Rejected 5 ms at the strict boundary, 99 parked runs and 49 crash trials. Initially a missing samples key masked the short trial count, now checked first. Constant scalar checks plus a linear scan over effect counts. This exercises synthetic summaries only. Explicit checks stay active under optimized Python.

Base `1d9067e`. Full discovery passed 27 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_threshold`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [5.8366, 5.8663, 5.8386, 16.0714, 9.4742].

Ideal harness floor proxy 0.0124 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 5.8366 ms (best complete sample). Current median 5.8663 ms,
0.0297 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34348 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 25] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 2.765, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.668, <method 'close' of 'sqlite3.Connection' objects> 0.719.
dis of `durable_agent.bench.validate` found 171 static instructions including
POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_DICT, BINARY_OP, INSTRUMENTED_CALL, JUMP_FORWARD, FOR_ITER. Static counts do not measure execution frequency.
