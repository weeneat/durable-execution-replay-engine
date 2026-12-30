# W3-03a · chat

Issued a mock HTTP POST, surfaced 429, closed the connection and rejected nonlocal plaintext. Request construction costs O(history bytes) per decision, quadratic total for growing histories. No network timing in this fixture. Reserve one token per UTF-8 byte plus 128 framing tokens before sizing output.

Base `41b777b`. Full discovery passed 14 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_chat`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [6.994, 7.1579, 6.686, 6.4965, 6.6976].

Ideal harness floor proxy 0.013 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 6.4965 ms (best complete sample). Current median 6.6976 ms,
0.2011 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 121398 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 25] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 2.762, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.501, <method 'close' of 'sqlite3.Connection' objects> 0.814.
dis of `durable_agent.providers.chat` found 220 static instructions including
BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE, BINARY_OP, BINARY_OP_ADD_UNICODE. Static counts do not measure execution frequency.
