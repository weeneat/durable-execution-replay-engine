# W6-03d · config

Rejected forged inherited usage and invalid budget inputs at the Python entry point. Previously a root with fork_step=5 bypassed charging and a negative price credited 20 microdollars. Constant checks over five numeric fields precede persistence. Also reject Boolean consent and unknown trace IDs.

Base `8f29925`. Full discovery passed 32 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_raw_config`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [12.5965, 12.2146, 12.4061, 12.6456, 12.6448].

Ideal harness floor proxy 0.0117 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 12.2146 ms (best complete sample). Current median 12.5965 ms,
0.3819 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 145666 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 61] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 4.900, <method 'execute' of 'sqlite3.Connection' objects> 4.103, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.531.
dis of `durable_agent.store.start` found 116 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP, FOR_ITER_TUPLE, POP_JUMP_IF_TRUE, JUMP_BACKWARD_NO_JIT. Static counts do not measure execution frequency.
