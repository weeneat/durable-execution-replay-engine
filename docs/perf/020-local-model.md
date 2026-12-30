# W4-03c · local model

Sent the exact prompt and history over loopback and checkpointed the stub response and 41 reported tokens. One HTTP round trip plus O(request and response bytes) parsing. Includes socket setup and a server thread. No external model or API key used.

Base `86409cb`. Full discovery passed 18 tests. Focused workload
`python3 -m unittest tests.loopback.Network.test_provider`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [10.5891, 10.0907, 10.4831, 10.5004, 10.2921].

Ideal harness floor proxy 0.0193 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 10.0907 ms (best complete sample). Current median 10.4831 ms,
0.3924 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 419656 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [11, 42] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 2.962, <method '__exit__' of 'sqlite3.Connection' objects> 2.486, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.543.
dis of `durable_agent.providers.chat` found 241 static instructions including
BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE, BINARY_OP, BINARY_OP_ADD_UNICODE. Static counts do not measure execution frequency.
