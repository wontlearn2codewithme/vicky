# Infrastructure and environments

Vicky runs one Flutter application and one Supabase baseline against three environments. Only the two public-safe dart-define values differ; application code never changes per environment.

## Environments

| Environment | Supabase | Config (committed example → gitignored copy) | Purpose |
|---|---|---|---|
| Local | Local stack via `npx supabase start` (ports 55320–55329) | `app/config/example.json` → `local.json` | Development and CI; see the README install steps |
| Development | Hosted project `ufnqiwxsfpbzjxtulsbh`, Central EU (Frankfurt, `eu-central-1`), Free plan | `app/config/dev.example.json` → `dev.json` | Shared hosted development backend |
| Production | Not provisioned yet | `app/config/prod.example.json` → `prod.json` | Placeholders only until a production project exists |

The dev example contains the real project URL and publishable key: both are public-safe client values by design. Copy the example for the environment you target and run with `--dart-define-from-file=config/<env>.json`.

## Region and compliance

The development project lives in Frankfurt (`eu-central-1`), an EU member-state region chosen for proximity to Belgian Households. Region is fixed at project creation; changing it means recreating the project and migrating data ([ADR 0002](adr/0002-eu-region-and-environments.md)).

**Region selection is not regulatory compliance.** EU hosting pins database, Auth, and Storage residency, but GDPR compliance additionally requires verified provider EU-processing, retention, deletion, subprocessor, and no-training terms, RLS and private-storage checks, and deletion tests — the release gates in #18. Edge Functions execute nearest-to-caller by default; once functions exist they must pin execution to the project region through regional invocation (`x-region` / `forceFunctionRegion`), documented in #42.

## Linking the hosted dev project

From the repository root, with the Supabase CLI pinned by `npm ci`:

```sh
npx supabase login                                     # browser flow; stores an access token locally
npx supabase link --project-ref ufnqiwxsfpbzjxtulsbh   # prompts for the database password
```

Link state lives in `supabase/.temp/` (gitignored). Never commit the access token or database password; CI deployment uses GitHub environment secrets instead (#42).

Linking was verified on 2026-12-14 with Supabase CLI 3.5.0: `npx supabase projects list` reports the project as `linked: true` in `eu-central-1` with status `ACTIVE_HEALTHY`, and the gitignored `supabase/.temp/project-ref` contains `ufnqiwxsfpbzjxtulsbh`.

## Running against hosted dev

With an Android emulator booted, from `app/`:

```sh
cp config/dev.example.json config/dev.json
fvm flutter run --dart-define-from-file=config/dev.json -d <android-device-id>
```

A successful launch displays the Vicky placeholder after configuration validation and Supabase initialization against the hosted project. The live integration test also accepts `config/dev.json`; it makes a read-only health request and creates no data:

```sh
fvm flutter test integration_test --dart-define-from-file=config/dev.json -d <android-device-id>
```

The hosted development environment was verified on 2026-12-14 with Flutter 3.50.2, Dart 3.14.2, JDK 17, an Android API 37 emulator, and Supabase CLI 3.5.0: the debug APK built with `config/dev.json`, the Vicky placeholder launched against the hosted Frankfurt project, and the read-only integration test passed.

## Client configuration safety

Client configuration carries only `SUPABASE_URL` and `SUPABASE_PUBLISHABLE_KEY`. `app/lib/supabase_config.dart` validates both before Supabase initialization and never echoes credential values; tests cover malformed input. Dart-define values are embedded in the client and public: never put a service-role key, secret API key, or provider credential in any config file. No client value can override Household entitlement or provider policy — entitlement is server-enforced (#33) and provider credentials live only in Supabase Edge Function secrets (#42, #9, #35).

## Teardown and recreation

**Local:** `npx supabase db reset` destroys local database changes and recreates the checked-in empty baseline; `npx supabase stop` tears the stack down. See the README quality checks.

**Hosted dev (Free plan):** projects pause after roughly one week of inactivity; data and settings are preserved. Restore from the dashboard (organization → project → Restore project); paused projects can be restored for up to one year (reviewed 2026-12-14, <https://supabase.com/docs/guides/platform/free-project-pausing>).

**Recreating the hosted dev project:** delete the project in the dashboard (irreversible — all hosted data is lost), create a replacement in Frankfurt, then update `app/config/dev.example.json` with the new URL and publishable key, re-run `supabase link`, and update the `SUPABASE_PROJECT_REF` GitHub environment variable (#42). Migrations replay from the checked-in baseline via `supabase db push`; there is no seed data to restore.