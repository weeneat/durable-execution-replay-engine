# W3-02b · exhaust

Capped 503 responses at four attempts and stopped immediately on 400. A separate CLI demo used real waits for 429 then 500 and rejected a nine-microdollar budget. Mocked waits isolate checkpoint costs here. Three retry sleeps total 3.5 to 7 seconds without restart, constant per decision.

Base `6616b7d`. Full discovery passed 13 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_exhaust`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [13.9162, 14.3835, 14.4339, 14.3074, 13.9601].

Ideal harness floor proxy 0.012 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 13.9162 ms (best complete sample). Current median 14.3074 ms,
0.3912 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 193160 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 73] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 6.982, <method 'execute' of 'sqlite3.Connection' objects> 2.871, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.496.
dis of `durable_agent.runtime.drive` found 473 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT, BINARY_OP_MULTIPLY_INT, BINARY_OP_SUBSCR_DICT. Static counts do not measure execution frequency.
