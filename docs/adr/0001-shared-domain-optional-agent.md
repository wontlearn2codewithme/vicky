# Shared domain with an optional agent

Vicky will be one Flutter and Supabase product with one Household-owned domain, a conventional Direct experience, and an optional Household-entitled Vicky Agent with per-Member opt-in. A2UI is restricted to adaptive Generated surfaces inside the Agentic experience, while privileged tools, deterministic financial rules, approvals, and Household authorization remain server-enforced; this preserves direct control and avoids making model output the application or its source of truth.

## Considered Options

- A separate agent application was rejected because it would duplicate the domain and make opt-out meaningless.
- A chat-only or generated whole-app interface was rejected because routine workflows need stable, accessible screens and a model-independent fallback.
- Generating arbitrary Flutter or web code was rejected in favor of a small allowlisted A2UI catalog.

## Consequences

Direct and agent workflows must use the same domain operations and authorization rules. Every Generated surface needs an accessible localized Flutter fallback, and every consequential agent write needs a server-held Proposal and explicit Approval. The M1 spike in #27 chooses only between A2UI compilation in Flutter or Supabase Edge Functions; it does not reopen these product boundaries.
