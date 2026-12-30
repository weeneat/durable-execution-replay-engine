# W6-03e · suffix

Caught identical wrong step-nine echoes in both the parent and fork using independently expected outputs. Counts alone could miss this fault. Added fixed-size receipt order checks and saved live and reference token counts. The negative test runs both full workflows and the suffix, with O(history bytes) comparison.

Base `0f3fa6f`. Full discovery passed 33 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_bad_suffix`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [89.6954, 93.0129, 90.1832, 95.319, 100.8021].

Ideal harness floor proxy 0.0126 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 89.6954 ms (best complete sample). Current median 93.0129 ms,
3.3175 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 197390 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [27, 571] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 70.661, <method 'execute' of 'sqlite3.Connection' objects> 10.338, <method 'fetchone' of 'sqlite3.Cursor' objects> 3.103.
dis of `durable_agent.bench.replay` found 364 static instructions including
BINARY_OP, INSTRUMENTED_CALL, INSTRUMENTED_CALL_KW, FOR_ITER_RANGE, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_LIST_SLICE. Static counts do not measure execution frequency.
