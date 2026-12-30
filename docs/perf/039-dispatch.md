# W6-04b · dispatch

Rejected a mismatched dispatch before any ticket could be created. The old path ignored the persisted key and later failed on step limit. Adds canonical encoding and hashing proportional to argument bytes. Six alternating pairs of test_run against exported HEAD with one warmup per fresh interpreter, timeit ms. Base [37.438,35.457,36.211,37.137,36.592,37.364] median 36.865. Candidate [35.827,36.61,36.606,35.856,37.862,36.578] median 36.592. Noise exceeds the difference.

Base `89a0fdc`. Full discovery passed 34 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_dispatch_identity`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [11.2413, 10.4996, 10.4778, 11.1253, 10.4244].

Ideal harness floor proxy 0.0183 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 10.4244 ms (best complete sample). Current median 10.4996 ms,
0.0752 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 143484 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 45] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 4.391, <method '__exit__' of 'sqlite3.Connection' objects> 2.403, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.696.
dis of `durable_agent.runtime.drive` found 341 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP, BINARY_OP_SUBSCR_DICT, JUMP_BACKWARD_NO_JIT, BINARY_OP_ADD_INT. Static counts do not measure execution frequency.
