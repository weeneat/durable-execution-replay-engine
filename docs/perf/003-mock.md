# W1-02a · mock

Executed four ticket mutations, five echoes and a final mock answer. Constant scheduling per decision plus O(text bytes) processing. Four independent writes form the baseline before deduplication. A repeated invoke can still duplicate a ticket.

Base `1a31ef7`. Full discovery passed 3 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_tools`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [9.4413, 9.2756, 9.3439, 9.0075, 8.8673].

Ideal harness floor proxy 0.0187 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 8.8673 ms (best complete sample). Current median 9.2756 ms,
0.4083 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34188 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [11, 38] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 3.482, <method '__exit__' of 'sqlite3.Connection' objects> 2.358, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.510.
dis of `durable_agent.ledger.invoke` found 62 static instructions including
BINARY_OP_SUBSCR_DICT, POP_JUMP_IF_TRUE, INSTRUMENTED_CALL. Static counts do not measure execution frequency.
