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
grep -n "SetTrust::preflight" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "SetTrust::checkPermission" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "SetTrust::preclaim" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "SetTrust::doApply" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "tfTrustSetMask" include/xrpl/protocol/TxFlags.h
grep -n "TRANSACTION(ttTRUST_SET, 20, TrustSet," include/xrpl/protocol/detail/transactions.macro
grep -n "lsfLowReserve" include/xrpl/protocol/LedgerFormats.h
grep -n "tecNO_LINE_REDUNDANT = 127" include/xrpl/protocol/TER.h
grep -n "featureDeepFreeze" src/xrpld/app/tx/detail/SetTrust.cpp
grep -n "trustCreate(" src/libxrpl/ledger/View.cpp
echo "UPSTREAM PIN CHECK PASS"
