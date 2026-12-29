# Vicky project instructions

## Context

- Before changing product terminology, domain behavior, or agent workflows, read [GLOSSARY.md](GLOSSARY.md), [BACKLOG.md](BACKLOG.md), the [shared-domain and optional-agent ADR](docs/adr/0001-shared-domain-optional-agent.md), and other relevant ADRs in [docs/adr/](docs/adr/).
- Follow current [Effective Dart](https://dart.dev/effective-dart), including concise constructor syntax. Match the existing code and keep changes small.

## Foundation

- Keep the foundation small: introduce a router, state-management or dependency-injection framework, code generation, or repository pattern only for a concrete product need recorded in an issue.
- Use the pinned SDK through FVM. Run Flutter and Dart commands from `app/`, and never put service-role keys, provider credentials, or other secrets in client configuration.
- Add or update tests for behavior changes. Before finishing Dart or Flutter work, run:
  - `fvm dart format --output=none --set-exit-if-changed .`
  - `fvm flutter analyze --fatal-infos --fatal-warnings`
  - `fvm flutter test test`
- When launching Flutter for MCP runtime inspection, pass `--print-dtd`. Hot reload UI and simple-method changes under `lib/`; hot restart after changing `main()`, state initialization, or global/static state.

## Agent delivery workflows

- Read [docs/agent-workflows.md](docs/agent-workflows.md) before changing issue-driven agents, labels, CI identity, or CLEAR communication.
- Planning runs only through explicit maintainer dispatch. Future implementation stages use GitHub issue labels, not Git tags, and wait for their implementation tickets.
- Agent jobs use the `vicky-agents` GitHub environment for short-lived OIDC model credentials. The `development` environment remains dedicated to Supabase deployment secrets.
- Validate agent-authored hand-offs with the Vicky CLEAR vocabulary before publishing. Never let model output directly update issues, branches, or pull requests.
- After `grill-with-docs` reaches confirmed shared understanding, offer `to-spec` or `to-tickets` and wait for the user's selection. Continue substantial specifications through `to-tickets`; keep global skills unchanged.
- When creating or refining issues, follow [GitHub issue tracker](docs/agents/issue-tracker.md), [Triage and agent-route labels](docs/agents/triage-labels.md), and [Quantified Tasks planning and routing](docs/agents/quantified-tasks.md). Publish generated work with `needs-triage`, then inspect and remove any unapproved default stage label after the skill returns.
- When #53 activates implementation, implementation owners invoke `@implement <issue/spec>` explicitly. Its bounded pre-review never replaces independent #54 reviews; planners, designers, and independent QA do not invoke it.

## Product boundaries

- Localize user-facing workflows in English, Dutch, and French, use EUR, and check accessibility. Every Generated surface needs an accessible, localized Direct Flutter fallback.
- Calculate amounts, totals, Refunds, recurrence dates, and aggregates in deterministic code, never from model output.
- Enforce Household authorization and RLS on the server for every data access. Revalidate the acting Member's permissions for every agent tool.
- Require a server-held Proposal and explicit Approval for every consequential agent write. Client state alone is not authorization.
