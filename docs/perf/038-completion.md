# W6-04a · completion

Isolated one request transition and checked both HTTP statuses survive replay. The invalid-usage branch also records elapsed time. Constant extra call frame per request. Six alternating pairs of this retry fixture against an exported base before adding status assertions and unrelated latency recording, one warmup per fresh interpreter, timeit ms. Base [13.334,13.703,14.163,13.307,13.936,14.398] median 13.820. Candidate [14.14,13.332,13.156,13.353,13.665,13.999] median 13.509. Overlapping ranges, keep for readability.

Base `3144b7e`. Full discovery passed 33 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_retry`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [13.3464, 13.192, 13.6207, 14.1508, 13.7977].

Ideal harness floor proxy 0.0129 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 13.192 ms (best complete sample). Current median 13.6207 ms,
0.4287 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 208018 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 61] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 5.064, <method 'execute' of 'sqlite3.Connection' objects> 4.449, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.659.
dis of `durable_agent.runtime.complete` found 258 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_LIST_INT, POP_JUMP_IF_TRUE, JUMP_FORWARD, INSTRUMENTED_CALL_KW. Static counts do not measure execution frequency.
