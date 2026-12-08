# KRR project — step-by-step plan for A and B

Companion to `project-split.md`. This one is the **order of work**.
Workspace: `courses/krr-course/project/provided_code/`.

A = semantic side (ontology, RDF, SPARQL). B = reasoning side (adapter, ASP).
Write your names in at the top of this file once decided.

---

## Phase 0 — both, before any code (Task 1)

Do not skip. Both of you need the same picture in your heads.

| # | Action | Output | Check |
| --- | --- | --- | --- |
| 0.1 | Read `student_code/README.md`, `simulator/README.md`, Appendix A | — | Both can name all six machines and their types |
| 0.2 | Write the domain table: 6 machines, 5 types, 3 product routes | one page | M2 appears under both Drilling and Milling |
| 0.3 | Write 6 competency questions. For each: which SPARQL query answers it, which ASP fact it needs | table | every question has both columns filled |
| 0.4 | Agree the contract from `project-split.md`: namespace, class/property names, ASP predicate names, state representation | `agent/project-contract.md` | both can recite the seven ASP facts without looking |
| 0.5 | Decide: states as individuals or string literals? The supplied `available_machines.rq` uses `"Idle"` as a literal — follow it unless you both agree otherwise | one line in the contract | the same choice appears in TTL, SPARQL and the adapter |

Decision already made for you: **do not derive `next_op` in OWL.** The simulator
supplies `next_operation` and `completed_operations` in every snapshot. Export
them as facts.

**Phase 0 done when:** the contract file exists and both of you have agreed to it.

---

## Phase 1A — A: ontology (Task 2)

Input: contract. Files: `student_code/ontology/manufacturing.ttl`.

| # | Action | Test |
| --- | --- | --- |
| 1A.1 | Add classes: `Machine`, the five machine types, `Operation`, `Product`, `ProductionJob`, `Sensor`, `Workstation`, observation/state classes | parse the TTL with RDFLib — no syntax error |
| 1A.2 | Add the type hierarchy (`DrillingMachine ⊑ Machine`, etc.) | SPARQL `?m a :Machine` returns all six after reasoning |
| 1A.3 | Add object properties (`canPerformOperation`, `hasState`, `monitors`, `hasWorkstation`, `nextOperation`, `completedOperations`) and data properties (`hasName`, `hasType`) | each property has a domain and range |
| 1A.4 | Add capability axioms using `owl:hasValue` restrictions so `canPerformOperation` is **inferred** from each machine type | see 1A.6 |
| 1A.5 | Add static individuals M1–M6, WS1–WS3, six sensors, four operations | count them: 6 + 3 + 6 + 4 |
| 1A.6 | Check the critical property: no `canPerformOperation` triple is written directly on M1–M6 | `grep canPerformOperation manufacturing.ttl` shows only axioms, not `M1` links |
| 1A.7 | Run the provided reasoner on the TTL plus `M1 a :DrillingMachine` | `canPerformOperation(M1, Drilling)` appears **only after** reasoning |
| 1A.8 | Keep axioms within OWL 2 RL — no arbitrary DL constructs | owlrl expands without errors |

**1A done when:** a fresh graph with only type assertions yields all seven capability
links after `run_owl_reasoner` (M1 1, M2 2, M3 1, M4 1, M5 1, M6 1 — check the count).

## Phase 1B — B: ASP with fake facts (Task 6, before the adapter)

Input: contract. File: `student_code/asp/decision.lp`.
Do **not** wait for A. Write a fixture yourself.

| # | Action | Test |
| --- | --- | --- |
| 1B.1 | Create `tests/facts_sample.lp` by hand: three jobs, six machines, states, capabilities, `next_op`, `completed_op` | `clingo tests/facts_sample.lp asp/decision.lp` parses |
| 1B.2 | Derive `available/1` from `machine_state(m,idle)` | shown atoms list idle machines |
| 1B.3 | Derive `ready_job/1` from `job_state(j,waiting)` and an existing `next_op` | a completed job is not ready |
| 1B.4 | Derive `suitable/2` = available machine + capable of `next_op` | M1 is not suitable for a Milling job |
| 1B.5 | Add the choice rule producing `assign(J,M)` only for suitable pairs | at least one answer set |
| 1B.6 | Add the four constraints from the brief | a model assigning two machines to one job disappears |
| 1B.7 | Add `#maximize` so the system makes progress when it can | with 3 jobs and free machines, 3 assignments are chosen |
| 1B.8 | Keep every `#show` from the starter, including `assign/2` | output contains all four shown predicates |

**1B done when:** with the hand-written fact file, every answer set satisfies all
constraints and the solver picks the maximum number of assignments.

---

## Phase 2A — A: RDF digital twin (Task 3)

File: `student_code/src/digital_twin.py`, method `update()`.

| # | Action | Test |
| --- | --- | --- |
| 2A.1 | Parse `snapshot["machines"]` — keys: `id`, `workstation`, `machine_type`, `state`, `sensor`, `job` | M1 reads Idle at tick 0 |
| 2A.2 | Parse `snapshot["jobs"]` — keys: `id`, `product`, `product_type`, `route`, `state`, `completed_operations`, `assigned_machine`, `next_operation` | JobA1 route has three operations |
| 2A.3 | Build asserted triples for all entities; put the ontology graph in first | graph contains six Machine individuals |
| 2A.4 | Replace stale current-state triples on every update — remove old `hasState` before adding the new one | after two updates with different states, only one state triple remains |
| 2A.5 | Keep observation history separately if useful, never as current state | history count grows; current state stays single-valued |
| 2A.6 | Call `self.remember(id)` for every job and machine ID | `simulator_name("joba1") == "JobA1"` |
| 2A.7 | Call `self.reason()` last | inferred capability triples are in `self.graph` |
| 2A.8 | Serialize the graph once and read it | capability links are present; stale states absent |

**2A done when:** two consecutive `update()` calls with a state change leave
exactly one current state per machine. Hand A's serialized graph to B.

## Phase 2B — B: KG-to-ASP adapter (Task 5)

File: `student_code/provided/kg_to_asp.py`.

| # | Action | Test |
| --- | --- | --- |
| 2B.1 | Keep `capable/2`, but read it from the OWL-expanded graph | M1 has Drilling even though TTL never asserts it |
| 2B.2 | Export machine and job states using the contract predicate names | output matches the hand-written fixture from 1B.1 |
| 2B.3 | Export `next_op`, `completed_op`, `machine`, `job` | every predicate B's ASP uses appears |
| 2B.4 | Use `asp_name()` consistently; never invent a second naming scheme | `m1`, `joba1`, `drilling` |
| 2B.5 | Feed `twin.to_asp()` into `decision.lp` | same answer sets as with the fixture |

**2B done when:** the adapter's output replaces the fixture and `decision.lp`
still produces valid assignments.

---

## Phase 3 — parallel finishing

### A: SPARQL (Task 4)

| # | Action | Test |
| --- | --- | --- |
| 3A.1 | Adapt `queries/available_machines.rq` to your final vocabulary | returns Idle machines |
| 3A.2 | Add one `.rq` per competency question from 0.3 | at least four `.rq` files total |
| 3A.3 | Make one query depend on inferred capability | run it on the asserted graph: fewer rows; on the expanded graph: full rows |
| 3A.4 | Record in notes which answers depend on reasoning | report has one concrete before/after example |

### B: ASP stress cases

| # | Case | Expected |
| --- | --- | --- |
| 3B.1 | Machine unavailable | no assignment to it |
| 3B.2 | Job completed | no assignment |
| 3B.3 | Two jobs, one capable machine | exactly one assigned; the other waits |
| 3B.4 | No capable machine | no assignment, solver still satisfiable |
| 3B.5 | Interrupted job: `completed_op` kept, `next_op` unchanged | job is ready again and can be reassigned |

---

## Phase 4 — both: close the loop (Task 7)

File: `student_code/src/system.py`, function `run()`.

| # | Action | Test |
| --- | --- | --- |
| 4.1 | Call `simulator.snapshot()` and consume `observations()` | tick advances |
| 4.2 | `twin.update(snapshot, observations)` → `twin.to_asp()` | facts change when state changes |
| 4.3 | `reasoner.decide(facts, twin)` → `result.actions` | actions carry exact IDs `JobA1`, `M1` |
| 4.4 | `simulator.step(result.actions)`; repeat until `is_complete()` or `max_ticks` | loop terminates |
| 4.5 | Run `normal_flow.json` | all jobs complete |
| 4.6 | Run `machine_unavailable.json` | M4 failure at tick 2 causes reassignment; recovery at tick 9 |
| 4.7 | Run the dashboard and check every panel shows real data | no TODO markers left |

**Phase 4 done when:** both scenarios finish and the failure case visibly reassigns.

---

## Phase 5 — deliverables

| # | Owner | Action |
| --- | --- | --- |
| 5.1 | both | `rg "TODO|NotImplementedError" student_code` → empty |
| 5.2 | both | `python3 -m unittest discover -s student_code/tests -v` |
| 5.3 | both | `python3 -m student_code.src.system` and the failure scenario |
| 5.4 | A | report: ontology design, OWL inference, SPARQL, which answers need reasoning |
| 5.5 | B | report: ASP rules, constraints, optimisation, assignment examples |
| 5.6 | both | report: benefits + limitations of KRR in the digital twin |
| 5.7 | both | ZIP: code, TTL, `.rq`, `.lp`, README with setup and run commands; no `.venv` |
| 5.8 | both | oral: each explains their own half unaided |

---

## Handoff checklist

| From | To | Artefact | When |
| --- | --- | --- | --- |
| both | both | signed contract | before Phase 1 |
| A | B | TTL + serialized expanded graph | end of Phase 2A |
| B | A | fixture `facts_sample.lp` + predicate list | start of Phase 1B (A only needs to read it) |
| B | A | `asp/decision.lp` as it stands | end of Phase 1B |
| A | B | `twin.to_asp()` output | end of Phase 2A |

## Failure modes to watch

| Symptom | Likely cause |
| --- | --- |
| capability links missing | axiom not OWL 2 RL, or reasoned graph discarded |
| capability links asserted on M1–M6 | breaks the "inferred, not asserted" requirement |
| old states linger | `update()` adds without removing |
| actions rejected by simulator | `remember()` not called; IDs became `m1` instead of `M1` |
| ASP has no answer set | a constraint is too strong for the current facts |
| jobs never complete | optimisation missing, or `ready_job` too narrow |
