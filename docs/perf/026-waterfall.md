# W6-01a · waterfall

Aggregated one step into five tokens, 18 microdollars and three milliseconds across two events. SVG offsets use accumulated active latency, excluding waits and idle time. Linear event grouping and one bar per step. In-memory fixture excludes rendering by a browser.

Base `7a6cea5`. Full discovery passed 24 tests. Focused workload
`python3 -m unittest tests.test_ui.Viewer.test_cost_and_latency`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [0.5815, 0.585, 0.5767, 0.5753, 0.5669].

Ideal harness floor proxy 0.0116 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 0.5669 ms (best complete sample). Current median 0.5767 ms,
0.0098 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34330 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [2, 0] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 0.117, format_frame_summary 0.066, <built-in method builtins.compile> 0.062.
dis of `durable_agent.ui.waterfall` found 179 static instructions including
INSTRUMENTED_CALL, FOR_ITER_LIST, POP_JUMP_IF_TRUE, JUMP_BACKWARD_NO_JIT, BINARY_OP, FOR_ITER. Static counts do not measure execution frequency.
