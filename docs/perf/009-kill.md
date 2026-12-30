# W2-02 · kill

Recovered one workflow after three confirmed process deaths and a terminal reread. W2 I2 review covered an open transaction, a committed effect and a cached decision. Injecting a duplicate on cache hit caused five tickets instead of four in a scratch copy. O(cuts × history bytes) replay and three process launches. No power failure simulated.

Base `6396d47`. Full discovery passed 9 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_kill`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [156.4545, 161.2681, 156.3225, 155.8332, 155.7393].

Ideal harness floor proxy 0.0121 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 155.7393 ms (best complete sample). Current median 156.3225 ms,
0.5832 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 155143 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [409, 222] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <built-in method time.sleep> 126.046, <method '__exit__' of 'sqlite3.Connection' objects> 20.400, <method 'execute' of 'sqlite3.Connection' objects> 3.548.
dis of `durable_agent.chaos.interrupt` found 43 static instructions including
INSTRUMENTED_CALL, INSTRUMENTED_CALL_KW, POP_JUMP_IF_FALSE. Static counts do not measure execution frequency.
