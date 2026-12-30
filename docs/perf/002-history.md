# W1-01b · history

Detected a sequence gap and rejected duplicate starts and deletes. Indexed insert costs O(log rows) plus canonical encoding and hashing. Replay scans run bytes in order, decoding one payload at a time. The hash detects accidental payload changes only.

Base `486336e`. Full discovery passed 2 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_log`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [7.1215, 13.3917, 7.3447, 7.1364, 7.3532].

Ideal harness floor proxy 0.0124 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 7.1215 ms (best complete sample). Current median 7.3447 ms,
0.2232 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34344 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 33] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 2.771, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.482, <method '__exit__' of 'sqlite3.Connection' objects> 1.169.
dis of `durable_agent.store.history` found 65 static instructions including
INSTRUMENTED_CALL, FOR_ITER, BINARY_OP, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE, INSTRUMENTED_CALL_KW. Static counts do not measure execution frequency.
