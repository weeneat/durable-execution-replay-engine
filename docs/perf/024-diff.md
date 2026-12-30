# W5-02c · diff

Exposed a child-only result in both structured and escaped HTML diffs. Step union sorting costs O(n log n) for n tool steps plus JSON serialization per output. In-memory two-run fixture includes a missing parent result. Server rendering repeats parent comparison per child.

Base `0016b1f`. Full discovery passed 22 tests. Focused workload
`python3 -m unittest tests.test_ui.Viewer.test_diff`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [0.6785, 0.666, 0.6555, 0.66, 0.6699].

Ideal harness floor proxy 0.0122 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 0.6555 ms (best complete sample). Current median 0.666 ms,
0.0105 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34306 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [2, 0] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 0.126, format_frame_summary 0.074, <built-in method builtins.compile> 0.073.
dis of `durable_agent.ui.changes` found 83 static instructions including
INSTRUMENTED_CALL, BINARY_OP, FOR_ITER_LIST, INSTRUMENTED_CALL_KW, POP_JUMP_IF_TRUE, JUMP_BACKWARD. Static counts do not measure execution frequency.
