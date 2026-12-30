# W5-02a · override

Substituted a simulated result on a paused branch without creating a ticket. Also exercised empty, full and incomplete prefixes. One ToolCompleted append replaces dispatch and effect work at the selected step. Replay remains linear in inherited bytes.

Base `4dcac0c`. Full discovery passed 20 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_override`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [18.7941, 18.3842, 18.3532, 19.3021, 19.318].

Ideal harness floor proxy 0.0135 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 18.3532 ms (best complete sample). Current median 18.7941 ms,
0.4409 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 149173 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [14, 101] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 10.494, <method 'execute' of 'sqlite3.Connection' objects> 3.330, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.612.
dis of `durable_agent.runtime.drive` found 681 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP, BINARY_OP_SUBSCR_DICT, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT. Static counts do not measure execution frequency.
