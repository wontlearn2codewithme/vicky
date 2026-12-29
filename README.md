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

The repository contains the **M1 Android and local Supabase foundation**. Product workflows, production billing, and public-beta readiness are not implemented.

The first agentic MVP uses manually assigned, server-enforced Household entitlements for internal testing. Real billing is required before paid public availability. Belgium, EUR, English/Dutch/French, Android-first delivery, online-only operation, and Supabase remain fixed MVP boundaries.

## Development

The Flutter application lives in `app/`; the intentionally empty local Supabase baseline lives in `supabase/`. No domain tables, seed data, or Edge Functions are included.

OpenCode inside Herdr is the supported AI development workflow. Its project rules, pinned skills, MCP servers, global skills, and verification steps are documented in [AI development harness](docs/ai-harness.md). Manual planning, implementation labels, CLEAR hand-offs, and the `vicky-agents` OIDC environment are documented in [Agent delivery workflows](docs/agent-workflows.md).

### Prerequisites

- FVM 4.3.2. Install it with `dart pub global activate fvm 4.3.2` and add `$HOME/.pub-cache/bin` to `PATH` if needed.
- JDK 17, the Android SDK, and an Android emulator or device.
- Node.js 22.20.0 or newer and a running Docker-compatible container runtime.

The repository pins Flutter 3.50.2 with Dart 3.14.2 and Supabase CLI 3.5.0. Vicky uses local ports 55320–55329 so it can coexist with a Supabase project using the default ports; the API is on 55321 and Studio on 55323.

### Install and configure

From the repository root:

```sh
fvm install
fvm flutter config --jdk-dir=/path/to/jdk-17
fvm flutter doctor
npm ci
npx supabase start
npx supabase status
cp app/config/example.json app/config/local.json
```

Edit `app/config/local.json` with the **Publishable Key** reported by `supabase status`. Keep `SUPABASE_URL` as `http://10.0.2.2:55321` for an Android emulator; `10.0.2.2` addresses the host machine. The example file contains only non-secret compilation placeholders, while `local.json` is ignored by Git.

Flutter define-file values are embedded in the client and are public. Never put a service-role key, secret API key, or provider credential in any config file. The hosted development environment uses the same two settings: copy `app/config/dev.example.json` to `app/config/dev.json`; production remains placeholders in `app/config/prod.example.json`. See [Infrastructure and environments](docs/infrastructure.md) for linking, hosted smoke checks, and teardown.

Install Flutter dependencies from `app/`:

```sh
cd app
fvm flutter pub get
```

### Run and smoke-check

Start an Android emulator, find its ID with `fvm flutter devices`, and run from `app/`:

```sh
fvm flutter run --dart-define-from-file=config/local.json -d <android-device-id>
```

A successful launch displays the Vicky placeholder after configuration validation and Supabase initialization. Missing or malformed settings fail before initialization with an error naming the setting.

### Quality checks

GitHub Actions runs these same checks on every pull request and push to `main`; see [Continuous integration](docs/ci.md). Run the application checks from `app/`:

```sh
fvm dart format --output=none --set-exit-if-changed .
fvm flutter analyze --fatal-infos --fatal-warnings
fvm dart run skills_lint --config ../skills_lint.yaml
fvm flutter test test
fvm flutter build apk --debug --dart-define-from-file=config/example.json
```

From the repository root, also verify the committed agent skills against their lockfile:

```sh
npx --yes skills@1.12.2 install --frozen-lockfile --agent universal
```

Unit and widget tests need neither a backend nor an emulator. With local Supabase running and an Android emulator booted, also run the live integration test:

```sh
fvm flutter test integration_test \
  --dart-define-from-file=config/local.json \
  -d <android-device-id>
```

The integration test launches the real application, verifies the placeholder, and makes a read-only health request to the configured Supabase backend, local or hosted. It does not create data or require domain migrations.

Run backend validation from the repository root:

```sh
npx supabase db reset
npx supabase db lint --level warning --fail-on warning
npx supabase stop
```

**`db reset` destroys local database changes.** Use it to recreate the checked-in empty baseline, not as a routine command against valuable local data.

The foundation was verified on 2026-12-06 with Flutter 3.50.2, Dart 3.14.2, JDK 17, an Android API 37 emulator, and Supabase CLI 3.5.0: the debug APK built, the database reset and lint passed, and the Android placeholder launched successfully against local Supabase.

## Planning

- [Outcome-based MVP backlog](BACKLOG.md)
- [Ubiquitous language](GLOSSARY.md)
- [Shared-domain and optional-agent ADR](docs/adr/0001-shared-domain-optional-agent.md)
- [EU region and environments ADR](docs/adr/0002-eu-region-and-environments.md)
- [Infrastructure and environments](docs/infrastructure.md)
- [Continuous integration](docs/ci.md)
- [Agent delivery workflows](docs/agent-workflows.md)
- [Implementation issues](https://github.com/wontlearn2codewithme/vicky/issues)
- [Milestones](https://github.com/wontlearn2codewithme/vicky/milestones)
