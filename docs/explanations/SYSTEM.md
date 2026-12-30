# Two identical answers, one real ticket

[Reading order](INDEX.md) · [First chapter](001-0c650800c897.md) · [Final measurements](041-a5bcfa73708b.md)

A support agent wants to open a ticket. Before granting approval, you fork the run and give the child a simulated tool result. Both runs eventually say **demo (4 messages)**. Did either write a ticket? What would change if the original process died between committing that write and recording its result?

This trace uses the final tree at `a5bcfa73708bb9b0cdf660a45eef4f10c956281e`. It follows one database through six separate CLI invocations. The listed file locations refer to this final revision. For the history of a decision, follow the numbered links.

## Reproduce the observation

I ran these commands in a fresh temporary export, then queried the SQLite events and tickets tables. Use the [study helper](INDEX.md#isolated-experiments) in the repository root to repeat the experiment. Keep the commands inside the same shell so they share `agent.sqlite`.

```sh
study a5bcfa7 sh -ec '
  ./agentctl start original --steps 3 --approval
  ./agentctl fork original --step 1 --child preview --override-output simulated
  ./agentctl resume original
  ./agentctl approve original --step 1
  ./agentctl resume original
  ./agentctl diff original preview
'
```

| Invocation | Observed result |
|---|---|
| Start original | ApprovalPaused with ticket text `demo/1` at step 1 |
| Fork preview | RunCompleted with `demo (4 messages)` |
| Resume original | Still ApprovalPaused for the same action |
| Approve original | RunCompleted with `demo (4 messages)` |
| Resume original again | Same terminal result |
| Diff original preview | Only step 1 differs |

```json
{"1":{"after":{"name":"ticket","output":"simulated"},"before":{"name":"ticket","output":{"ticket":1}}}}
```

The tickets table contained exactly one row, `("original", 1, "demo/1")`. The mock's answer counts messages. It makes no claim about their contents. This is why [the benchmark's independent output check](038-3144b7eea875.md) matters even when both runs agree.

## What each layer owns

| Question | Where to look in the final source |
|---|---|
| Which database, run and command? | `agentctl` lines 1–3 and `durable_agent/__main__.py` lines 9–81 parse arguments, open the connection and dispatch. |
| Which facts survived? | `durable_agent/store.py` lines 14–64 configure SQLite, validate starts and serialize or verify rows. |
| What should happen next? | `durable_agent/runtime.py` lines 8–40 fold events. Lines 47–103 own the run and drive transitions. Lines 106–159 complete requests and route actions. |
| What crosses the model boundary? | `durable_agent/providers.py` lines 1–8 and 15–56 implement the deterministic mock and optional HTTP adapter. |
| Which effect actually happened? | `durable_agent/ledger.py` lines 3–24 classify the tool, compute an identity and recover or create a ticket receipt. Lines 27–45 validate action shape and text. |
| What can another run inherit? | `durable_agent/branch.py` lines 4–29 transact a complete prefix copy. |
| How can a human inspect it? | `durable_agent/server.py` lines 8–57 expose local commands and a page. `durable_agent/ui.py` lines 23–114 render ancestry, changes and active time. |

## Trace the durable decisions

### 1. A prompt becomes an event

The launcher enters the project directory. The CLI opens the default database in WAL mode, checks the schema version and stores the configuration. The start row uses sequence 0 and step −1. It commits separately. If the process exits now, `resume original` can still recover the configuration.

The worker takes an exclusive nonblocking [file lock](009-6396d47ea6e7.md) and only then builds the [cursor](005-0b7b54908935.md). Each row advances its next sequence. Only `ToolCompleted` advances its logical step. The latest event describes where execution stopped. An earlier model action remains available even when a later pause or approval becomes the latest event.

### 2. Echo consumes a decision

The reservation is ten mock tokens at one microdollar each. There is room under both default ceilings. The model requests echo with text `demo/0`. The action enters the message history, followed by the tool observation. The registry allows a read without consent.

```text
seq  step  original
 0    -1   RunStarted
 1     0   LlmRequested
 2     0   LlmCompleted     assistant chooses echo, +10 tokens
 3     0   ToolDispatched   action and derived key
 4     0   ToolCompleted    tool returns "demo/0"
 5     1   LlmRequested
 6     1   LlmCompleted     assistant chooses ticket, +10 tokens
 7     1   ApprovalPaused   process returns, lock released
```

The paused cursor has next sequence 8, step 1, three messages and 20 billed tokens. A plain resume reaches exactly the same state. The decision to ask for a ticket has already consumed tokens. The ticket itself does not exist yet.

### 3. The child reuses one decision and simulates the next

The [fork](022-4dcac0c4570c.md) requests step 1. The store creates a new start record with parent `original`, fork boundary 1 and output override `simulated`. It copies only sequences 1–4. The parent already has a model response for step 1, but that decision lies outside the requested prefix. A request for step 2 at this moment would fail and roll back because only one decision is complete.

The child begins with two inherited messages and zero live tokens. Its next model request still costs ten tokens. [Routing](023-8877e573e73c.md) sees a valid tool action and the override. It records a simulated completion without dispatching a mutation. The parent remains paused.

| Logical operation | Original after consent | Preview |
|---|---|---|
| Step 1 request and decision | 5, 6 | 5, 6, generated afresh |
| Approval pause and grant | 7, 8 | None |
| Ticket dispatch | 9 | None |
| Tool observation | 10, ticket ID 1 | 7, string `simulated` |
| Step 2 request and answer | 11, 12 | 8, 9 |
| RunCompleted | 13 | 10 |

Comparing sequence 7 across these runs would pair a pause with an observation. [Diff](025-b7ecc50044da.md) aligns the tool rows at step 1 instead. Its JSON output uses the string key `"1"`. The inspector counts 30 live tokens on the parent and 20 on the child. A naive sum over both runs' rows would count the inherited ten tokens twice. Both runs share the same events table, distinguished by run ID.

### 4. Authorize the real ticket and locate the crash window

Only an approval matching the current pending step gets recorded. Sequence 8 grants consent. Sequence 9 records a dispatch with a SHA-256 key over the canonical UTF-8 JSON representation of this array.

```json
["original",1,"ticket",{"text":"demo/1"}]
```

The worker [checks the saved dispatch](040-4973653f68c2.md) against the model decision. The local ledger then takes a SQLite write transaction, looks up the key and, on a miss, inserts the ticket and its receipt in that same transaction. Publishing sequence 10 requires another event commit.

**Counterfactual.** Suppose the worker dies after dispatch and before sequence 10. Both of the following histories end with the same event.

| Visible evidence on restart | What recovery does |
|---|---|
| Neither ticket nor receipt committed | Creates the pair and records the result |
| Ticket and receipt committed | Reads the old ID and records that result |

The [three-kill test](010-0a7d163549df.md) drives these two cases on a run without approval. Its result event is sequence 8 because it lacks the two consent events. The durable principle is identical. Remembering only a step number would leave the effect ambiguous. Remembering only a dispatch key would leave its outcome ambiguous.

### 5. Finish and replay without a new decision

Each branch has accumulated two assistant choices and two observations before the last request. The mock returns its answer using that length. The final model completion becomes the fifth message. The terminal event stores the answer. A second resume takes the lock and reads the history, but the terminal condition skips the loop. The observed next sequence numbers are 14 for the original and 11 for the preview, derived from the last stored sequences.

## When the inputs change

- **A short budget.** The [projected charge](011-e68df31e2399.md) must fit before calling the model. A later budget failure cannot reverse a previously approved ticket. A repeated adjacent tool action is rejected even though a new step would have a distinct receipt key.
- **A rate limit.** A saved retry attempt and absolute deadline survive interruption. A 429 or 5xx can trigger up to three retries under the assumption that errors were unbilled. A short retry keeps the worker. A [start timer](018-5fc9c00ae4d1.md) or approval releases it and requires explicit resumption.
- **An ambiguous remote response.** A restored outstanding HTTP request fails closed. The local ledger cannot tell whether a different service charged for it. The adapter depends on the documented input bound, price, output cap and usage report. Only mock and loopback behavior was tested.
- **A large history.** Ordered replay scales with history bytes. Forking writes another copy of the prefix, and the inspector builds the page in memory. A snapshot index or paging could reduce work at the cost of additional state to validate. The serial loopback server assumes trusted local callers. It does not authenticate the person granting approval.

## What the measurements establish

The [final report](../PERFORMANCE.md) describes the original acceptance run. A separate 12-decision workload forked at 9, reusing 18 messages. Five cursor reconstructions had a median of 0.311 ms. The normal copy and suffix resume together had a median of 9.314 ms. Synthetic live usage fell from 120 to 30 tokens. That 75% saving belongs to the fixed-price mock. Our shorter example saves only one of three model calls.

Fifty seeded workflows completed after 150 process kills with 200 expected local writes. The experiment exercises process failure on a live OS. Power loss, disk corruption and arbitrary remote effects require different evidence. With 100 approvals parked, peak sampled server RSS reached 27,217,920 bytes, excluding the client and possible between-sample spikes. The separate viewer workload has no equivalent memory bound.

## A combined exercise

**Run in a separate fresh export** at the pinned revision. First predict whether the parent can finish, whether the preview can finish, and how many tickets exist. The parent has exactly enough tokens to choose its ticket. The child inherits the limit.

```sh
study a5bcfa7 sh -ec '
  ./agentctl start limited --steps 3 --tokens 20 --approval
  ./agentctl fork limited --step 1 --child trial --override-output simulated
  ./agentctl approve limited --step 1 || test "$?" -eq 1
  ./agentctl diff limited trial
'
```

**Answer.** The parent pauses after spending 20 tokens. The child starts with zero live usage, spends 10 on its simulated step's decision and 10 on the answer, and completes. The approved parent writes one real ticket, then fails the next reservation. Its failure is expected, which is why the shell accepts exit 1. The diff can still compare the two completed tool observations. A terminal failure does not imply an empty effects table.
