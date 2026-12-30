# W4-03b · webhook

Served three actual loopback requests, completing one approval and rejecting its replay with 409. W4 I4 demo also passed through separate start and approve CLI processes. Each test request creates a fresh listener and sender thread for isolation, with O(body plus history bytes) processing. The normal serial daemon reuses its listener.

Base `28a6f39`. Full discovery passed 18 tests. Focused workload
`python3 -m unittest tests.loopback.Network.test_post`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [19.1909, 20.4096, 20.167, 20.7166, 19.7281].

Ideal harness floor proxy 0.0191 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 19.1909 ms (best complete sample). Current median 20.167 ms,
0.9761 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 286836 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [16, 96] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 9.308, <method 'execute' of 'sqlite3.Connection' objects> 3.527, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.616.
dis of `durable_agent.server.Handler.do_POST` found 116 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, JUMP_FORWARD, INSTRUMENTED_CALL_KW. Static counts do not measure execution frequency.
