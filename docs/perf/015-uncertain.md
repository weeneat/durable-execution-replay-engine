# W3-03b · uncertain

Stopped an uncertain HTTP checkpoint without issuing a second request and made a timeout terminal. W3 I3 checks cover budget, cycle and retry boundaries under the documented billing contract. One extra terminal write on failure. Two in-process simulations omit socket and model latency.

Base `e0d536e`. Full discovery passed 15 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_uncertain`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [10.4915, 10.2549, 10.38, 10.0426, 9.5862].

Ideal harness floor proxy 0.0119 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 9.5862 ms (best complete sample). Current median 10.2549 ms,
0.6687 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 155562 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [10, 49] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 3.536, <method 'execute' of 'sqlite3.Connection' objects> 2.804, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.496.
dis of `durable_agent.runtime.drive` found 535 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, BINARY_OP_ADD_INT, JUMP_BACKWARD_NO_JIT, BINARY_OP_MULTIPLY_INT, BINARY_OP_SUBSCR_DICT. Static counts do not measure execution frequency.
