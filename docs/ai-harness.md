# AI development harness

Vicky supports **OpenCode V2 inside Herdr**, verified with OpenCode 2.5.1 and Herdr 0.9.5 on 2026-12-26. No Copilot or Antigravity configuration is maintained. This is development tooling only; the product-facing Vicky MCP server remains a separate next-iteration idea in [BACKLOG.md](../BACKLOG.md).

## Project setup

Complete the repository [prerequisites and install steps](../README.md#install-and-configure), including `fvm install` and `fvm flutter pub get` from `app/`. The committed files provide:

- `AGENTS.md`: Vicky's canonical project rules.
- `.agents/skills/` and `skills-lock.json`: selected official Flutter and Dart skills with full source-commit pins.
- `opencode.jsonc`: the local/remote MCP servers.
- `.opencode/agents/`: specialist planning roles and the restricted delivery coordinator.
- `.agents/scripts/local_planning.py`: the direct local planning entry point.
- `.agents/clear/` and `.agents/scripts/`: the pinned CLEAR checker, Vicky vocabulary, fixtures, validated issue hand-off scripts, and deterministic Quantified Tasks validator.
- `docs/agents/`: GitHub issue publication, triage labels, and Quantified Tasks planning/routing instructions.
- `skills_lint.yaml`: repository-skill validation rules.

Restore or verify the locked skills from the repository root:

```sh
npx --yes skills@1.12.2 install --frozen-lockfile --agent universal
```

Lint them from `app/`:

```sh
fvm dart run skills_lint --config ../skills_lint.yaml
```

The project skills are committed, so a normal checkout needs no skill download. OpenCode discovers them in `.agents/skills/`. CI runs both checks and the Flutter accessibility smoke test.

## Global Herdr and AI Hero setup

These user-scoped skills live in `~/.agents/skills/` and are intentionally separate from Vicky's committed skills and CI. The global lock is `~/.agents/.skill-lock.json`.

Before changing an existing installation, inspect it and preserve any `modified` skills. `skills check` is read-only but exits 1 for ordinary upstream updates as well as local changes, so inspect its JSON rather than treating every nonzero exit as a local edit:

```sh
npx --yes skills@1.12.2 list --global --json
npx --yes skills@1.12.2 check --global --json
```

Install the complete 39-skill AI Hero catalog and the official Herdr skill at the reviewed revisions:

```sh
npx --yes skills@1.12.2 add mattpocock/skills@688f28b1fffc493a91d0d92f4a41ec1a8a853194 \
  --skill '*' --agent opencode --global --yes
npx --yes skills@1.12.2 add herdrdev/herdr@2ecf19a92fc3a7fff75b6ce3655ef04f4625ec01 \
  --skill herdr --agent opencode --global --yes
```

The Herdr skill controls panes only when `HERDR_ENV=1`; it must not control a terminal outside Herdr. Do not run `setup-matt-pocock-skills` automatically as part of this setup.

Install Herdr's OpenCode integration and inspect its status:

```sh
herdr integration install opencode
herdr integration status
```

Restart the OpenCode TUI after installing or updating the integration. Lifecycle reporting is TUI-local and is not available in Mini or headless clients. The installation on 2026-12-26 reported `opencode: current (v13)`; the status command is authoritative for later Herdr releases.

### Skill trust

Installation is not a safety endorsement. Agent skills run with the agent's permissions, and installer audit results require review before invocation. At the pinned revisions, the audits reported critical findings for AI Hero `triage`, `ea`, and `improve-codebase-architecture`, high findings for `diagnosing-bugs` and `wizard`, and a critical Snyk finding for official `flutter-setup-localization`. In particular, review any workflow that checks out or executes code from an external pull request. No flagged workflow is run by the harness setup itself. Reinspect skill contents and audit findings when moving a pin.

## MCP configuration

Run OpenCode from the repository root inside Herdr. `opencode.jsonc` starts the Dart server from `app/` with:

```text
../.fvm/flutter_sdk/bin/dart mcp-server --enable dart_format --enable run_tests
```

The repository-relative executable uses the SDK installed by `fvm install`, so the server does not depend on an undocumented global Dart SDK or on `fvm` being on OpenCode's `PATH`. Formatting and test execution are enabled explicitly because the upstream server disables them by default. Analysis, LSP, DTD, hot reload, and other default tools remain enabled. The upstream Dart MCP server is experimental and is updated with the Flutter/Dart SDK, not through a separate package dependency.

Developer Knowledge uses `https://developerknowledge.googleapis.com/mcp` anonymously, with OAuth disabled. It supports official-document `search_documents` and `get_documents` calls without secrets. Anonymous use has shared per-IP quotas and does not provide `answer_query`; authenticated setup is intentionally outside this harness.

Check connection status with:

```sh
opencode mcp list
```

A connected status alone does not verify tool behavior. In a fresh OpenCode session inside Herdr, exercise each tool against the foundation app:

1. `analyze_files`: analyze `app/` and inspect the returned diagnostics.
2. `lsp`: resolve workspace symbol `SupabaseConfig` and confirm `app/lib/supabase_config.dart` is returned.
3. `dart_format`: format the project roots, then confirm `git diff` contains no unintended formatting changes.
4. `run_tests`: run `app/test` and confirm every test passes.
5. `search_documents`: query `Flutter accessibility testing` and confirm an official Flutter document is returned.

For Herdr itself, confirm `HERDR_ENV=1`, invoke the `herdr` skill for a read-only workspace or pane inspection, and check `herdr agent list` for the OpenCode pane. Test native session restoration only in a quiet maintenance window: restarting the Herdr server terminates running pane processes before sessions are resumed.

On 2026-12-26, a fresh OpenCode 2.5.1 TUI inside Herdr 0.9.5 completed all five MCP checks: analysis returned no errors, `SupabaseConfig` resolved to the expected file, formatting reported zero changes, all 7 tests passed through `run_tests`, and Developer Knowledge returned the official accessibility-testing guide. The Herdr skill loaded with `HERDR_ENV=1`, and Herdr recorded the OpenCode native session ID and completion state. Native session restoration was not restarted or tested.

## Issue-driven planning and CI identity

[Agent delivery workflows](agent-workflows.md) defines discovery hand-offs, manual planning, implementation labels, role models, CLEAR validation, concurrency, and human approval gates. Planning runs only through explicit maintainer dispatch; design and implementation labels remain reserved for #52 and #53. [Quantified Tasks planning and routing](agents/quantified-tasks.md) defines the issue scores and Vicky's direct/planned route policy. Repository instructions chain the global discovery and generation skills without modifying those skills.

Validate a generated issue body with `python3 .agents/scripts/quantified_task.py <issue-body.md>`, adding `--bug` or `--planning-handoff-approved` when applicable. The validator checks structure and scores and calculates derived values; it does not replace maintainer review or future stage preflights.

Agent model calls use the `vicky-agents` GitHub environment and short-lived OIDC tokens from the workflow's **Sign in to OpenCode** step. No long-lived OpenCode API key or Supabase deployment secret belongs in that environment. The existing `development` environment remains dedicated to Supabase deployment and its credentials.

Run the deterministic planning checks from the repository root:

```sh
python3 -m pip install --requirement .agents/clear/requirements.txt
shasum -a 256 -c .agents/clear/SHA256SUMS
python3 -m unittest discover -s .agents/clear/tests -v
opencode debug agents
```

The Actions validation job runs the same checks without model credentials. The separate planning job runs only through manual dispatch, requires `id-token: write`, `contents: read`, and `issues: write`, and publishes only validated CLEAR output.

## Accessibility workflow

OpenCode has no official specialized Flutter Accessibility agent in this setup. Vicky instead uses:

- `app/test/accessibility_test.dart` with `androidTapTargetGuideline`, `labeledTapTargetGuideline`, and `textContrastGuideline` as the foundation smoke test.
- Similar guideline coverage beside widget tests as screens gain interactions, plus semantics inspection through Dart MCP when it helps diagnose a concrete issue.
- TalkBack and [Android Accessibility Scanner](https://docs.flutter.dev/ui/accessibility/accessibility-testing) checks for real screens and Generated-surface fallbacks.

This workflow provides repeatable checks, not the isolated specialized-agent experience. Automated guidelines do not replace manual assistive-technology review.

## Source and instruction review

Reviewed on 2026-12-26; planning-workflow sources added on 2026-12-28 and Quantified Tasks sources reviewed on 2026-12-29:

| Source | Pin or current revision |
|---|---|
| Flutter SDK / Dart SDK | Flutter 3.50.2 / Dart 3.14.2 via `.fvmrc`; FVM 4.3.2 |
| `flutter/agent-plugins` | `4525385100af3536abbe04230bcf2fea265ae56d` |
| `dart-lang/skills` | `f8b0bb938461e87c0fd0bd440f9777b7febc6c76` |
| `mattpocock/skills` (AI Hero) | `688f28b1fffc493a91d0d92f4a41ec1a8a853194` |
| `herdrdev/herdr` | `2ecf19a92fc3a7fff75b6ce3655ef04f4625ec01` (`v0.9.5`) |
| `github/awesome-copilot` | `72b50b3a8e3730d0d4f715cb8202740894414f74` |
| Skills CLI | 1.12.2 (requires Node.js 22.20.0 or newer) |
| OpenCode CLI for Actions | 2.5.1 |
| actionlint | 1.7.12; archive SHA-256 pinned in `.github/workflows/agent-planning.yml` |
| CLEAR checker / specification | Checker 0.4.0 with v0.3 statement rules; source hashes in `.agents/clear/SHA256SUMS` |
| Quantified Tasks | Overview, planning, estimation, stability, and rules pages reviewed 2026-12-29; links in `docs/agents/quantified-tasks.md` |
| OpenCode Console OIDC | `vicky-agents` environment; reviewed 2026-12-28 |
| `skills_lint` | 0.5.5 |
| Effective Dart | Dart 3.14 page, last updated 2026-12-11 |
| Flutter architecture recommendations | Flutter 3.50 page, last updated 2026-11-20 |

The complete Awesome Copilot `dart-n-flutter.instructions.md` was compared across Style, Documentation, Usage, Design, separation of concerns, data handling, app structure, and testing. The outcome is:

- Follow current [Effective Dart](https://dart.dev/effective-dart) by reference instead of maintaining a copied rule list. Add its missing **PREFER using concise constructor syntax** rule. Its current `this.` wording matches the source, and the broader `get` guidance applies to functions as well as methods.
- Treat [Flutter architecture recommendations](https://docs.flutter.dev/app-architecture/recommendations) as recommendations to adapt. Separation of concerns, immutable data, focused tests, and fakes are useful when a concrete feature needs them.
- Do not introduce MVVM, Provider, `go_router`, `freezed`, `built_value`, a repository layer, dependency injection, a domain layer, Commands, or separate API/domain models merely because the generic file recommends them. `AGENTS.md` requires a recorded product need instead.
- Keep Vicky's localization, accessibility, deterministic finance, Household authorization, and server-enforced Approval rules as project-specific additions.

Selected project skills are `flutter-add-widget-test`, `flutter-add-integration-test`, `flutter-build-responsive-layout`, `flutter-fix-layout-issues`, `flutter-implement-json-serialization`, `flutter-setup-localization`, `dart-add-unit-test`, `dart-run-static-analysis`, `dart-use-pattern-matching`, `dart-use-primary-constructors`, and `dart-write-documentation`. Architecture/routing, widget-preview, HTTP, FFI, mock-generation, and unrelated CLI skills were omitted because they conflict with the current foundation or have no concrete use case.

## Updates

The maintainer changing the SDK or harness owns the update. Recheck the primary sources, review skill contents and audit findings, move full commit pins deliberately, update the review date and tested versions, and run every check above. Do not use an unpinned `skills update` to move project or global sources implicitly. Update `AGENTS.md` when project commands, architecture boundaries, or quality requirements change.
