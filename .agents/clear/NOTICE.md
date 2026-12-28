# CLEAR sources and Vicky additions

Reviewed 2026-12-28.

- `clear_check.py`: CLEAR layer-1 checker, version 0.4.0, from <https://agentscanplay.com/clear/clear_check.py>, licensed Apache-2.0.
- `base.yaml`: CLEAR base vocabulary from <https://agentscanplay.com/clear/base.yaml>. The CLEAR specification and vocabulary are attributed to David Potes under CC BY 4.0.
- Specification used for message rules: <https://agentscanplay.com/clear/clear-spec-v0.3.md>. The linked draft includes the v0.4 argument grammar; Vicky uses the v0.3 statement and header contract without world-command signatures.
- `vicky.yaml`, fixtures, scripts, and tests are Vicky-specific additions.

The vendored files are pinned by content hash in `SHA256SUMS`. Review upstream changes deliberately and update the review date, hashes, notices, and fixtures together. CLEAR is English-only and its own specification reports no real-traffic evaluation, so validation is a legibility check, not proof of meaning or security.
