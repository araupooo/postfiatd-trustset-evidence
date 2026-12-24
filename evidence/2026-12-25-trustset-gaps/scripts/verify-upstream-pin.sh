#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "TRANSACTION(ttTRUST_SET, 20, TrustSet," include/xrpl/protocol/detail/transactions.macro
grep -n "LEDGER_ENTRY(ltRIPPLE_STATE, 0x0072, RippleState, state," include/xrpl/protocol/detail/ledger_entries.macro
grep -n "tfTrustSetMask =" include/xrpl/protocol/TxFlags.h
grep -n "isLegalNet(STAmount" include/xrpl/protocol/STAmount.h
grep -n "computeFreezeFlags(" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "tecINTERNAL = 144" include/xrpl/protocol/TER.h
grep -n "tecNO_DELEGATE_PERMISSION = 198" include/xrpl/protocol/TER.h
grep -n "accountReserve(std::size_t" include/xrpl/protocol/Fees.h
grep -n "ammEnabled(Rules" src/libxrpl/protocol/AMMCore.cpp
grep -n "XRPL_FEATURE(DeepFreeze" include/xrpl/protocol/detail/features.macro
grep -n "^trustCreate(" src/libxrpl/ledger/View.cpp
grep -n "^trustDelete(" src/libxrpl/ledger/View.cpp
echo "UPSTREAM PIN CHECK PASS"
