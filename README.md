# Postfiatd TrustSet evidence pack

TrustSet (SetTrust) transactor rules at a pinned commit:
transaction format and flags, preflight (deep-freeze
amendment gate, limit-amount checks), delegated granular
permissions, preclaim (RequireAuth authorization, self-line
and missing-destination rules, disallow-incoming and
pseudo-account destinations, freeze/deep-freeze
invariants), apply (creation reserve, quality
normalization, NoRipple and freeze flag handling, per-side
reserve/owner-count recomputation, default-state line
deletion, redundant and insufficient-reserve creation), and
trustCreate flag defaults including peer NoRipple when the
peer lacks DefaultRipple.
Evidence: `evidence/2026-12-24-trustset/` (REPORT.md,
INDEX.md, harness/model.py, scripts/verify-upstream-pin.sh,
unedited logs, MANIFEST.sha256, clean-clone transcript
archived in repo; the clean-clone check also runs in
CI). CI: harness, upstream pin, manifest, tamper
detection, clean clone; separate tamper-abort
expected-failure workflow. `ci-evidence.md` at the
repository root archives the verification evidence for
this pack: harness result and digest, manifest and
tamper checks, and clean-clone evidence.

Gap-closure addendum: `evidence/2026-12-25-trustset-gaps/`
audits the 2026-12-24 pack against the same pinned commit and
adds only the coverage it lacked: transaction feature gate and
flag-mask rejection, field numbers and the ltRIPPLE_STATE
object, line keylet and side definition, legal-net boundary,
quality-in/quality-out asymmetry, delegated full and granular
permission edges, ungated missing destination, disallow-incoming
and pseudo-account pass branches, freeze-invariant edges,
legacy self-line deletion, stored-limit issuer rewrite, reserve
formula, redundant-creation and flag-derivation edges,
trustCreate failures and fields, existing-line balance/quality/
no-ripple/freeze/auth branches, reserve predicate and
owner-count transitions, bad-currency deletion and directory
failure, result codes and amendment declarations. Its harness
(30 gap cases), REPORT.md audit table, INDEX.md, upstream pin
script, unedited logs, MANIFEST.sha256, and clean-clone
transcript are archived in that directory; CI for the addendum
runs as the separate `evidence-gaps` workflow
(`.github/workflows/ci-gap.yml`): gap harness, upstream pin,
manifest, tamper detection, clean clone.
