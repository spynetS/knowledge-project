# KRR project — work split and interface contract

**Group:** 2. **Deadline:** not yet known — ask.
**Workspace:** `courses/krr-course/project/provided_code/`
**Brief:** pasted into the session 2026-12-08; key file is `student_code/README.md`.

## Step 0 — do this together before writing any code

Task 1 is a shared task, not someone's half. Output one short document:

1. Entity types, relationships, states, observations, actions, constraints from
   Appendix A.
2. 5–6 competency questions.
3. **The contract below** — agreed names, agreed by both.

Why first: every file after this one depends on the vocabulary. If you skip it,
you will spend an evening renaming predicates.

## The split

| Owner | Tasks | Files they own | Done when |
| --- | --- | --- | --- |
| **A — semantic side** | 2, 3, 4 | `ontology/manufacturing.ttl`, `src/digital_twin.py`, `queries/*.rq` | `owlrl` adds `canPerformOperation` triples from types; SPARQL returns them; state changes replace old values instead of accumulating |
| **B — reasoning side** | 5, 6 | `provided/kg_to_asp.py`, `asp/decision.lp` | a hand-written fact file produces correct `assign/2` for all four constraints |
| **Together** | 7, report | `src/system.py`, report `.tex` | both scenarios run end-to-end; 4–6 page PDF |

Provided, do not edit: `provided/owl_reasoner.py`, `src/asp_reasoner.py`,
`src/web_server.py`, `simulator/`, `tests/test_interfaces.py`.

## Why this seam works

Task 5 is a producer/consumer boundary. B consumes ASP facts; A produces RDF.
So both can start immediately with fake input:

- **B** writes `decision.lp` and tests it with a hand-written `.lp` fact file —
  no KG needed.
- **A** writes the ontology and tests `owlrl` + SPARQL with a hand-built `Graph`
  — no ASP needed.

Neither waits for the other. Only Task 7 needs both.

## Proposed contract — agree or change it in step 0

Namespace: `https://example.org/krr-manufacturing#`

| ASP fact | Meaning | A supplies via RDF |
| --- | --- | --- |
| `capable(m,op)` | machine can perform operation | **OWL-inferred** `canPerformOperation` — never asserted on M1–M6 |
| `machine_state(m,s)` | `idle` / `processing` / `unavailable` | `hasState` on the machine, replaced on update |
| `job_state(j,s)` | `waiting` / `processing` / `completed` | `hasState` on the job |
| `next_op(j,op)` | operation the job needs now | `nextOperation` |
| `completed_op(j,op)` | operation already done | `completedOperations` |
| `job(j)` / `machine(m)` | entity exists | `rdf:type` |

Output, fixed by the provided code and **not negotiable**: `assign(Job,Machine)`
plus `#show assign/2.`. `asp_reasoner.py` turns it into
`{"type":"assign_job", ...}`.

Identifiers: ASP constants from `asp_name()` are lower-case (`m1`, `joba1`).
`DigitalTwin.remember()` must register each job ID in `update()`, otherwise
`simulator_name()` cannot map the decision back to `JobA1`.

## Constraints B must encode in `decision.lp`

- at most one machine per job;
- at most one job per machine;
- only `available` machines, only `suitable` pairs (`capable` + matching `next_op`);
- jobs that are not `ready` get no assignment;
- make progress: prefer more assignments (optional optimisation).

Keep the starter's `#show available/1`, `ready_job/1`, `suitable/2`, `assign/2`.

## Test points

- `python3 -m unittest discover -s student_code/tests -v` — interface only.
- `python3 -m student_code.src.system --scenario simulator/scenarios/normal_flow.json`
- same with `machine_unavailable.json` — this is the one that tests reassignment.
- Dashboard: `.venv/bin/python -m student_code.src.web_server` at port 8001.
