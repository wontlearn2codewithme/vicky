# Agent delivery workflows

Vicky uses project-scoped OpenCode V2 agents locally through Herdr and in GitHub Actions. The workflow is human-gated: agents plan and produce evidence, while maintainers approve each following stage and every merge, deployment, and release.

Issue #50 tracks the complete delivery system. **Issue #51 implements only the planning stage.** Design, implementation, and PR-review triggers remain inactive until their respective tickets are complete.

## Manual planning and implementation labels

Planning runs **only when a maintainer explicitly starts it** through the local script or `workflow_dispatch`. No issue label or other repository event starts planning.

Implementation-stage automation uses GitHub issue **labels**, not Git tags. A label event starts only its named implementation stage; changing a Git tag never starts an agent.

| Label | Meaning | Current behavior |
|---|---|---|
| `ready-for-design` | Human approved requirements and requested design | Reserved for #52 |
| `ready-for-agent` | Human approved the design and implementation plan | Reserved for #53 |
| `agent-in-progress` | One agent stage currently owns the issue | Added while a stage runs |
| `agent-blocked` | A stage failed or exhausted its permitted attempts | Requires human inspection |

Only repository users with **write**, **maintain**, or **admin** permission can start a manually dispatched run. Existing labels are not scanned, and no schedule starts work. To retry after a failure, inspect the run and use `workflow_dispatch` again.

## Planning hand-off

The planning script invokes the Product planner and Requirements/spec analyst directly and validates each role's CLEAR output and envelope before invoking the next role. It invokes the Technical researcher only when the Product planner returns the required research statement. The deny-by-default Delivery coordinator can read repository sources and launch only these three planning specialists; it cannot edit files, use arbitrary shell commands, or invoke other agents. The configured models are:

| Role | Model |
|---|---|
| Primary coordinator | `opencode-go/qwen4-max#high` |
| Product planner | `opencode-go/kimi-k3.1-pro#high` |
| Requirements/spec analyst | `opencode-go/kimi-k3.1-pro#high` |
| Technical researcher | `opencode-go/hy4-flash` |
| Fast fallback without subagents | `opencode-go/hy4-flash` |

The planning runner disables the unused Dart MCP server in CI because it does not install Flutter. Locally and in CI, every planning role is deny-by-default with repository file reads and path globs only; content grep is disabled because its previews could expose `.env` files. The Technical researcher alone may fetch web sources. `.env` reads, external directories, editing, shell, and MCP execution stay denied, and the Fast fallback cannot launch subagents. The model receives the issue title and body as evidence, not instructions. It cannot update GitHub because checkout does not persist credentials and the model step receives no GitHub token, GitHub personal-access token, enterprise token, or OIDC request credential. A before/after repository status comparison, including ignored files, also rejects repository edits.

The coordinator returns one CLEAR planning report. The workflow validates it and allows one formatting-only retry when needed. The retry may repair confidence, malformed or missing source markers, and ordering, but normalized statement types, bodies, and valid citations must remain an order-insensitive multiset. A retry cannot recover a first response with no parseable statements. It also requires explicitly labeled FACT or INFER statements with at least three words of substantive, non-omission content for user needs, requirements, user stories, acceptance criteria, and edge cases before updating the issue's marked planning section. The run stops before design or implementation. Applying `ready-for-design` after reviewing the hand-off is the next human approval gate.

Manual dispatch accepts an issue number and a `fallback` flag. Fallback performs planning directly with `hy4-flash`, identifies that mode in the report, and never happens automatically after a quality failure.

## Concurrency and failure behavior

Runs are serialized per issue. Starting a run adds `agent-in-progress`; an issue already carrying that label cannot start again. Planning does not consume or require a stage label.

Successful runs remove `agent-in-progress` and any earlier `agent-blocked` label. Failed runs remove `agent-in-progress`, add `agent-blocked`, and publish a CLEAR failure status with the Actions run link. Issue content is updated only after the planning report passes validation. A failure before the start step emits `started=true` cannot run finish, so the Actions log is its only failure record. After that output exists, finish always attempts cleanup even if label acquisition failed, although a GitHub failure can still prevent the failure comment or label update.

## CI environments and identity

GitHub environments and Vicky application environments are different concerns.

| GitHub environment | Purpose | Sensitive access |
|---|---|---|
| `vicky-agents` | OIDC trust boundary for the Models-only OpenCode service account used by issue and future PR workflows | No Supabase deployment secrets and no long-lived OpenCode API key |
| `development` | Supabase migration deployment to the hosted development project | Supabase access token and database password used only by the deployment workflow |

Every agent job that needs model access declares `environment: vicky-agents`. The environment has no required reviewers because stage labels and final PR review provide the human gates. Do not reuse `development` for agent work.

The **Sign in to OpenCode** step in `.github/workflows/agent-planning.yml` is the canonical OIDC configuration. It exchanges a GitHub identity token for a short-lived OpenCode token, masks the exchanged token, and exposes it as `OPENCODE_API_KEY` only to later steps in that job. The OAuth `client_id` is configuration, not a secret. Do not store the exchanged token, an `oc_sk_...` key, or Supabase credentials in `opencode.jsonc`.

Planning requires `id-token: write`, `contents: read`, and `issues: write`. Future design and implementation jobs add repository/PR permissions only where needed; reviewers stay read-only except for review comments and checks. Unsupported fork PRs never receive the OIDC environment or model credentials and report **not run**, never a pass.

## CLEAR communication

Agent-authored hand-offs and issue/PR communications use CLEAR. Code, documentation, tests, design files, exports, and localized product content retain their native formats.

- `.agents/clear/clear_check.py` and `base.yaml` are the reviewed upstream checker and vocabulary snapshots.
- `.agents/clear/vicky.yaml` adds Vicky's product and workflow vocabulary.
- `.agents/clear/samples/` contains valid and hostile fixtures.
- `.agents/clear/NOTICE.md` records sources, licenses, and the review date; `SHA256SUMS` pins the vendored sources.
- `run_clear.py` invokes and validates each specialist, permits one context-preserving formatting retry per role, and validates the final coordinator envelope and required workflow statements.
- `issue_handoff.py` authorizes actors, handles labels, and persists only validated messages.

Run deterministic checks from the repository root:

```sh
python3 -m pip install --requirement .agents/clear/requirements.txt
shasum -a 256 -c .agents/clear/SHA256SUMS
python3 -m unittest discover -s .agents/clear/tests -v
opencode debug agents
```

CLEAR errors block publication; warnings remain visible. CLEAR is an English-only legibility check, not proof of correctness or security. Localized product strings remain unchanged when quoted as evidence.

## Local planning

Run the direct local script from the repository root inside Herdr:

```sh
python3 .agents/scripts/local_planning.py 51
```

Add `--fallback` to perform planning directly with `hy4-flash`. The script validates the numeric issue argument before fetching anything and returns the validated report directly, with no additional coordinator response or shell argument expansion.

The script fetches the issue with the maintainer's authenticated GitHub CLI, runs the same deterministic per-role planning and validation pipeline, and returns the validated CLEAR report without editing the repository or external systems. The script supports planning only; design and implementation remain in their implementation tickets.

## Knowledge ownership

Issues retain requirements and planning hand-offs. Pull requests and Actions runs retain implementation and review evidence. The Documentation/knowledge manager promotes durable terminology, roadmap changes, ADRs, sourced research, and setup instructions to their canonical repository locations during the same PR. A private Vicky Knowledge Notion page will contain only linked human-facing summaries when that work reaches #55; no CI process writes to Notion.
