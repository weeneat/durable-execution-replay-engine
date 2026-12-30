# W2-01b · owner

Rejected a concurrent resume in the middle of a provider call and released ownership on return. A nonblocking flock adds one open, lock and close per attempt before replay. One empty file per run avoids inode replacement races. Requires cooperating local workers on one database path.

Base `6fe5afe`. Full discovery passed 8 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_owner`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [8.7785, 8.6729, 8.7594, 8.6793, 8.5836].

Ideal harness floor proxy 0.0124 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 8.5836 ms (best complete sample). Current median 8.6793 ms,
0.0957 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 272070 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 41] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 3.043, <method '__exit__' of 'sqlite3.Connection' objects> 2.550, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.607.
dis of `durable_agent.runtime.resume` found 72 static instructions including
INSTRUMENTED_CALL, BINARY_OP, BINARY_OP_ADD_UNICODE, BINARY_OP_EXTEND, POP_JUMP_IF_TRUE. Static counts do not measure execution frequency.
