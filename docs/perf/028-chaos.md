# W6-02a · chaos

Checked four ordered ticket writes and ten completed decisions after three seeded process kills in one workflow. Seed 7301 selects three distinct pre-event cuts out of 39. Each child independently reopens disk state. O(trials × cuts × history bytes) plus startup and sync. Full 50-trial evidence follows separately.

Base `39a2570`. Full discovery passed 25 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_chaos`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [211.9321, 211.5903, 215.8144, 211.0467, 210.8121].

Ideal harness floor proxy 0.0112 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 210.8121 ms (best complete sample). Current median 211.5903 ms,
0.7782 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 152683 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [598, 283] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <built-in method time.sleep> 190.084, <method 'execute' of 'sqlite3.Connection' objects> 6.791, <method '__exit__' of 'sqlite3.Connection' objects> 5.927.
dis of `durable_agent.bench.crashes` found 310 static instructions including
INSTRUMENTED_CALL, FOR_ITER_RANGE, BINARY_OP, FOR_ITER_LIST, JUMP_BACKWARD_NO_JIT, POP_JUMP_IF_FALSE. Static counts do not measure execution frequency.
