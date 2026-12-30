# W4-02 · timer

Parked a run before its first decision and fired exactly at its absolute deadline. Two timer events, one wall-clock comparison per pending resume. Three calls with a fake clock test the boundary without waiting. Requires an explicit resume and a reliable system clock.

Base `60e0caa`. Full discovery passed 17 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_timer`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [9.7915, 9.713, 9.6758, 9.807, 9.7132].

Ideal harness floor proxy 0.0119 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 9.6758 ms (best complete sample). Current median 9.7132 ms,
0.0374 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 167717 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 49] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 4.059, <method 'execute' of 'sqlite3.Connection' objects> 2.861, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.487.
dis of `durable_agent.runtime.drive` found 633 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_DICT, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT, BINARY_OP_MULTIPLY_INT. Static counts do not measure execution frequency.
