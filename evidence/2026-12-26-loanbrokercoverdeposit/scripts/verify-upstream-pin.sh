#!/usr/bin/env bash
# Anchors-only disclaimer: this script fresh-fetches the pinned upstream
# commit and greps for the source anchors cited in REPORT.md / INDEX.md.
# It verifies that the cited files, functions, macro entry, flags and
# result codes exist at the pin; it does not build or execute upstream
# code and does not by itself prove the modelled branch semantics.
set -euo pipefail

PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
UPSTREAM="https://github.com/postfiatorg/postfiatd.git"

WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

git init -q "$WORK/upstream"
cd "$WORK/upstream"
git remote add origin "$UPSTREAM"
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD

HEAD_SHA="$(git rev-parse HEAD)"
if [ "$HEAD_SHA" != "$PIN" ]; then
    echo "PIN MISMATCH: HEAD=$HEAD_SHA expected=$PIN" >&2
    exit 1
fi
echo "PIN VERIFIED: $HEAD_SHA"

CPP="src/xrpld/app/tx/detail/LoanBrokerCoverDeposit.cpp"
HDR="src/xrpld/app/tx/detail/LoanBrokerCoverDeposit.h"
MACRO="include/xrpl/protocol/detail/transactions.macro"

grep -n "LoanBrokerCoverDeposit::checkExtraFeatures" "$CPP"
grep -n "LoanBrokerCoverDeposit::preflight" "$CPP"
grep -n "LoanBrokerCoverDeposit::preclaim" "$CPP"
grep -n "LoanBrokerCoverDeposit::doApply" "$CPP"
grep -n "class LoanBrokerCoverDeposit" "$HDR"
grep -n "TRANSACTION(ttLOAN_BROKER_COVER_DEPOSIT, 76" "$MACRO"
grep -n "featureLendingProtocol" "$MACRO" | head -n 5
grep -n "sfCoverAvailable" "$CPP"
grep -n "tecNO_ENTRY\|tecNO_PERMISSION\|tefBAD_LEDGER\|tecWRONG_ASSET" "$CPP"
grep -n "tecINSUFFICIENT_FUNDS\|tecINTERNAL\|temINVALID\|temBAD_AMOUNT" "$CPP"
grep -n "tfUniversalMask" include/xrpl/protocol/TxFlags.h
grep -n "checkLendingProtocolDependencies" \
    src/xrpld/app/misc/detail/LendingHelpers.cpp

echo "UPSTREAM PIN CHECK PASS"
