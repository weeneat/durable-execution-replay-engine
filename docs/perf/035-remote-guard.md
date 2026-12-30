# W6-03c · remote guard

Required approval for HTTP tickets from the Python API and enforced the step ceiling across providers. Removing the endpoint check failed the pause assertion. Previously nonfinite or unencodable actions stranded requests or dispatches. Now invalid actions checkpoint null and usage before failure. UTF-8 validation allocates O(text bytes) temporarily.

Base `91552b2`. Full discovery passed 31 tests. Focused workload
`python3 -m unittest tests.test_engine.Engine.test_remote_guard`. Same machine and defaults as [design](../DESIGN.md).
Warm imports, one warm-up, fresh unittest loader and result per trial, serial
timeit.repeat(number=1, repeat=5), including fixture setup, assertions and cleanup
but excluding parent interpreter startup. Wall ms [18.1127, 19.7999, 18.4656, 19.404, 18.2855].

Ideal harness floor proxy 0.0115 ms (median empty FunctionTestCase, no lookup or workload).
Practical target 18.1127 ms (best complete sample). Current median 18.4656 ms,
0.3529 ms above best. Use this as a repeatability check, not a speedup
against the base, which lacks this exact behavior or assertion. Keep correctness checks.

Separate passes measured 159511 B peak Python allocations (tracemalloc, excludes native
and child memory), Linux /proc/self/io read/write syscall deltas [13, 104] vs empty [2, 0]
(includes measurement reads, excludes sync calls, strace blocked by ptrace).
cProfile top self ms in parent: <method '__exit__' of 'sqlite3.Connection' objects> 10.195, <method 'execute' of 'sqlite3.Connection' objects> 4.356, <method 'fetchone' of 'sqlite3.Cursor' objects> 1.518.
dis of `durable_agent.ledger.valid_text` found 31 static instructions including
INSTRUMENTED_CALL, POP_JUMP_IF_TRUE, POP_JUMP_IF_FALSE. Static counts do not measure execution frequency.
