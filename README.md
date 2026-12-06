# Vicky

Vicky is an Android-first Household expense product for Belgium. It turns multilingual Receipts and manual entries into shared Expenses, deterministic spending insights, and one recurring shopping list. Vicky uses Flutter and Supabase and supports English, Dutch, French, and EUR.

## One product, two experiences

The **Direct experience** provides conventional Flutter screens for Dashboard, Expenses, Shopping List, and Settings. It remains available regardless of agent entitlement.

**Vicky Agent** is an optional Household-paid experience with per-Member opt-in. **Ask Vicky** opens a contextual agent panel rather than a chat-only app. The agent uses the same Expense, Purchase, Refund, insight, categorization, and shopping-list capabilities as the Direct experience, but cannot manage billing, membership, ownership, or Household deletion.

A2UI is limited to adaptive Receipt clarification, change and duplicate review, and variable insights inside the Agentic experience. Every Generated surface has an accessible, localized Flutter fallback.

## Households and trust

- A Household has one Owner and up to four Members; each user belongs to at most one Household during the MVP.
- Members share Expenses, metrics, Household-private corrections, and one shopping list.
- Private conversations belong to each Member. Applied changes create Household-visible Activity entries without publishing private prompts or responses.
- Extracted Expenses remain **Needs review** until explicitly confirmed. Only Confirmed Expenses affect metrics.
- Financial confirmation, uncertain corrections, bulk or destructive actions, and external effects require **Approve / Edit / Cancel**.
- Amounts, totals, Refunds, recurrence dates, and aggregates come from deterministic code.
- Receipts, conversations, corrections, and purchase history are never used for cross-Household learning or global model training.
- The agent is user-initiated and has no proactive or background behavior in the MVP.

## Status

The repository is in **MVP planning**. No application implementation, production billing, or public-beta readiness is implied.

The first agentic MVP uses manually assigned, server-enforced Household entitlements for internal testing. Real billing is required before paid public availability. Belgium, EUR, English/Dutch/French, Android-first delivery, online-only operation, and Supabase remain fixed MVP boundaries.

## Planning

- [Outcome-based MVP backlog](BACKLOG.md)
- [Ubiquitous language](GLOSSARY.md)
- [Shared-domain and optional-agent ADR](docs/adr/0001-shared-domain-optional-agent.md)
- [Implementation issues](https://github.com/wontlearn2codewithme/vicky/issues)
- [Milestones](https://github.com/wontlearn2codewithme/vicky/milestones)
