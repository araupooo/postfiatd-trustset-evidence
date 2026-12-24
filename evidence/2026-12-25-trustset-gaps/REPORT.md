# Postfiatd TrustSet gap-closure addendum

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
[FAKTA] This addendum audits the 2026-12-24 TrustSet pack
(`evidence/2026-12-24-trustset/`, REPORT sections A1-A6, 46 harness
cases) against the pinned source and adds only coverage that pack
demonstrably lacks: a claim absent from its REPORT, a branch with no
case in its INDEX/harness, or a case whose assertion does not trace
the cited lines. [ANALISIS] The gap harness is a synthetic,
non-executing branch model of the citations below; it does not
execute postfiatd or observe a ledger. [ESTIMASI] No live-network
quantities are estimated, and no amendment enablement on any live
network is established.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `src/libxrpl/ledger/`.
SetTrust.cpp/.h and Transactor.cpp/.h are transactor-detail files
unless pathed; View.cpp is the ledger file unless pathed.

## Audit table

| Requested coverage area | Existing state (2026-12-24 pack) | Gap | Patch in this addendum |
|---|---|---|---|
| Transaction feature gate | A1 states type 20, delegatable, optional fields; no feature, `checkExtraFeatures`, or invoke order | `uint256{}` no-feature and base-true extra-features untraced; `temDISABLED` reachability unstated | G1, `gap_no_tx_feature_gate_invoke_order` |
| Flag mask negative case | A1 lists seven flags and mask; only case `flags_mask_allows_trustset_flags`, harness universal stand-in is one bit `0x80000000` | No outside-bit rejection case; `tfUniversal` is two bits `0xc0000000`; preflight0 result uncited | G1, `gap_flag_mask_rejects_outside_bit` |
| Field numbers, ledger object | A1 cites flags only; `tx_format_type20_delegatable` asserts a literal true | No `sfields.macro` numbers, no `ltRIPPLE_STATE` field set, optional-limit read behaviour unstated | G2, `gap_field_numbers_ripple_state_optional_limit` |
| Line identity and side | A5/A6 use low/high and sender side without defining them | No keylet canonical order, no `bHigh` definition | G2, `gap_line_keylet_canonical_minmax_bhigh` |
| Legal-net amount | A2: "not legal-net is `temBAD_AMOUNT`", case toggles a boolean | `isLegalNet` definition and native mantissa boundary uncited | G3, `gap_islegalnet_native_mantissa_boundary` |
| Quality asymmetry | A5 covers quality-out `QUALITY_ONE` normalization and retain/set/clear in prose; one case for out-normalization | Quality-in `QUALITY_ONE` stored-but-read-as-0, and no preflight quality validation, have no case | G3, `gap_quality_in_one_asymmetry` |
| Delegated permission | A3 prose covers full permission; cases cover no-delegate, missing entry, granular authorize-ok, other-flag, quality, create, limit-change | Full-grant pass, granular freeze/unfreeze missing-permission, and issuer-rewrite limit comparison have no case | G4, three `gap_delegate_*` cases |
| Missing destination gate | A4 prose states the gate; only case `preclaim_dst_missing_gated` | Ungated preclaim pass and each single gate flipping it have no case | G5, `gap_preclaim_missing_dst_ungated_passes` |
| Disallow-incoming branches | Cases: new line rejected, existing line with fix passes | Existing line without `fixDisallowIncomingV1`, and feature-off pass, have no case | G5, `gap_disallow_existing_without_fixv1_and_feature_off` |
| Pseudo-account passes | Cases: AMM empty, AMM wrong currency, vault new line, other pseudo | AMM existing-line/LP-ok pass, missing AMM object `tecINTERNAL`, vault/loan-broker existing-line pass have no case | G5, three pseudo-account gap cases |
| Freeze invariants | Cases: NoFreeze set-freeze, set+clear, deep-without-freeze, deep-with-freeze | Clear-freeze-while-deep, clear-both, deep-on-frozen, NoFreeze set-deep-freeze, apply-time set+clear no-op have no case | G6, two freeze gap cases |
| Legacy self line at apply | A4/A5 prose and preclaim cleanup-pass case | Actual `doApply` deletion return has no case | G7, `gap_apply_legacy_self_line_deleted` |
| Stored limit issuer | A5: sender-side limit overwritten | Issuer rewrite to sender (451-452) untraced | G7, `gap_apply_stored_limit_issuer_rewritten` |
| Reserve formula | A5 creation reserve threshold, two cases with a stand-in reserve function | `accountReserve` base-plus-increment formula and not-load-scaled property uncited | G7, `gap_reserve_formula_not_load_scaled` |
| Redundant creation edges | A6 default-creation rule, one case at zero limit | Freeze/no-ripple flags not rescuing, quality-out vs quality-in `QUALITY_ONE` split, have no case | G8, `gap_redundant_despite_flags_quality_one` |
| Creation flag derivation | A6 lists booleans "derived from the flags" | Set-and-clear derivation per flag, deep-freeze raw set bit, untraced | G8, `gap_create_flag_derivation_set_and_clear` |
| trustCreate failures and fields | A6 prose: directory failure, flags, peer NoRipple, sender owner count; two cases | Low/high `tecDIR_FULL` stages, `tecNO_TARGET`, node fields, peer zero limit, quality storage, signed balance have no case | G8, two `gap_trustcreate_*` cases |
| Existing-line fields | A5 prose on limit, quality, NoRipple, freeze, auth; cases only for NoRipple-negative and default deletion | Balance sign, quality retain/set/clear case, NoRipple set/clear/both at zero balance, freeze/auth apply flags have no case | G9, three existing-line gap cases |
| Reserve predicate and owner count | A5 prose formula and ±1 owner count; predicate exercised only inside the default-deletion case | Each trigger, auth/deep-freeze-alone non-trigger, both-sides transitions, sender-only reserve-increase gate have no case | G10, two reserve gap cases |
| Deletion edges | A5 default-state deletion and `tefBAD_LEDGER` on directory failure in prose | Bad-currency deletion of a non-default line and low/high directory-failure cases absent | G10, `gap_bad_currency_delete_and_dir_failure` |
| Result codes, amendment declarations | A6 anchors seven tec values; A2 cites only the deep-freeze declaration | Remaining tec values, tem/tef/ter classes, declaration defaults, AMM enablement conjunction uncited | G11, `gap_result_codes_and_amendment_defaults` |

[ANALISIS] The 2026-12-24 pack is otherwise substantively correct on
the branches it covers; this addendum does not restate or re-case
them. Its weakest traceability points are the literal-true format
case, the one-bit universal stand-in, and prose-only branches listed
above, each now backed by a gap case.

## G1. Feature gate and flag mask

[FAKTA] `ttTRUST_SET` is type 20, delegatable, with feature
`uint256{}` (none), `noPriv`, and optional `sfLimitAmount`,
`sfQualityIn`, `sfQualityOut`
(`include/xrpl/protocol/detail/transactions.macro:305-313`).
`SetTrust` declares `getFlagsMask`, `preflight`, `checkPermission`,
`preclaim`, `doApply` and no `checkExtraFeatures` override
(`SetTrust.h:29-54`), so the base implementation returning true
applies (`Transactor.h:375-379`).
[FAKTA] `invokePreflight` checks the transaction feature, then
`checkExtraFeatures`, then flag-mask preflight, then the
transactor's own `preflight` (`Transactor.h:412-435`). With no
transaction feature and base-true extra features, neither
`temDISABLED` branch is reachable for TrustSet at this layer;
behaviours below are gated individually instead.
[FAKTA] `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn`
= `0xc0000000` (`include/xrpl/protocol/TxFlags.h:60-62`), and
`tfTrustSetMask` excludes universal plus the seven TrustSet flags
(`TxFlags.h:115-124`), returned by `getFlagsMask`
(`SetTrust.cpp:70-74`). A flag bit inside the mask returns
`temINVALID_FLAG` before `SetTrust::preflight` runs
(`Transactor.cpp:87-93`).

## G2. Fields, ledger object, line identity

[FAKTA] Field numbers: `sfBalance` AMOUNT 2, `sfLimitAmount`
AMOUNT 3, `sfLowLimit` AMOUNT 6, `sfHighLimit` AMOUNT 7
(`include/xrpl/protocol/detail/sfields.macro:253-258`);
`sfHighQualityIn` UINT32 16, `sfHighQualityOut` 17,
`sfLowQualityIn` 18, `sfLowQualityOut` 19, `sfQualityIn` 20,
`sfQualityOut` 21 (`sfields.macro:84-89`); `sfLowNode` UINT64 7,
`sfHighNode` UINT64 8 (`sfields.macro:145-146`).
[FAKTA] Although format-optional, the limit amount is read
unconditionally in preflight and apply (`SetTrust.cpp:94,370`), so
an absent limit behaves as a zero amount with no issuer and meets
the `temDST_NEEDED` issuer check (`SetTrust.cpp:118-125`) rather
than skipping validation.
[FAKTA] The line object is `ltRIPPLE_STATE` (0x0072) with required
`sfBalance`, `sfLowLimit`, `sfHighLimit`, `sfPreviousTxnID`,
`sfPreviousTxnLgrSeq` and optional `sfLowNode`, `sfLowQualityIn`,
`sfLowQualityOut`, `sfHighNode`, `sfHighQualityIn`,
`sfHighQualityOut`
(`include/xrpl/protocol/detail/ledger_entries.macro:295-307`).
[FAKTA] Its keylet hashes the trust-line namespace with the two
accounts in canonical (min, max) order and the currency
(`src/libxrpl/protocol/Indexes.cpp:246-273`).
[ANALISIS] One line per unordered account pair per currency follows
from that key. A side is low or high by account-ID order
(`bHigh = account > destination`, `SetTrust.cpp:333,377-378`), not
by which account issued the currency.

## G3. Legal-net boundary and quality asymmetry

[FAKTA] `isLegalNet` bounds only native amounts: mantissa at most
`cMaxNativeN` = 100,000,000,000,000,000
(`include/xrpl/protocol/STAmount.h:76,632-636`); the preflight
check using it is at `SetTrust.cpp:96-97`. A non-native amount is
legal-net regardless of mantissa by this predicate.
[FAKTA] Quality fields are not validated in preflight; they are
read by presence in apply, defaulting to 0
(`SetTrust.cpp:370-372,408-410`). A present `sfQualityOut` equal to
`QUALITY_ONE` (1,000,000,000, `include/xrpl/protocol/Quality.h:102`)
is normalized to 0 (`SetTrust.cpp:412-413`) and therefore clears
the stored field on an existing line (`SetTrust.cpp:560-571`). No
equivalent input normalization applies to `sfQualityIn`: a present
quality-in of `QUALITY_ONE` is stored (`SetTrust.cpp:502-515`) and
only read as 0 for the reserve predicate (`SetTrust.cpp:529-533`),
as stored quality-out is at `SetTrust.cpp:601-605`. Absent fields
retain stored values; present zero clears; present non-zero sets
the sender side (`SetTrust.cpp:495-571`).

## G4. Delegated permission gaps

[FAKTA] A delegate with a general transaction permission passes
`checkPermission` immediately (`SetTrust.cpp:143-144`), before the
granular restrictions, so non-granular flags, quality fields, line
creation, and limit changes are not granular-checked on that path.
[FAKTA] On the granular path each of `tfSetfAuth`, `tfSetFreeze`,
`tfClearFreeze` needs its own permission (TrustlineAuthorize,
TrustlineFreeze, TrustlineUnfreeze); missing any one returns
`tecNO_DELEGATE_PERMISSION` (`SetTrust.cpp:166-176`).
[FAKTA] The unchanged-limit comparison selects the sender-side
stored limit by account order (`SetTrust.cpp:180-182`) and rewrites
the submitted limit's issuer to the sender before comparing
(`SetTrust.cpp:184-188`); equality after that rewrite passes, any
value change fails.

## G5. Preclaim destination and pseudo-account gaps

[FAKTA] A missing destination returns `tecNO_DST` in preclaim only
when `featureDisallowIncoming`, AMM enablement, or
`featureSingleAssetVault` is on (`SetTrust.cpp:241-247`); with none
of them, preclaim passes and the failure surfaces in apply
(`SetTrust.cpp:442-449`). AMM enablement itself requires both
`featureAMM` and `fixUniversalNumber`
(`src/libxrpl/protocol/AMMCore.cpp:128-132`).
[FAKTA] With `featureDisallowIncoming`, a destination carrying
`lsfDisallowIncomingTrustline` returns `tecNO_PERMISSION` even for
an existing line unless `fixDisallowIncomingV1` is also enabled
(`SetTrust.cpp:251-268`); with the feature off, the flag is not
honoured in preclaim.
[FAKTA] An AMM pseudo-account destination with an existing line
passes regardless of pool state or currency; without a line, a
non-empty pool and the LP-token currency pass, an empty pool is
`tecAMM_EMPTY`, a wrong currency is `tecNO_PERMISSION`, and a
missing AMM object is `tecINTERNAL` (`SetTrust.cpp:278-297`).
Vault and loan-broker pseudo-accounts pass only with an existing
line (`SetTrust.cpp:298-305`).

## G6. Freeze invariant gaps

[FAKTA] Under `featureDeepFreeze`, clearing plain freeze while
deep-frozen leaves a deep-frozen-without-frozen end state and
returns `tecNO_PERMISSION`; clearing both together passes, and
deep-freezing an already frozen line passes
(`SetTrust.cpp:333-360`, via `computeFreezeFlags` at
`SetTrust.cpp:34-64`). `lsfNoFreeze` blocks setting deep freeze as
well as plain freeze (`SetTrust.cpp:313-321`).
[FAKTA] At apply time `computeFreezeFlags` makes simultaneous
set-and-clear of the same flag a no-op, and `lsfNoFreeze` blocks
setting but not clearing (`SetTrust.cpp:34-64,590-599`).

## G7. Apply entry gaps

[FAKTA] With `fixTrustLinesToSelf` off, a legacy self line is
deleted in apply and the `trustDelete` result returned directly,
before destination and reserve handling (`SetTrust.cpp:427-440`).
[FAKTA] The stored sender-side limit has its issuer rewritten to
the sender (`SetTrust.cpp:451-452`) and only that side is
overwritten (`SetTrust.cpp:483-489`); the peer limit is untouched.
[FAKTA] `accountReserve(ownerCount)` is reserve base plus
ownerCount increments (`include/xrpl/protocol/Fees.h:43-52`); the
creation reserve uses `accountReserve(ownerCount + 1)` above the
two-item threshold (`SetTrust.cpp:404-406`) and is not scaled by
load (`SetTrust.cpp:679,709-710`).

## G8. Creation gaps

[FAKTA] Redundant default creation (`tecNO_LINE_REDUNDANT`) tests
only zero limit, default/absent qualities, and no `tfSetfAuth`
(`SetTrust.cpp:696-708`): freeze and no-ripple flags do not rescue
it. By G3, quality-out `QUALITY_ONE` normalizes away and stays
redundant, while quality-in `QUALITY_ONE` is non-zero input and is
not redundant.
[FAKTA] Creation booleans passed to `trustCreate` are auth as-is,
no-ripple and freeze as set-and-not-cleared, and deep freeze as
the raw set bit (`SetTrust.cpp:730-746`).
[ANALISIS] The raw deep-freeze bit with set-and-clear both present
is unreachable through the full pipeline: with the amendment on,
preclaim rejects set-plus-clear (`SetTrust.cpp:323-331`); with it
off, preflight rejects both deep-freeze bits
(`SetTrust.cpp:84-92`). The derivation is still the code's contract
at the call site.
[FAKTA] `trustCreate` inserts into the low owner directory first,
then the high, returning `tecDIR_FULL` at either stage
(`View.cpp:1695-1709`); a missing peer account is `tecNO_TARGET`
(`View.cpp:1722-1725`). It records `sfLowNode`/`sfHighNode`
(`View.cpp:1728-1729`), sets the creator-side limit and a zero peer
limit (`View.cpp:1731-1736`), stores each quality only when
non-zero (`View.cpp:1738-1744`), sets creator reserve/auth/
no-ripple/freeze/deep-freeze flags plus peer no-ripple when the
peer lacks `lsfDefaultRipple` (`View.cpp:1746-1769`), increments
only the creator's owner count (`View.cpp:1772`), and stores the
balance signed from the low side (`View.cpp:1774-1776`).

## G9. Existing-line gaps

[FAKTA] `sfBalance` is the low side's balance; the high side's is
its negation (`SetTrust.cpp:476-477`). Quality retain/set/clear is
per sender side (G3, `SetTrust.cpp:495-571`).
[FAKTA] No-ripple set-and-not-cleared sets the sender-side flag
when the sender-side balance is zero or positive, and is
`tecNO_PERMISSION` on a negative balance under `fix1578`
(`SetTrust.cpp:576-584`); clear-and-not-set clears
(`SetTrust.cpp:585-588`); set and clear together change nothing and
do not hit the negative-balance check.
[FAKTA] Freeze/deep-freeze apply through `computeFreezeFlags` with
the sender's `lsfNoFreeze` (`SetTrust.cpp:590-599`), so clearing
works for a NoFreeze account while setting does not; `tfSetfAuth`
sets the sender-side auth flag (`SetTrust.cpp:630-633`).

## G10. Reserve, owner-count, and deletion gaps

[FAKTA] A side's reserve is set when it has non-zero quality in or
out, its no-ripple state differs from its account's
`lsfDefaultRipple` in either direction, its freeze flag is set,
its limit is non-zero, or its balance is positive
(`SetTrust.cpp:607-621`).
[ANALISIS] Auth and deep-freeze flags alone do not appear in that
predicate; deep freeze normally arrives with plain freeze, which
does.
[FAKTA] Reserve-flag transitions adjust each side's owner count
independently by +1 or -1 (`SetTrust.cpp:635-667`), but only a
sender-side increase sets the reserve-increase gate checked
against prior balance (`SetTrust.cpp:641-642,658-659,679-688`); a
peer-side-only increase does not.
[FAKTA] A line is deleted when both sides are default or the
currency is the bad-currency sentinel, even if a side is
non-default in the bad-currency case (`SetTrust.cpp:623,672-678`).
`trustDelete` removes the low then high owner-directory entries,
returning `tefBAD_LEDGER` if either removal fails, then erases the
object (`View.cpp:1899-1923`).

## G11. Result codes and amendment declarations

[FAKTA] Explicit tec values: `tecDIR_FULL` 121,
`tecINSUF_RESERVE_LINE` 122, `tecNO_DST` 124,
`tecNO_LINE_INSUF_RESERVE` 126, `tecNO_LINE_REDUNDANT` 127,
`tecNO_TARGET` 138, `tecNO_PERMISSION` 139, `tecINTERNAL` 144,
`tecAMM_EMPTY` 166, `tecPSEUDO_ACCOUNT` 196,
`tecNO_DELEGATE_PERMISSION` 198
(`include/xrpl/protocol/TER.h:287-293,304-305,310,332,362,364`).
Malformed-class codes used above (`temBAD_AMOUNT`,
`temBAD_CURRENCY`, `temBAD_LIMIT`, `temDST_IS_SRC`,
`temDST_NEEDED`, `temINVALID_FLAG`, `temDISABLED`) are declared at
`TER.h:89-114`; failure-class `tefBAD_LEDGER` and
`tefNO_AUTH_REQUIRED` at `TER.h:170,174`; retryable
`terNO_ACCOUNT` at `TER.h:217`.
[FAKTA] Amendment declarations (supported, vote default):
`featureSingleAssetVault` yes/DefaultNo, `featureDeepFreeze`
yes/DefaultYes, `fixDisallowIncomingV1` yes/DefaultYes,
`featureAMM` yes/DefaultYes, `fixUniversalNumber` yes/DefaultYes,
`featureDisallowIncoming` yes/DefaultYes, `fixTrustLinesToSelf`
yes/DefaultYes, `fix1578` yes/DefaultYes
(`include/xrpl/protocol/detail/features.macro:52,58,83,85,90,92,95,116`).
[ANALISIS] A declaration default is a voting default in source,
not evidence of enablement on any live network.

## What this does not prove

[ANALISIS] The gap harness is a synthetic branch model of the cited
lines only. It does not execute postfiatd, directory mechanics
beyond the cited return stages, delegate-object loading, STAmount
mantissa/exponent arithmetic beyond the `isLegalNet` predicate,
reserve amounts in drops on any network, quality semantics in
payment paths, freeze enforcement in other transaction types, or
invariant checkers over trust-line state. Combined with the
2026-12-24 pack, coverage is still branch-level, not execution
evidence.
