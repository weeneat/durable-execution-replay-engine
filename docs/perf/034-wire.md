# W6-03b · wire

Matched live and restored HTTP request bytes and counted reported usage even on missing choices. Before correction object insertion order flipped on replay. Removing sorting in isolation failed the equality check. Canonical sorting adds O(k log k) per object of k keys. Three mocked requests exclude socket costs.

Base `90b8496`. Full discovery passed 30 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_wire`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [10.9576, 10.909, 10.8254, 10.8677, 10.857].

Ideal harness floor proxy 0.0122 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 10.8254 ms (best complete sample). Current median 10.8677 ms,
0.0423 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 278630 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 45] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 4.302, <method '__exit__' of 'sqlite3.Connection' objects> 2.526, __new__ 2.201.
dis of `durable_agent.providers.chat` found 291 static instructions including
BINARY_OP_SUBSCR_DICT, INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, POP_JUMP_IF_TRUE, BINARY_OP, BINARY_OP_ADD_UNICODE. Static counts do not measure execution frequency.
