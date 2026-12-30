# W3-01a · limits

Stopped unaffordable requests before provider entry and reconstructed exact charges. A scratch mutation omitting reservation invoked the forbidden provider. Replaced an incompatible failure callback with an explicit assertion and confirmed it fired. Two integer comparisons per decision and two running sums replace rescanning O(steps) before each call. Assumes bounded ten-token mock responses.

Base `0a7d163`. Full discovery passed 10 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_limits`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [15.9054, 15.9549, 15.5142, 15.3929, 15.2742].

Ideal harness floor proxy 0.0121 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 15.2742 ms (best complete sample). Current median 15.5142 ms,
0.2400 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 149019 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 92] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 9.157, <method 'execute' of 'sqlite3.Connection' objects> 3.178, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.560.
dis of `durable_agent.runtime.drive` found 223 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT, BINARY_OP_MULTIPLY_INT, INSTRUMENTED_CALL_KW. Static counts do not measure execution frequency.
