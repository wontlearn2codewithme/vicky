# Quantified Tasks planning and routing

Use this file when creating, refining, estimating, or routing a GitHub issue. Quantified Tasks (QT) supplies the scoring method; Vicky's direct/planned thresholds are local routing policy, not QT requirements.

## Task boundaries

Estimate a single actionable Task, never an Epic. Include every Definition-of-Done Phase in the assessment. Extract a subtask when work has a separately reviewable deliverable, then rescore the parent to exclude that subtask instead of counting the work twice.

Vicky uses the two-week reference period to calibrate Distance without creating sprint commitments:

| Score | Distance | Friction | Relativity |
|---|---|---|---|
| 1 | Under 1 day | Tutorial-like support and precedent | Virtually no unknowns |
| 2 | 1–2½ days | Good references and close precedent | A few identifiable unknowns |
| 3 | 3–5 days | Limited references or significant innovation | Several unknowns, but feasible |
| 4 | 6–10 days | Sparse references or mostly innovation | Extensive unknowns; resolve some before completion |
| 5 | More than 10 days; decompose | Uncharted territory; perform a Spike | Black hole; abandon or refactor the Task |

Distance assumes complete proficiency and knowledge. Do not hide developer experience, missing support, or uncertainty in Distance: Friction and Relativity carry those factors. Use `Triage` for an unassessed Impact, Gravity, Distance, Friction, or Relativity; `1` is an assessed score, not an unknown.

Impact measures importance to the whole Solution and Gravity measures importance to the next Release. The maintainer, acting as Product Owner, approves both before implementation. Planning agents may propose values but cannot change approved values without maintainer involvement. Vicky's existing `priority: P0/P1/P2` labels remain roadmap metadata rather than QT's separate p0–p5 Priority scale.

## Canonical issue section

Keep the three estimation components in the issue body. Only Gravity and Relativity require rationales. Bugs additionally require numeric Origin and Caught scores; those fields have no Triage value.

```markdown
<!-- agent:quantified-task:start -->
Impact: 3
Gravity: 3
Distance: 2
Friction: 2
Relativity: 1
Gravity rationale: This could improve the next release when capacity permits.
Relativity rationale: The existing seam is understood and no material unknown remains.
<!-- agent:quantified-task:end -->
```

For a bug, add `Origin: <1-5>` and `Caught: <1-5>` before the end marker. Use `1 = Planning`, `2 = Design`, `3 = Implementation`, `4 = Verification`, and `5 = Production` for the phases in which the defect was introduced and detected. Caught must not precede Origin.

Validate a saved issue body from the repository root:

```sh
python3 .agents/scripts/quantified_task.py path/to/issue-body.md
```

Add `--bug` for a defect or `--planning-handoff-approved` after maintainer approval of the Planning hand-off. The command validates the section, calculates derived values, and reports the QT route. It does not check issue permissions, dependencies, acceptance criteria, or the definition of ready; stage workflows must check those separately.

## Deterministic calculations

Preserve Distance, Friction, and Relativity even when Energy Points are reported:

```text
Energy Points = (Distance + Friction) × Relativity
Issue Volatility = (Caught − Origin) × Impact
```

`.agents/scripts/quantified_task.py` owns these calculations. Planning agents report component scores and evidence, not authoritative derived totals. Vicky does not use Solution Volatility as an agent-routing score or maintain a Volatility dashboard in this workflow.

## Vicky route policy

`evaluate_route` returns one of these outcomes:

| Outcome | QT conditions |
|---|---|
| `direct` | All five scores assessed and Distance, Friction, and Relativity are each at most 2 |
| `plan` | Planning is needed before a planned route can be approved |
| `planned` | All five scores are assessed, the Planning hand-off is approved, Distance and Friction are at most 4, and Relativity is at most 3 |
| `decompose` | Distance is 5 |
| `spike` | Friction is 5 |
| `resolve-unknowns` | Relativity is 4 or 5 |
| `not-ready` | Impact, Gravity, Distance, Friction, or Relativity is Triage |

Energy Points never override component caps. For example, `(d4 + f4) × r1 = 8` still requires planning, and `(d1 + f1) × r4 = 8` still requires uncertainty resolution.

Direct execution also requires a single actionable issue, clear acceptance criteria, completed blockers, satisfied definition of ready, and coverage of every Definition-of-Done Phase. Planned execution additionally requires the approved Planning hand-off. A maintainer may escalate direct work to planning, but a stage label cannot waive a stop case.

When unknowns are eliminated while working on the same Task, retain its original Relativity so the score accounts for that work. A separately estimated Spike or extracted subtask is different; rescore the parent without double counting after extraction.

## Planning hand-offs

When proposing a score change, record its old and new values. Include supporting evidence for Gravity and Relativity recommendations. Leave canonical issue values unchanged until maintainer review. Planning completion supplies requirements and recommendations; it does not apply stage or route-approval labels.

## Sources

Reviewed 2026-12-29:

- [Overview](https://www.quantifiedtasks.org/p/overview)
- [Planning](https://www.quantifiedtasks.org/p/planning)
- [Estimation](https://www.quantifiedtasks.org/p/estimation)
- [Stability](https://www.quantifiedtasks.org/p/stability)
- [Rules and glossary](https://www.quantifiedtasks.org/p/rules)
