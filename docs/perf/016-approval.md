# W4-01 · approval

Paused before mutation, committed one approved ticket and rejected stale consent at the next gate. Removing the step match in a scratch copy failed the expected exception. Four cursor scans cost O(total bytes reread) and approval adds two durable events. No pending worker between CLI invocations.

Base `0649459`. Full discovery passed 16 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_approval`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [19.1882, 18.9932, 18.0096, 18.0415, 18.5114].

Ideal harness floor proxy 0.0117 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 18.0096 ms (best complete sample). Current median 18.5114 ms,
0.5018 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 151003 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 108] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 11.116, <method 'execute' of 'sqlite3.Connection' objects> 3.074, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.479.
dis of `durable_agent.runtime.resume` found 100 static instructions including
INSTRUMENTED_CALL, BINARY_OP, BINARY_OP_ADD_UNICODE, BINARY_OP_EXTEND, POP_JUMP_IF_NONE, POP_JUMP_IF_TRUE. Static counts do not measure execution frequency.
