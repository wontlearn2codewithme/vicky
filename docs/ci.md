# Continuous integration

GitHub Actions runs the Vicky foundation checks on every pull request and every push to `main`, using the workflow in `.github/workflows/ci.yml`. CI invokes the same direct commands documented in the [README](../README.md) — no task runner or wrapper scripts — and needs no hosted Supabase, service-role, provider, signing, or deployment credentials. Any failing check fails the workflow.

CI installs the committed pins rather than latest versions: FVM 4.3.2 installs the Flutter version from `.fvmrc` (3.50.2), `npm ci` installs Supabase CLI 3.5.0 from the committed lockfile, and `npx skills@1.12.2` verifies the agent-skill lockfile. The Android build uses JDK 17 and the non-secret `app/config/example.json`.

## Flutter checks

The `flutter` job runs these commands from `app/`, in order:

```sh
fvm flutter pub get
fvm dart format --output=none --set-exit-if-changed .
fvm flutter analyze --fatal-infos --fatal-warnings
fvm dart run skills_lint --config ../skills_lint.yaml
fvm flutter test test
fvm flutter build apk --debug --dart-define-from-file=config/example.json
```

Before those commands, a Node.js 22.20.0 setup step runs `npx --yes skills@1.12.2 install --frozen-lockfile --agent universal` from the repository root. Unformatted code, analysis warnings or infos, invalid agent skills, lockfile drift, and failing unit or widget tests each fail the job. The debug APK build proves the Android toolchain compiles with the committed example configuration; no release signing or publishing is performed. The live integration test is not run in CI because it needs an emulator and a running local stack.

Shared runners have less memory than the committed Gradle heap, so the job overrides it through `~/.gradle/gradle.properties` (`-Xmx4G`). The committed `app/android/gradle.properties` developer defaults are unchanged.

## Supabase checks

The `supabase` job runs these commands from the repository root, in order:

```sh
npm ci
npx supabase start
npx supabase db reset
npx supabase db lint --level warning --fail-on warning
```

`db reset` recreates the checked-in empty baseline, and `db lint` checks the live `public` schema with warnings fatal (the CLI does not fail on findings by default). **`db reset` destroys local database changes.** Locally, use it to validate the baseline, never as a routine command against valuable local data.

## Agent planning

`.github/workflows/agent-planning.yml` adds a credential-free `validate` job on pull requests and pushes to `main`. It runs the CLEAR, issue-handoff, and Quantified Tasks unit tests, verifies the actionlint archive checksum and workflow syntax, and confirms that OpenCode discovers the project agents. These checks need no model token.

The separate `planning` job runs only through explicit manual dispatch, never from an issue label or other repository event. It uses the `vicky-agents` environment and the workflow's OIDC token exchange, not a long-lived OpenCode secret. It requires `id-token: write`, `contents: read`, and `issues: write`; it does not run on the credential-free validation path. See [Agent delivery workflows](agent-workflows.md) for labels, concurrency, publication gates, and the distinction from the Supabase `development` environment.

## Deployment

`.github/workflows/deploy.yml` deploys Supabase changes on every push to `main` — never on pull requests — through the GitHub `development` environment. It installs the same pinned CLI (`npm ci`) and runs:

```sh
npx supabase db push --remote="$SUPABASE_PROJECT_REF" --password "$SUPABASE_DB_PASSWORD" --yes
```

with `SUPABASE_ACCESS_TOKEN` also provided from the environment secrets. `--yes` supplies the non-interactive consent the CLI requires for hosted mutations; without it the first real migration push fails before applying anything. The environment holds `SUPABASE_ACCESS_TOKEN` and `SUPABASE_DB_PASSWORD` (maintainer-set via `gh secret set <NAME> --env development`, secure prompt) and the `SUPABASE_PROJECT_REF` variable; values never appear in the repository. The `ci.yml` checks above remain unchanged and secret-free.

The `functions deploy` step is added when the first Edge Function lands (#27/#9). Against the current empty baseline the push is a no-op (`Remote database is up to date.`), verified on 2026-12-14 with Supabase CLI 3.5.0.

Locally, the equivalent is `npx supabase link --project-ref ufnqiwxsfpbzjxtulsbh` followed by `npx supabase db push --remote`; see [Infrastructure and environments](infrastructure.md). **`db push` applies migrations to the hosted development database** — review migration changes in pull requests before merging.

## Running the checks locally

Every command above runs as-is on a machine set up per the README [prerequisites](../README.md#prerequisites). See [Quality checks](../README.md#quality-checks) for the full local flow, including the emulator smoke test that CI does not cover.
