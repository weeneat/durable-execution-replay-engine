# W1-02b · cursor

Reconstructed a tool result of zero and the next logical step from three events. Incremental apply appends in amortized constant time. Reopening walks O(history bytes), retaining the conversation. SQLite commit precedes each visible transition.

Base `0dc2124`. Full discovery passed 4 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_cursor`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [7.7256, 7.4879, 7.8358, 7.7438, 7.5872].

Ideal harness floor proxy 0.0125 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 7.4879 ms (best complete sample). Current median 7.7256 ms,
0.2377 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34350 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 37] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 2.860, <method '__exit__' of 'sqlite3.Connection' objects> 1.791, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.505.
dis of `durable_agent.runtime.Cursor.apply` found 70 static instructions including
BINARY_OP_ADD_INT, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL. Static counts do not measure execution frequency.
