# EU region and environment separation

Vicky's hosted development project runs in Supabase's Central EU (Frankfurt, `eu-central-1`) region on the Free plan, chosen for proximity to Belgian Households and EU data residency. Region is fixed at project creation; moving later requires recreating the project and migrating data. Local, development, and future production environments share one application and one Supabase baseline and differ only in the two public-safe dart-define values (`SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`) supplied through per-environment config files.

Selecting an EU region is a data-residency choice, not a claim of GDPR compliance. Compliance is verified through the provider, retention, deletion, and contractual gates in #18, including regional Edge Function invocation once functions exist.

## Considered Options

- Ireland, Paris, and Stockholm are also EU member-state regions but were rejected in favor of Frankfurt's proximity to Belgium.
- A non-EU region was rejected because Household Receipt data must stay in the EU.
- Per-environment application code, flavors, or build variants were rejected because the existing define-from-file mechanism already separates environments without duplication.
- A paid plan for development was deferred: Free-plan inactivity pausing is acceptable before internal testing and is documented with restore steps.

## Consequences

The development project ref (`ufnqiwxsfpbzjxtulsbh`) and its publishable key are public-safe and committed in `app/config/dev.example.json`; production values remain placeholders until a production project exists. Free-plan projects pause after roughly one week of inactivity and must be restored before use; teardown and recreation steps live in `docs/infrastructure.md`. Client configuration can never override Household entitlement or provider policy: entitlement is server-enforced (#33) and provider credentials live only in Supabase Edge Function secrets (#42, #9, #35).