# W5-02b · tree

Rendered a two-run parent and child in order and escaped markup in the ID. Iterative traversal avoids recursion depth. SQLite ordering plus O(all event bytes) parsing and HTML assembly. In-memory fixture excludes disk access and HTTP.

Base `8877e57`. Full discovery passed 21 tests. Focused workload
`python3 -m unittest tests.test_ui.Viewer.test_tree`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [0.5803, 0.5744, 0.5582, 0.5785, 0.5735].

Ideal harness floor proxy 0.0121 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 0.5582 ms (best complete sample). Current median 0.5744 ms,
0.0162 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 34306 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [2, 0] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method 'execute' of 'sqlite3.Connection' objects> 0.093, <built-in method builtins.compile> 0.070, format_frame_summary 0.066.
dis of `durable_agent.ui.render` found 180 static instructions including
INSTRUMENTED_CALL, FOR_ITER, POP_JUMP_IF_FALSE, BINARY_OP, JUMP_BACKWARD_NO_JIT, BINARY_OP_SUBSCR_LIST_INT. Static counts do not measure execution frequency.
