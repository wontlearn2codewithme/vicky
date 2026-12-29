# Triage and agent-route labels

Only repository users with write, maintain, or admin permission may authorize an agent route. Issue-body review text is audit metadata, not authorization by itself.

| Label | Meaning |
|---|---|
| `needs-triage` | Generated or incoming work awaits maintainer review |
| `ready-for-design` | Selects the future #52 design stage |
| `ready-for-agent` | Selects the future #53 implementation stage |
| `agent-approved: direct` | Maintainer approved the direct QT route and current issue contents |
| `agent-approved: planned` | Maintainer approved the Planning hand-off and planned route |
| `agent-in-progress` | One agent stage currently owns the issue |
| `agent-blocked` | A started stage failed or exhausted its permitted attempts |

Execution requires exactly one stage label and one route-approval label:

```text
ready-for-design + agent-approved: direct
ready-for-design + agent-approved: planned
ready-for-agent  + agent-approved: direct
ready-for-agent  + agent-approved: planned
```

Planning starts only through explicit maintainer dispatch and needs neither pair. Generated issues start with `needs-triage` and no stage or route-approval label.

Future #52/#53 workflows validate the label pair, actor permission, QT route, single-purpose deliverable, Planning hand-off where required, and native blockers before OIDC sign-in. An invalid route returns **not run**, removes the stage label, restores `needs-triage`, and records a CLEAR explanation without model spending. Removing the stage label prevents repeated event triggers; the maintainer must review and apply a fresh label pair after corrections.

Use `agent-blocked` only after a started stage fails. Do not use it for an invalid route that never ran.

Existing `priority: P0/P1/P2` and `area:` labels remain independent of agent routing. Historical `estimate:` labels remain on old issues but are not applied to newly generated QT issues.
