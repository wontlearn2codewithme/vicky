# TicketWise MVP Backlog

TicketWise is an Android-first, single-user household expense tracker for Belgium. The cloud MVP uses Flutter and Supabase; #27 compares Azure AI Document Intelligence with a custom OCR + LLM pipeline before the extraction architecture is finalized. UI localization ships in English, Dutch, and French; amounts are EUR.

## Working agreement

- **Sprint length:** two weeks. Dates below are an initial sequence, not a commitment.
- **Estimates:** relative Fibonacci story points, not hours. Re-estimate after refinement and use observed velocity after each sprint.
- **Priorities:** P0 is required for the Android MVP; P1 follows platform validation; P2 is discovery or later roadmap work.
- **Ordering:** dependencies and user value determine order within a sprint. Do not pull an issue into progress before its dependencies and acceptance criteria are ready.
- **Cadence:** sprint planning at the start, a short daily synchronization, mid-sprint backlog refinement, and review plus retrospective at the end.

## Definition of ready

- User value and acceptance criteria are clear.
- Dependencies are completed or have an agreed testable seam.
- Privacy, authorization, and data-deletion impact are understood.
- The issue is estimable and small enough to finish within one sprint.

## Definition of done

- Acceptance criteria pass and the change is reviewed and merged.
- Relevant unit, integration, policy, or workflow tests run in CI.
- User-facing behavior is localized and checked for accessibility.
- New data access preserves RLS/private-storage guarantees and deletion behavior.
- Setup, architecture, or known-limit documentation changes when behavior changes.

## Initial sprint plan

| Milestone | Provisional due date | Points | Outcome |
|---|---:|---:|---|
| Sprint 1 — Foundation | 2026-12-20 | 31 | Runnable foundation, secure schema, authentication, UI/UX design system, and localized app shell |
| Sprint 2 — Manual expenses | 2027-01-03 | 18 | Manual purchase fallback, history/deletion, and private source uploads |
| Sprint 3 — Receipt OCR | 2027-01-17 | 26 | Extraction cost/provider exploration, receipt processing, correction workflow, and line-item categories |
| Sprint 4 — Insights and shopping | 2027-01-31 | 13 | Reconciled metrics and shopping-list essentials |
| Sprint 5 — Refunds and recurrence | 2027-02-14 | 13 | Linked negative refunds, recurring items, and account deletion |
| Sprint 6 — Android release hardening | 2027-02-28 | 24 | Belgian benchmark, privacy/security gates, tests, and internal release |
| **MVP total** | | **125** | |

Re-plan at every sprint boundary. In particular, schema, authentication, and extraction work may change later sequencing; do not treat the calendar as a fixed-scope/fixed-date promise.

## P0 — Android MVP

| Issue | SP | Planned sprint |
|---|---:|---|
| #1 Bootstrap Flutter and Supabase project foundation | 5 | Sprint 1 |
| #2 Configure EU Supabase development environment and secrets | 3 | Sprint 1 |
| #3 Implement expense domain schema, private storage, and RLS | 8 | Sprint 1 |
| #4 Add email magic-link authentication and session handling | 5 | Sprint 1 |
| #5 Build the localized Android app shell | 5 | Sprint 1 |
| #28 Explore and establish the TicketWise UI/UX design system | 5 | Sprint 1 |
| #6 Create and edit manual expenses with line-item amounts | 8 | Sprint 2 |
| #7 Build expense history, details, and individual deletion | 5 | Sprint 2 |
| #8 Add receipt image/PDF capture and private uploads | 5 | Sprint 2 |
| #9 Integrate Azure receipt extraction through Supabase Edge Functions | 8 | Sprint 3 |
| #10 Build extraction review, correction, and confirmation | 8 | Sprint 3 |
| #11 Add line-item taxonomy and correction-based suggestions | 5 | Sprint 3 |
| #27 Compare Azure AI costs with a custom OCR + LLM pipeline | 5 | Sprint 3 |
| #12 Build monthly dashboard with reconciled expense metrics | 8 | Sprint 4 |
| #13 Implement shopping-list management and purchase-history reuse | 5 | Sprint 4 |
| #14 Add linked negative refund expenses | 5 | Sprint 5 |
| #15 Add recurring shopping-list items | 5 | Sprint 5 |
| #16 Implement full account and data deletion | 3 | Sprint 5 |
| #17 Benchmark Belgian receipt extraction and evaluate Mindee fallback | 8 | Sprint 6 |
| #18 Verify privacy, security, and provider public-beta gates | 5 | Sprint 6 |
| #19 Test critical workflows, calculations, RLS, and accessibility | 8 | Sprint 6 |
| #20 Prepare Android internal-testing release | 3 | Sprint 6 |

## P1 — Platform rollout

| Issue | SP |
|---|---:|
| #21 Validate iOS feature parity after Android MVP | 5 |
| #22 Validate web feature parity | 5 |
| #23 Validate desktop feature parity | 8 |

## P2 — Discovery and later roadmap

| Issue | SP |
|---|---:|
| #24 Explore self-hosted local OCR and user-controlled storage | 8 |
| #25 Explore cheaper-alternative recommendations and product matching | 8 |
| #26 Explore a human-approved retailer shopping agent | 8 |

## MVP non-goals

Retailer carts or autonomous purchasing, cheaper-alternative recommendations, self-hosted/local OCR, Google Drive storage, offline editing/synchronization, household sharing, custom category taxonomies, multiple named shopping lists, recurrence notifications, subscriptions, advertisements, and native-only features.

## Public-beta gates

Feature completion alone does not authorize public beta. Real-user processing requires verified EU/data-use terms, private storage and RLS checks, individual/account deletion tests, Belgian receipt benchmarking, and documented extraction limitations. No provider's generic accuracy claims substitute for Belgian receipt testing.
