# W2-01a · receipts

Deduplicated reordered nested arguments and allowed a distinct step. The previous revision returned tickets 1 and 2 for identical input. BEGIN IMMEDIATE serializes a SHA-256 receipt lookup and mutation. Removing the lookup in a scratch copy tripped the unique receipt constraint. Returning a wrong cached ID failed the assertion. O(args bytes plus sorting and log receipts) per call. Local SQLite effects only.

Base `61e4add`. Full discovery passed 7 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_receipt`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [7.8809, 7.2769, 6.9943, 6.998, 7.0578].

Ideal harness floor proxy 0.0184 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 6.9943 ms (best complete sample). Current median 7.0578 ms,
0.0635 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34352 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 42] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 3.003, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.583, <method '__exit__' of 'sqlite3.Connection' objects> 1.255.
dis of `durable_agent.ledger.invoke` found 113 static instructions including
BINARY_OP_SUBSCR_DICT, POP_JUMP_IF_TRUE, INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP. Static counts do not measure execution frequency.
