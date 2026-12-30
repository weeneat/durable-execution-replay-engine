# W6-03a · immutability

Closed an INSERT OR REPLACE bypass reproduced on the original update and delete triggers. An isolated disabled insert guard failed the new regression. Version zero migration adds an indexed existence check costing O(log rows) per append without rewriting histories. Newer versions fail closed. Trusted schema owner assumed.

Base `0289f78`. Full discovery passed 29 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_version`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [16.1087, 11.6264, 11.5944, 11.7034, 11.7429].

Ideal harness floor proxy 0.0135 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 11.5944 ms (best complete sample). Current median 11.7034 ms,
0.1090 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34344 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [17, 43] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 7.332, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.549, <method 'close' of 'sqlite3.Connection' objects> 0.841.
dis of `durable_agent.store.connect` found 99 static instructions including
INSTRUMENTED_CALL, BINARY_OP, POP_JUMP_IF_FALSE, FOR_ITER_TUPLE, JUMP_BACKWARD_NO_JIT. Static counts do not measure execution frequency.
