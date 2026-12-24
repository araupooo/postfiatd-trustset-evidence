# Postfiatd TrustSet evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `src/libxrpl/ledger/`.
SetTrust.cpp is a transactor-detail file unless pathed;
View.cpp is the ledger file unless pathed.

## A1. Transactor, format, and flags

[FAKTA] `ttTRUST_SET` is transaction type 20, delegatable,
with `sfLimitAmount`, `sfQualityIn`, and `sfQualityOut`
all optional in the format
(`include/xrpl/protocol/detail/transactions.macro:305-313`).
The class is `SetTrust` (alias `TrustSet`), derives from
`Transactor` with `Normal` consequences, and declares
`getFlagsMask`, `preflight`, `checkPermission`, `preclaim`,
and `doApply` (`SetTrust.h:29-54`).
[FAKTA] Seven transaction flags exist: `tfSetfAuth`
0x00010000, `tfSetNoRipple` 0x00020000, `tfClearNoRipple`
0x00040000, `tfSetFreeze` 0x00100000, `tfClearFreeze`
0x00200000, `tfSetDeepFreeze` 0x00400000, and
`tfClearDeepFreeze` 0x00800000; `tfTrustSetMask` excludes
exactly the universal flags plus these seven from the
invalid-flag mask (`TxFlags.h:115-124`), and
`getFlagsMask` returns it (`SetTrust.cpp:70-74`).
[FAKTA] A narrower `tfTrustSetPermissionMask` keeps only
universal, `tfSetfAuth`, `tfSetFreeze`, and `tfClearFreeze`
for granular delegation (`TxFlags.h:125`).
[FAKTA] Ledger-side line flags are `lsfLowReserve`
0x00010000 / `lsfHighReserve` 0x00020000, `lsfLowAuth`
0x00040000 / `lsfHighAuth` 0x00080000, `lsfLowNoRipple`
0x00100000 / `lsfHighNoRipple` 0x00200000, `lsfLowFreeze`
0x00400000 / `lsfHighFreeze` 0x00800000, and
`lsfLowDeepFreeze` 0x02000000 / `lsfHighDeepFreeze`
0x04000000 (`LedgerFormats.h:159-168`). Account flags read
by the transactor: `lsfRequireAuth` 0x00040000
(`LedgerFormats.h:128-129`), `lsfNoFreeze` 0x00200000
(`LedgerFormats.h:132`), `lsfDefaultRipple` 0x00800000
(`LedgerFormats.h:134-135`), `lsfDisallowIncomingTrustline`
0x20000000 (`LedgerFormats.h:146-147`).

## A2. Preflight (malformed checks, in order)

[FAKTA] Deep-freeze flags are rejected first when the
`featureDeepFreeze` amendment is off: `tfSetDeepFreeze` or
`tfClearDeepFreeze` set yields `temINVALID_FLAG`, even
though both bits are inside `tfTrustSetMask`
(`SetTrust.cpp:84-92`; amendment declared
`features.macro:58`).
[FAKTA] Then `sfLimitAmount` is checked in order: not
legal-net is `temBAD_AMOUNT` (96-97); a native (XRP) limit
is `temBAD_LIMIT` (99-104); XRP encoded as an IOU currency
(`badCurrency()`) is `temBAD_CURRENCY` (106-110); a
negative limit is `temBAD_LIMIT` (112-116); a missing or
zero issuer in the limit amount is `temDST_NEEDED`
(119-125). A zero limit is legal and passes preflight.
[ANALISIS] The counterparty ("issuer"/destination) is
encoded in the limit amount's issuer field, not in a
separate destination field; there is no check in preflight
that the destination exists or differs from the sender —
those are preclaim/apply concerns (A4, A5).

## A3. Delegated permission check

[FAKTA] Without `sfDelegate`, `checkPermission` passes
(`SetTrust.cpp:133-135`). With a delegate, a missing
delegate entry is `tecNO_DELEGATE_PERMISSION` (137-141);
full transaction permission passes (143-144).
[FAKTA] Granular delegation is narrow: any flag outside
universal/SetfAuth/SetFreeze/ClearFreeze is rejected
(146-152), `sfQualityIn`/`sfQualityOut` presence is
rejected (154-155), and creating a non-existent line is
rejected (157-164). Each of `tfSetfAuth`, `tfSetFreeze`,
`tfClearFreeze` needs its matching granular permission
TrustlineAuthorize / TrustlineFreeze / TrustlineUnfreeze
(166-176), and the limit amount must equal the current
line limit — granular delegates cannot change the limit
(178-188).

## A4. Preclaim

[FAKTA] Missing sender account is `terNO_ACCOUNT`
(`SetTrust.cpp:196-200`). `tfSetfAuth` without
`lsfRequireAuth` on the sender is `tefNO_AUTH_REQUIRED`
(204-210) — authorization can only be granted by an issuer
that requires it.
[FAKTA] Self trust lines: with `fixTrustLinesToSelf`
enabled, sender == destination is `temDST_IS_SRC`
(217-221). Without it, a self line is `temDST_IS_SRC` only
if none exists; a pre-existing legacy self line passes
preclaim so doApply can delete it (222-239, 427-440).
[FAKTA] Missing destination is `tecNO_DST` in preclaim
only when `featureDisallowIncoming`, AMM, or
`featureSingleAssetVault` is enabled (241-247); otherwise
the missing-destination failure surfaces in doApply
(442-449). If the destination set
`lsfDisallowIncomingTrustline` (featureDisallowIncoming),
the result is `tecNO_PERMISSION`, except that with
`fixDisallowIncomingV1` an already-existing line may still
be modified (251-268).
[FAKTA] Pseudo-account destinations are restricted
(270-308): an AMM destination with no existing line
requires a non-empty AMM (`tecAMM_EMPTY`, 288-291) and the
LP-token currency (`tecNO_PERMISSION` otherwise, 292-293);
vault/loan-broker destinations require an existing line
(`tecNO_PERMISSION`, 298-305); any other pseudo account is
`tecPSEUDO_ACCOUNT` (306-307). An existing line passes in
each case.
[FAKTA] Freeze invariants are checked only under
`featureDeepFreeze` (310-360): `lsfNoFreeze` sender plus
set-freeze or set-deep-freeze is `tecNO_PERMISSION`
(313-321); setting and clearing freeze/deep-freeze in one
transaction is `tecNO_PERMISSION` (323-331); and the
computed post-state must not be deep-frozen without being
frozen — deep freeze requires freeze, and clearing freeze
while deep-frozen fails the same check (333-359, via
`computeFreezeFlags` at 34-64). [ANALISIS] Without
`featureDeepFreeze`, preclaim performs none of these
checks, but the deep-freeze flags themselves already
failed preflight (A2), so only plain freeze remains and
`computeFreezeFlags` still honours `lsfNoFreeze` at apply
time (590-599).

## A5. Apply: reserve, quality, existing line

[FAKTA] The creation reserve is zero while the sender owns
fewer than two items, else `accountReserve(ownerCount+1)`
(`SetTrust.cpp:384-406`) — the first two owned items do
not raise the enforced trust-line reserve.
[FAKTA] `sfQualityOut` equal to `QUALITY_ONE`
(1,000,000,000, `Quality.h:102`) is normalized to 0/absent
(408-413); on an existing line, absent quality fields keep
the stored values, a non-zero value sets the sender's side,
and zero clears the field (495-571), with `QUALITY_ONE`
again normalized to 0 on read-back (529-533, 601-605).
[FAKTA] On an existing line the sender-side limit is
overwritten with the new limit (483-489). Setting NoRipple
on a non-negative sender-side balance sets the flag; on a
negative balance it is `tecNO_PERMISSION` under `fix1578`
and silently not set without it (576-584); clearing
NoRipple always clears when set-flag is absent (585-588).
Freeze/deep-freeze flags are recomputed by
`computeFreezeFlags` (590-599), and `tfSetfAuth` sets the
sender-side auth flag with no corresponding clear path in
this transactor (630-633).
[FAKTA] Per-side reserve state is recomputed from quality,
NoRipple-versus-`lsfDefaultRipple` mismatch, freeze flag,
non-zero limit, and positive balance (607-621). Owner
count moves ±1 per side as reserve flags flip (635-667).
[ANALISIS] A side whose account lacks `lsfDefaultRipple`
and whose NoRipple flag is unset therefore counts toward
reserve even at zero limit and zero balance; the default
state that deletes a line requires both sides clear
(623, 672-678).
[FAKTA] If both sides are default (or the currency is
`badCurrency()`), the line is deleted via `trustDelete`
(672-678), which removes both owner-directory entries and
erases the state, `tefBAD_LEDGER` on directory failure
(`View.cpp:1886-1923`). Else, a reserve increase the prior
balance cannot cover is `tecINSUF_RESERVE_LINE` (122,
`TER.h:288`; `SetTrust.cpp:680-688`); otherwise the line
is updated in place (689-694).

## A6. Apply: new line creation

[FAKTA] Setting a non-existent line to defaults — zero
limit, no/default qualities, no `tfSetfAuth` — is
`tecNO_LINE_REDUNDANT` (127, `TER.h:293`;
`SetTrust.cpp:696-708`). Insufficient prior balance for
the creation reserve is `tecNO_LINE_INSUF_RESERVE` (126,
`TER.h:292`; `SetTrust.cpp:709-718`). Otherwise
`trustCreate` is called with auth/NoRipple/freeze/
deep-freeze booleans derived from the flags, zero balance,
the sender-side limit, and the qualities (719-746).
[FAKTA] `trustCreate` inserts the ripple state into both
owner directories (`tecDIR_FULL` on failure), sets the
sender-side limit and a zero peer limit, stores non-zero
qualities, sets the sender-side reserve flag plus any
auth/NoRipple/freeze/deep-freeze flags, sets the peer-side
NoRipple flag when the peer lacks `lsfDefaultRipple`, and
increments only the sender's owner count
(`View.cpp:1658-1782`, flags at 1746-1772, owner count at
1772). [ANALISIS] Rippling is therefore opt-out per side:
a new line ripples on a side only if that account set
`lsfDefaultRipple` or later clears NoRipple; the peer side
starts NoRipple by default for non-DefaultRipple accounts.
[FAKTA] Result-code anchors: `tecINSUF_RESERVE_LINE` 122,
`tecNO_DST` 124, `tecNO_LINE_INSUF_RESERVE` 126,
`tecNO_LINE_REDUNDANT` 127 (`TER.h:288-293`),
`tecAMM_EMPTY` 166 (`TER.h:332`), `tecPSEUDO_ACCOUNT` 196
(`TER.h:362`).

## What this does not prove

[ANALISIS] The harness is a synthetic branch model: it does
not execute postfiatd, `trustCreate`/`trustDelete`
internals beyond the cited flag/owner-count effects, fee or
reserve arithmetic in drops, quality semantics in payment
paths, or any ledger. Amendment enablement
(`featureDeepFreeze`, `fixTrustLinesToSelf`,
`featureDisallowIncoming`, `fixDisallowIncomingV1`,
`fix1578`) on any live network is not established; both
branches are documented where the code splits. Delegation
is modelled only at the `checkPermission` branch level.
MPT trust lines (MPTokenAuthorize) are a different
transactor and out of scope.
