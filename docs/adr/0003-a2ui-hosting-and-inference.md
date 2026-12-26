# A2UI agent in Flutter with a Supabase Edge broker

**Status: accepted by owner decision 2026-12-26 (#47, #27) without runtime verification.** The Dart SDK preflight and Edge streaming verification are deferred to implementation (#34, #35); Option B remains the fallback if the Dart preflight fails.

Vicky's agent uses Option A from #47: the Dart `a2ui_agent` SDK generates and compiles A2UI inside the Flutter app and `a2ui_flutter` renders Generated surfaces, while Vicky's own Dart orchestration loop reaches models and tools only through Supabase Edge Functions, which broker every model call and every privileged tool. The reference inference route is OpenCode Models pay-as-you-go over HTTPS, called only from Edge. Option B (agent in Edge Functions, TypeScript) is a fallback only if the Dart preflight fails. Option C (external EU runtime, including Copilot SDK) is excluded unless new evidence emerges and ADR 0001 and #35 are amended first. Premium quality, if pursued, is entitlement-based model routing in the Edge broker (#48), not a second topology.

The A2UI Agent SDK is not an agent runtime: it negotiates catalogs, teaches the model the catalog, and compiles and validates model output, streaming or batch. Model selection, tool execution, and conversation state stay under application control, so the orchestration loop is Vicky's Dart code and every privileged operation remains server-enforced per ADR 0001.

## Considered Options

- **Option A (selected):** Dart agent in Flutter with an Edge broker. No new infrastructure; orchestration runs on-device, so server cost is limited to short broker calls and scales per device; one language and codebase for app and agent; credentials stay in Edge secrets; no ADR 0001 amendment. Official Dart core, agent, and renderer packages are published by `labs.flutter.dev`, and the A2UI docs explicitly support all three layers in one Flutter project.
- **Option B (fallback only):** A2UI agent in Supabase Edge Functions; Flutter receives checked surface data. The TypeScript SDK is the reference implementation, but long agent runs face Edge limits (2 s CPU, 256 MB, 150 s Free / 400 s Pro wall clock), Deno compatibility needs probing, and a second runtime doubles maintenance. Topology does not change model quality — the same model and route produce the same output — so B is not a premium tier.
- **Option C (excluded):** external EU agent runtime, self-hosted orchestration or Copilot SDK with its persistent headless CLI. Always-on EU compute, a second host to secure, patch, and scale, Copilot licensing, and a heavy runtime-security checklist; selecting it requires amending ADR 0001 and #35, which mandate every model call through Edge.
- **Inference routes:** OpenCode Models pay-as-you-go over HTTP selected — per-token, no GPU or subscription, called only from Edge. A self-hosted model endpoint was rejected for GPU cost and operations. Copilot SDK is excluded with Option C; it is an external runtime, not a plain inference API. OpenCode Go requires explicit workload eligibility per #27 before it can be a production candidate.

## Consequences

Every model call and privileged tool passes through the authenticated Edge gateway; the server derives the acting Member and Household from the session and revalidates membership, entitlement, opt-in, quotas, and tool permissions on every call (#33, #35). Agent orchestration ships with the app: agent-loop changes require app releases, and each agent step adds a device→Edge→model round trip whose latency #35 measures. The allowlisted catalog (ADR 0001, #34) maps to the SDK's `ComponentPruningTransformer` and `FunctionPruningTransformer`; unknown schemas and actions are rejected, and every Generated surface keeps an accessible localized Flutter fallback. If the Dart preflight fails during #34, implementation falls back to Option B and this ADR is updated with the evidence; if no option passes, stop for a new architecture decision.

## Known limits — verification deferred to #34/#35

- The published `a2ui_agent` package is 0.8.0 (2026-12-22), pre-1.0; the main-branch README documents the full v0.9/v1.0 API, and the published surface must be verified against it in the preflight. Protocol versions other than v0.9/v1.0 are unsupported, and `createProcessor` requires renderer capabilities.
- Dart SDK runtime behavior (streaming compilation, malformed-output handling, validation against `RendererState`) is documented and conformance-tested upstream but not verified in Vicky's runtime; the import-and-stream probe, vertical slice, tests, and measurements are deferred to #34/#35 implementation.
- Streaming passthrough through Edge Functions and its interaction with the 150 s idle timeout is unverified.
- No production agent runtime is deployed; the spike uses synthetic Household and Receipt data only.

## Credentials and timeouts

Model/provider credentials live only in Supabase Edge Function secrets under agent-specific names, managed and rotated separately from extraction credentials (`MISTRAL_OCR_API_KEY`), and never appear in GitHub secrets, client configuration, or the repository (#35, #42). Edge limits (reviewed 2026-12-14, `docs/infrastructure.md`): 256 MB memory, 2 s CPU excluding async I/O, 150 s wall clock on Free / 400 s on Pro, 150 s request idle timeout. Broker calls must stay within these; provider-specific timeout values are documented with the orchestration in #35. Every invocation pins `eu-central-1` (ADR 0002, #42).

## Source review dates

- 2026-12-26: <https://a2ui.org/concepts/sdks> (A2UI v1.0 current; Dart core/agent/renderer packages), <https://github.com/a2ui-project/a2ui/tree/main/dart/a2ui_agent> (streaming, pruning transformers, conformance and e2e tests), <https://pub.dev/packages/a2ui_agent> (0.8.0, published 2026-12-22, verified publisher `labs.flutter.dev`, Apache-2.0).
- 2026-12-14: Supabase Edge Function limits, pricing, and regional invocation (`docs/infrastructure.md`).
- Decision record: #47 owner-direction comment and issue body (2026-12-26); #47 and #27 closed by owner decision 2026-12-26 with runtime verification waived as a gate and deferred to #34/#35; premium model routing deferred to #48.
