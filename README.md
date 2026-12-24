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
