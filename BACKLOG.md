# Vicky MVP Backlog

Vicky is an Android-first Household expense product for Belgium. One shared Flutter and Supabase domain supports a conventional Direct experience and an optional Household-paid, per-Member opt-in Vicky Agent. UI localization ships in English, Dutch, and French; amounts are EUR.

Issue #27 selected the extraction direction (#46) and the A2UI hosting topology (#47, ADR 0003) before production agent implementation. The discontinued Flutter genui package is not used. Decision (2026-12-26, #47, ADR 0003): Option A (Dart a2ui_agent in Flutter + Edge broker) with OpenCode Models pay-as-you-go inference; Option B is a preflight fallback only, and premium quality is model routing in the broker (#48), not a second topology. Runtime verification is deferred to #34/#35.

## Working agreement

- **Milestones:** dependency-gated outcomes, not fixed dates or fixed-scope promises.
- **Estimates:** the previous six-sprint calendar and 125-point commitment are retired. New and refined agent-routed issues use Quantified Tasks Distance, Friction, and Relativity as defined in [Quantified Tasks planning and routing](docs/agents/quantified-tasks.md). Its two-week reference calibrates Distance without creating delivery commitments; historical estimate labels remain unchanged.
- **Priorities:** P0 is required for the Android internal-testing MVP; P1 follows internal testing or is required before paid public availability; P2 is discovery or later roadmap work.
- **Ordering:** dependencies and user value determine order. Do not start an issue before its dependencies and acceptance criteria are ready.
- **Scope:** the first agentic MVP proves core Household workflows in both experiences. Later product lanes remain visible without blocking that proof.

## Definition of ready

- User value and acceptance criteria are clear.
- Dependencies are completed or have an agreed testable seam.
- Household role, membership, RLS, authorization, and deletion impact are understood.
- Agent entitlement, opt-in, private-conversation, Activity entry, and provider-data impact are classified where applicable.
- Approval, record-version, idempotency, and undo behavior are explicit for every agent write.
- Generated surfaces have an accessible, localized Direct Flutter fallback.
- The issue has a testable outcome and any needed timebox.

## Definition of done

- Acceptance criteria pass and the change is reviewed and merged.
- Relevant unit, integration, policy, evaluation, or workflow tests run in CI.
- Cross-Household and revoked-member access are denied; every agent tool revalidates acting-Member permissions.
- User-facing behavior is localized and checked for accessibility, including Generated-surface fallback.
- Financial results are deterministic and generated claims identify supporting Household evidence.
- Model payloads are minimized and no data is used for cross-Household learning or global model training.
- New data access preserves RLS, private storage, conversation retention, Activity entry, and deletion guarantees.
- Setup, architecture, source review dates, or known-limit documentation changes when behavior changes.

## Outcome milestones

| Milestone | Issues | Outcome |
|---|---|---|
| **M1 — Foundation and binding decisions** | #1, #2, #27, #28, #38, #50; #29–#31 under #1; #41–#42 under #2; #51–#55 and #58 under #50 | Runnable Flutter/Supabase foundation, canonical glossary and ADR, AI development harness, EU environments, extraction direction, A2UI A/B hosting decision, design contracts, and specialist delivery workflows |
| **M2 — Secure Household shell** | #3–#5, #32 | Authenticated Owner/Member access, one-Household membership, five-person limit, membership lifecycle and audit, Household RLS/private storage, and localized Expenses navigation |
| **M3 — Complete Direct Household product** | #6–#15 | Shared manual and extracted Expenses, explicit review/confirmation, fixed categories, deterministic metrics, one shared list, Refunds, and recurrence |
| **M4 — Optional Vicky Agent** | #33–#36 | Manual entitlement and per-Member opt-in, contextual A2UI panel, private conversations, grounded reads/drafts, guarded writes, Activity entries, and undo |
| **M5 — Data lifecycle, evidence, and Android internal release** | #16–#20 | Account/Household deletion, Belgian extraction evidence, Household and agent privacy/safety gates, accessibility, and reproducible Android internal release |

## P0 — Android internal-testing MVP

| Issue | Milestone | Title |
|---|---|---|
| #1 | M1 | Bootstrap Vicky Flutter/Supabase foundation and architecture docs |
| #2 | M1 | Configure EU Supabase, extraction, and agent environments |
| #27 | M1 | Compare extraction providers and spike the two A2UI hosting options |
| #28 | M1 | Establish the Vicky design system and agent-panel foundations |
| #38 | M1 | Establish the Flutter and Dart AI development harness |
| #50 | M1 | Establish the Vicky specialist agent delivery workflow |
| #3 | M2 | Implement household expense schema, private storage, and RLS |
| #4 | M2 | Add member authentication and household-aware sessions |
| #5 | M2 | Build the localized household Android shell with Expenses navigation |
| #32 | M2 | Implement household membership lifecycle, roles, and administrative audit |
| #6 | M3 | Create and edit shared household expenses manually |
| #7 | M3 | Build shared expense history, details, and individual deletion |
| #8 | M3 | Add household receipt image/PDF capture and private uploads |
| #9 | M3 | Integrate Mistral OCR 3 + annotations through Supabase Edge Functions |
| #10 | M3 | Build extraction review, correction, and financial confirmation |
| #11 | M3 | Add the fixed line-item taxonomy and household-private corrections |
| #12 | M3 | Build the household monthly dashboard with deterministic reconciled metrics |
| #13 | M3 | Implement one shared household shopping list and purchase-history reuse |
| #14 | M3 | Add linked negative refund expenses to household records |
| #15 | M3 | Add recurring items to the shared household list |
| #33 | M4 | Enforce household agent entitlement and per-member opt-in |
| #34 | M4 | Build the contextual Vicky Agent panel and allowlisted A2UI catalog |
| #35 | M4 | Implement permission-scoped agent reads, drafts, and grounded insights |
| #36 | M4 | Implement guarded agent writes, approvals, household activity, and undo |
| #16 | M5 | Implement account, private-data, and owner-only household deletion |
| #17 | M5 | Benchmark Belgian receipt extraction and correction workflows |
| #18 | M5 | Verify household, agent, and provider privacy/security gates |
| #19 | M5 | Test household collaboration, agent safeguards, calculations, RLS, and accessibility |
| #20 | M5 | Prepare the Vicky Android internal-testing release |

### Foundation sub-issues

#29, #30, and #31 are implementation tasks under #1. They preserve the pinned Flutter application, local Supabase, and GitHub Actions foundation specification.

#41 and #42 are implementation tasks under #2. They link the hosted Frankfurt development project, separate local/dev/future-prod configuration, and configure CI deployment and Edge Function secrets. Provider-specific credential management and timeouts stay in #27, #9, and #35.

#51–#55 and #58 are implementation tasks under #50. They add the CLEAR planning hand-off, discovery and Quantified Tasks routing, OpenPencil design workflow, atomic-design pilot, independent PR reviews, and operational/knowledge verification in dependency order. Each actionable issue has one deliverable and a fresh main-targeted branch. Publication creates reviewed backlog work, not automatic agent execution; future stages require the approved label pair documented in [Agent delivery workflows](docs/agent-workflows.md).

## P1 — After Android internal testing

| Issue | Track | Title |
|---|---|---|
| #21 | Platform parity | Validate Vicky iOS feature parity after Android internal testing |
| #22 | Platform parity | Validate Vicky web feature parity |
| #23 | Platform parity | Validate Vicky desktop feature parity |
| #37 | Paid availability | Implement real household billing before paid public availability |

## P2 — Later product lanes

| Issue | Title |
|---|---|
| #24 | Explore a self-hosted Vicky edition with local OCR and user-controlled storage |
| #25 | Explore cheaper-alternative recommendations and product matching |
| #26 | Explore a human-approved retailer shopping agent |
| #48 | Explore entitlement-based premium model routing in the Edge broker |

## Next-iteration ideas

These are unrefined possibilities, not committed scope or scheduled work. Refine them into prioritized issues before implementation.

- iPhone support, building on #21.
- Tablet support, including iPad and Android tablets.
- Web support, building on #22.
- Desktop support, building on #23.
- Vicky Agent handling grocery shopping, building on #26.
- Widen Receipt, Expense, product-matching, and shopping workflows beyond grocery shops to electronics, furniture, office supplies, and brico/DIY supplies.
- A Vicky MCP server for approved external tools and integrations.
- Chat integrations for WhatsApp, Slack, Microsoft Teams, Telegram, and other chat platforms.

## MVP non-goals

- Multiple Household memberships per user, more than five members, or configurable Household roles.
- Offline editing/synchronization, additional release platforms, and local/self-hosted deployment.
- Custom category taxonomies, multiple named shopping lists, recurrence notifications, and proactive agent behavior.
- Agent control of billing, invitations, member removal, ownership transfer, account deletion, or Household deletion.
- Automatic financial confirmation, silent rewrites of Confirmed history, or ungrounded financial calculations.
- Autonomous payment or final retailer-order submission.
- Cross-Household learning or global model training.
- Real payment integration during Android internal testing; #37 gates paid public availability instead.
- Cheaper alternatives, retailer carts, and local deployment in the first agentic MVP; these remain later product lanes rather than permanent exclusions.

## Release gates

Feature completion alone does not authorize release.

**Android internal testing** requires the M1–M5 outcomes, reproducible builds, server-enforced manual entitlements, documented limitations, and no development secrets or client entitlement overrides.

**Real-user processing** requires verified provider EU/data-use/no-training terms, Household RLS and private-storage checks, deletion tests, Belgian Receipt benchmarking, and documented extraction and agent limitations.

**Public agent availability** additionally requires Household isolation, private-conversation checks, grounded deterministic insights, approval/version/idempotency/undo tests, prompt-injection evaluation, accessible A2UI fallback, task-quality evidence, and acceptable latency and cost.

**Paid public availability** requires #37, including production billing, entitlement reconciliation, cost limits, downgrade handling, and clear usage feedback.

## Architecture

- [Ubiquitous language](GLOSSARY.md)
- [Shared-domain and optional-agent ADR](docs/adr/0001-shared-domain-optional-agent.md)
