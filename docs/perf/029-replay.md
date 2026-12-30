# W6-02b · replay

Counted 12 actual mock completions on a fresh rerun versus three on the child. Independently compared nine cached message pairs and terminal output. Linear prefix scan, one atomic copy and separate suffix resume including its own scan. One repetition here, five in acceptance. Warm page cache and fixed order can favor the child.

Base `d4cbf3a`. Full discovery passed 26 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_replay_cost`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [89.5179, 87.1583, 89.0507, 85.1802, 87.8967].

Ideal harness floor proxy 0.0121 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 85.1802 ms (best complete sample). Current median 87.8967 ms,
2.7165 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 194783 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [27, 563] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 69.621, <method 'execute' of 'sqlite3.Connection' objects> 7.716, <method 'fetchone' of 'sqlite3.Cursor' objects> 3.143.
dis of `durable_agent.bench.replay` found 290 static instructions including
BINARY_OP, INSTRUMENTED_CALL, INSTRUMENTED_CALL_KW, FOR_ITER_RANGE, POP_JUMP_IF_FALSE, BINARY_OP_SUBSCR_LIST_SLICE. Static counts do not measure execution frequency.
