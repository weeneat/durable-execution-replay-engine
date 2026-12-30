# W6-02e · harness

Rejected an unknown command and recorded a failed empty replay workload. Each run writes a unique JSON file alongside scratch databases. O(result bytes) serialization after each workload. Focused test measures argument rejection and a simulated incomplete run. Real replay exercised separately.

Base `601fbb4`. Full discovery passed 28 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_harness`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [66.7723, 66.4608, 67.9095, 66.0473, 66.1144].

Ideal harness floor proxy 0.0121 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 66.0473 ms (best complete sample). Current median 66.4608 ms,
0.4135 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 302718 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [242, 28] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'poll' of 'select.poll' objects> 59.536, <method 'execute' of 'sqlite3.Connection' objects> 2.713, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.574.
dis of `durable_agent.bench.main` found 238 static instructions including
CALL, CALL_KW, POP_JUMP_IF_FALSE, JUMP_FORWARD, POP_JUMP_IF_TRUE, BINARY_OP. Static counts do not measure execution frequency.
