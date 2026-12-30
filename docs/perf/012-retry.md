# W3-02a · retry

Resumed the same persisted deadline after interruption and doubled the jitter interval on 429 then 500. Constant state per pending attempt, two extra checkpoints per retry. Time and sleep mocked for boundary checks, so wall samples exclude real backoff. Failed HTTP statuses assumed unbilled.

Base `3c66bd3`. Full discovery passed 12 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_retry`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [12.1848, 12.0791, 12.1397, 12.0806, 12.0913].

Ideal harness floor proxy 0.0216 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 12.0791 ms (best complete sample). Current median 12.0913 ms,
0.0122 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 204010 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 57] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 4.792, <method 'execute' of 'sqlite3.Connection' objects> 3.007, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.550.
dis of `durable_agent.runtime.drive` found 438 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT, BINARY_OP_MULTIPLY_INT, BINARY_OP_SUBSCR_DICT. Static counts do not measure execution frequency.
