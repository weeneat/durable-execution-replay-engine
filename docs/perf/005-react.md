# W1-02c · react

Completed ten decisions and reread all 40 events without calling the provider again. Expect O(steps) FULL commits on the mock path plus four ticket writes, versus a single indexed scan on terminal replay. Messages grow linearly for fixed payloads. Mid-mutation recovery remains unsafe.

Base `0b7b549`. Full discovery passed 5 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_run`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [41.5809, 39.4453, 34.4165, 34.6078, 34.5525].

Ideal harness floor proxy 0.0129 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 34.4165 ms (best complete sample). Current median 34.6078 ms,
0.1913 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 62160 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 206] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 26.456, <method 'execute' of 'sqlite3.Connection' objects> 3.969, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.523.
dis of `durable_agent.runtime.resume` found 157 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_FALSE, JUMP_BACKWARD_NO_JIT, INSTRUMENTED_CALL_KW, INSTRUMENTED_CALL_FUNCTION_EX. Static counts do not measure execution frequency.
