# W3-01b · cycles

Prevented consecutive identical effects and rejected malformed actions and out-of-contract usage. Compare parsed dictionaries independently of key ordering and step. Fixed schema inspection plus O(text length) equality with one previous reference. A provider that exceeds its contract may already have billed the call.

Base `e68df31`. Full discovery passed 11 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_loop`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [17.2227, 16.4147, 16.5687, 16.507, 16.9781].

Ideal harness floor proxy 0.011 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 16.4147 ms (best complete sample). Current median 16.5687 ms,
0.1540 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 145282 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 96] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 10.226, <method 'execute' of 'sqlite3.Connection' objects> 3.212, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.631.
dis of `durable_agent.ledger.valid` found 90 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_DICT. Static counts do not measure execution frequency.
