# W4-03a · submit

Resumed and approved a three-step workflow through the request dispatcher and rejected a Boolean step. Fixed 4096-byte request cap plus O(history) resume. In-process dispatcher measurements exclude network and HTTP parsing.

Base `5fc9c00`. Full discovery passed 18 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_submit`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [15.5392, 15.8117, 16.2557, 16.0435, 16.732].

Ideal harness floor proxy 0.0126 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 15.5392 ms (best complete sample). Current median 16.0435 ms,
0.5043 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 145049 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 92] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 9.512, <method 'execute' of 'sqlite3.Connection' objects> 3.196, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.575.
dis of `durable_agent.server.submit` found 56 static instructions including
BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE, INSTRUMENTED_CALL_KW. Static counts do not measure execution frequency.
