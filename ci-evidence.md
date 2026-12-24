# CI Evidence Archive
Evidence `evidence/2026-12-24-trustset/` pinned postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. Workflows `.github/workflows/ci.yml` (harness, upstream pin, manifest, tamper detection, clean clone) and `.github/workflows/tamper-abort.yml` (expected-failure) are included in this repository.
Local verification at commit `26906496d780c3e2c113796dbd6b7d9e4e37f0e8`: harness 46/46 digest `8f8316fe90bbd4d95974469205f6a97738dcffff78a8ddc904a8fb562fcfc053`; clean clone of that commit re-ran the harness with the same digest (see `clean-clone-transcript.txt`); `sha256sum -c MANIFEST.sha256` passed for all 7 listed files; one-byte tamper of REPORT.md in a copy reported REPORT.md FAILED, remaining files OK, exited nonzero (exit 1). Pin-script grep anchors were verified against the pinned source tree before finalizing.
Hosted verification: repository https://github.com/araupooo/postfiatd-trustset-evidence at commit `8439e8c986745366c83dd290ac3fe06378f15344`. Evidence CI run 51500565411 (https://github.com/araupooo/postfiatd-trustset-evidence/actions/runs/51500565411) concluded Success on that commit: harness 46/46, digest `8f8316fe90bbd4d95974469205f6a97738dcffff78a8ddc904a8fb562fcfc053`, upstream pin, manifest, tamper detection, and clean clone all passed. Tamper-abort run 51500702154 (https://github.com/araupooo/postfiatd-trustset-evidence/actions/runs/51500702154) concluded Failure as expected, annotation "Process completed with exit code 1"; the tampered file check reports `REPORT.md: FAILED` with the remaining files OK.

Gap-closure addendum verification: evidence
`evidence/2026-12-25-trustset-gaps/` pinned
postfiatorg/postfiatd
`0085a1ff885d6a446369cf73a4430f75af22be55`. Workflow
`.github/workflows/ci-gap.yml` (name `evidence-gaps`; gap
harness, upstream pin, manifest, tamper detection, clean
clone) covers this addendum separately from the 2026-12-24
pack's workflow.
Local verification at commit
`0e707f9ec27984e20d5d4f1a3bc0ef3e7c30b158`: gap harness
30/30 digest
`c35cb1256ccc5a7c885eac750d5c8a96f059b5f1e7fd71f715aa22cc5c54eca2`;
clean clone of that commit re-ran the harness with the same
digest and passed the manifest check (see
`clean-clone-transcript.txt`); `sha256sum -c MANIFEST.sha256`
passed for all 7 listed files; one-byte tamper of REPORT.md
in a copy reported REPORT.md FAILED, remaining files OK,
exited nonzero (exit 1). Pin-script grep anchors were
verified against the pinned source tree before finalizing.
Hosted verification: repository
https://github.com/araupooo/postfiatd-trustset-evidence at
commit `d19af5b60065aa59050cc508012d5230c7962a08`.
Evidence-gaps CI run 51644807550
(https://github.com/araupooo/postfiatd-trustset-evidence/actions/runs/51644807550)
concluded Success on that commit: gap harness, upstream pin,
manifest, tamper detection, and clean clone all passed.
Existing evidence CI run 51644807398
(https://github.com/araupooo/postfiatd-trustset-evidence/actions/runs/51644807398)
also concluded Success on the same commit.
Tamper-abort (expected failure) at commit
`101e63de1570083f9d772b533d6c4aacf4fdc140`: run 51649828533
(https://github.com/araupooo/postfiatd-trustset-evidence/actions/runs/51649828533)
concluded Failure as expected, annotation "Process completed
with exit code 1"; tampered check reports `REPORT.md: FAILED`
with remaining files OK.
