# W6-01b · inspector

Served parent and child history over loopback with cached rows excluded from live totals, escaped script text and a 404 boundary. O(total history and rendered bytes plus pairwise comparisons) per page. Includes two workflows and HTTP setup. Requests are serial and render the full local dataset.

Base `4e9facc`. Full discovery passed 24 tests. Focused workload
`python3 -m unittest tests.loopback.Network.test_page`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [16.2778, 15.6509, 15.8083, 15.8088, 15.606].

Ideal harness floor proxy 0.0119 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 15.606 ms (best complete sample). Current median 15.8083 ms,
0.2023 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 159513 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [12, 76] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 7.017, <method 'execute' of 'sqlite3.Connection' objects> 2.917, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.500.
dis of `durable_agent.ui.render` found 303 static instructions including
INSTRUMENTED_CALL, FOR_ITER, POP_JUMP_IF_FALSE, BINARY_OP, JUMP_BACKWARD_NO_JIT, BINARY_OP_SUBSCR_LIST_INT. Static counts do not measure execution frequency.
