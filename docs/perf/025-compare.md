# W5-02d · compare

Verified CLI start, fork and diff against one exact changed ticket. W5 I5 review covered zero, middle, end, incomplete rollback and parent immutability. Two indexed history scans plus step sorting. Fixture includes three process launches and disk persistence.

Base `b7ecc50`. Full discovery passed 23 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_compare`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [188.9564, 191.8813, 189.3748, 194.608, 199.5774].

Ideal harness floor proxy 0.0177 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 188.9564 ms (best complete sample). Current median 191.8813 ms,
2.9249 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 172017 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [664, 118] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'poll' of 'select.poll' objects> 177.243, <method 'execute' of 'sqlite3.Connection' objects> 2.880, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.814.
dis of `durable_agent.ui.diff` found 41 static instructions including
CALL, FOR_ITER, BINARY_OP, JUMP_BACKWARD_NO_JIT. Static counts do not measure execution frequency.
