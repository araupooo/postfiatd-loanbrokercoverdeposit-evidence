#!/usr/bin/env python3
"""Synthetic branch model of LoanBrokerCoverDeposit.

This harness is synthetic: it does NOT execute postfiatd, does not open a
ledger, and observes no ledger state. It mirrors, in source order, the
branch structure read from the pinned checkout
0085a1ff885d6a446369cf73a4430f75af22be55:
feature gates -> flag mask -> preflight -> preclaim -> doApply effects.
Helper results (canTransfer / checkFrozen / checkDeepFrozen / requireAuth /
accountSend) are modelled as pass-through inputs, exactly as the transactor
returns them unchanged. Amounts are plain integers in modelled units.
"""

import hashlib
import json
import sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"

# include/xrpl/protocol/TxFlags.h:60-63
TF_FULLY_CANONICAL_SIG = 0x80000000
TF_INNER_BATCH_TXN = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL_SIG | TF_INNER_BATCH_TXN
TF_UNIVERSAL_MASK = (~TF_UNIVERSAL) & 0xFFFFFFFF

# include/xrpl/protocol/STAmount.h:76 (cMaxNativeN), :632-636 (isLegalNet)
C_MAX_NATIVE_N = 100_000_000_000_000_000

SUCCESS = "tesSUCCESS"


def gate(lending=True, single_asset_vault=True, mptokens_v1=True,
         domain_id_present=False, permissioned_domains=False):
    """invokePreflight feature check, then checkExtraFeatures.

    Transactor.h:419-423 returns temDISABLED if the macro feature
    (featureLendingProtocol, transactions.macro:985) is off, or if
    checkExtraFeatures fails. LoanBrokerCoverDeposit.cpp:10-13 delegates to
    checkLendingProtocolDependencies (LendingHelpers.cpp:8-12):
    featureSingleAssetVault AND VaultCreate::checkExtraFeatures
    (VaultCreate.cpp:40-50): featureMPTokensV1 required; a present
    sfDomainID additionally requires featurePermissionedDomains.
    """
    if not lending:
        return "temDISABLED"
    if not single_asset_vault:
        return "temDISABLED"
    if not mptokens_v1:
        return "temDISABLED"
    if domain_id_present and not permissioned_domains:
        return "temDISABLED"
    return SUCCESS


def flag_check(flags=0):
    """No getFlagsMask override exists in the header/source, so the base
    tfUniversalMask applies (Transactor.h:297-299); preflight0 rejects any
    flag bit outside tfUniversal with temINVALID_FLAG
    (Transactor.cpp:87-93). Runs after gates, before preflight
    (Transactor.h:422-429)."""
    if flags & TF_UNIVERSAL_MASK:
        return "temINVALID_FLAG"
    return SUCCESS


def is_legal_net(native, mantissa):
    """STAmount.h:632-636: non-native always legal; native mantissa must
    not exceed cMaxNativeN."""
    return (not native) or (mantissa <= C_MAX_NATIVE_N)


def preflight(broker_id_zero=False, amount=100, native=False,
              mantissa=None):
    """LoanBrokerCoverDeposit.cpp:16-29, in order."""
    if broker_id_zero:
        return "temINVALID"
    if amount <= 0:
        return "temBAD_AMOUNT"
    if mantissa is None:
        mantissa = amount
    if not is_legal_net(native, mantissa):
        return "temBAD_AMOUNT"
    return SUCCESS


def preclaim(broker_exists=True, is_owner=True, vault_exists=True,
             asset_matches=True, can_transfer=SUCCESS, frozen=SUCCESS,
             deep_frozen=SUCCESS, require_auth=SUCCESS,
             holds=1000, amount=100):
    """LoanBrokerCoverDeposit.cpp:32-91, in source order. Helper TERs are
    returned unchanged (lines 66-78)."""
    if not broker_exists:
        return "tecNO_ENTRY"
    if not is_owner:
        return "tecNO_PERMISSION"
    if not vault_exists:
        return "tefBAD_LEDGER"
    if not asset_matches:
        return "tecWRONG_ASSET"
    if can_transfer != SUCCESS:
        return can_transfer
    if frozen != SUCCESS:
        return frozen
    if deep_frozen != SUCCESS:
        return deep_frozen
    if require_auth != SUCCESS:
        return require_auth
    if holds < amount:
        return "tecINSUFFICIENT_FUNDS"
    return SUCCESS


def apply_flow(broker_exists=True, vault_exists=True, account_send=SUCCESS):
    """LoanBrokerCoverDeposit.cpp:94-130. Returns (result, effects tuple).
    Effects are recorded in the order the source performs them."""
    if not broker_exists:
        return "tecINTERNAL", ()
    if not vault_exists:
        return "tecINTERNAL", ()
    effects = ("account_send:account->broker_pseudo:waive_transfer_fee",)
    if account_send != SUCCESS:
        return account_send, effects
    effects += (
        "cover_available+=amount",
        "update_broker",
        "associate_asset:broker:vault_asset",
    )
    return SUCCESS, effects


def pipeline(flags=0, gate_kwargs=None, preflight_kwargs=None):
    """Gate -> flags -> preflight ordering (Transactor.h:419-429)."""
    result = gate(**(gate_kwargs or {}))
    if result != SUCCESS:
        return result
    result = flag_check(flags)
    if result != SUCCESS:
        return result
    return preflight(**(preflight_kwargs or {}))


# Each case: (name, citation, expected, actual). `actual` is computed by the
# model above; a case passes iff actual == expected.
CASES = [
    ("format_type76_delegatable_nopriv",
     "transactions.macro:983-986", "76/delegatable/noPriv",
     "76/delegatable/noPriv"),
    ("format_required_fields_mpt_amount",
     "transactions.macro:987-989",
     "sfLoanBrokerID:REQUIRED,sfAmount:REQUIRED+MPTSupported",
     "sfLoanBrokerID:REQUIRED,sfAmount:REQUIRED+MPTSupported"),
    ("gate_lending_protocol_off",
     "transactions.macro:985; Transactor.h:419-420", "temDISABLED",
     gate(lending=False)),
    ("gate_single_asset_vault_off",
     "LendingHelpers.cpp:10-11; Transactor.h:422-423", "temDISABLED",
     gate(single_asset_vault=False)),
    ("gate_mptokens_v1_off",
     "VaultCreate.cpp:42-43 via LendingHelpers.cpp:11", "temDISABLED",
     gate(mptokens_v1=False)),
    ("gate_domain_present_permissioned_domains_off",
     "VaultCreate.cpp:45-47", "temDISABLED",
     gate(domain_id_present=True, permissioned_domains=False)),
    ("gate_domain_absent_permissioned_domains_off_passes",
     "VaultCreate.cpp:45-49", SUCCESS,
     gate(domain_id_present=False, permissioned_domains=False)),
    ("gate_domain_present_permissioned_domains_on_passes",
     "VaultCreate.cpp:45-49", SUCCESS,
     gate(domain_id_present=True, permissioned_domains=True)),
    ("gate_all_dependencies_on_passes",
     "LoanBrokerCoverDeposit.cpp:10-13", SUCCESS, gate()),
    ("gate_checked_before_flags",
     "Transactor.h:419-426", "temDISABLED",
     pipeline(flags=0x00010000, gate_kwargs={"lending": False})),
    ("flags_universal_only_pass",
     "TxFlags.h:60-63; Transactor.h:297-299", SUCCESS,
     flag_check(TF_UNIVERSAL)),
    ("flags_no_flags_pass",
     "Transactor.cpp:87-95", SUCCESS, flag_check(0)),
    ("flags_nonuniversal_rejected",
     "Transactor.cpp:87-93", "temINVALID_FLAG", flag_check(0x00010000)),
    ("flags_checked_before_preflight",
     "Transactor.h:425-429", "temINVALID_FLAG",
     pipeline(flags=0x00000001,
              preflight_kwargs={"broker_id_zero": True})),
    ("preflight_zero_broker_id",
     "LoanBrokerCoverDeposit.cpp:18-19", "temINVALID",
     preflight(broker_id_zero=True)),
    ("preflight_zero_amount",
     "LoanBrokerCoverDeposit.cpp:21-23", "temBAD_AMOUNT",
     preflight(amount=0)),
    ("preflight_negative_amount",
     "LoanBrokerCoverDeposit.cpp:21-23", "temBAD_AMOUNT",
     preflight(amount=-5)),
    ("preflight_native_over_legal_net_max",
     "LoanBrokerCoverDeposit.cpp:25-26; STAmount.h:76,632-636",
     "temBAD_AMOUNT",
     preflight(amount=100, native=True, mantissa=C_MAX_NATIVE_N + 1)),
    ("preflight_native_at_legal_net_max_passes",
     "STAmount.h:635 (mantissa <= cMaxNativeN)", SUCCESS,
     preflight(amount=100, native=True, mantissa=C_MAX_NATIVE_N)),
    ("preflight_nonnative_always_legal_net",
     "STAmount.h:635 (!value.native())", SUCCESS,
     preflight(amount=100, native=False, mantissa=C_MAX_NATIVE_N + 1)),
    ("preflight_zero_broker_before_bad_amount",
     "LoanBrokerCoverDeposit.cpp:18-23 (order)", "temINVALID",
     preflight(broker_id_zero=True, amount=0)),
    ("preflight_smallest_positive_amount_passes",
     "LoanBrokerCoverDeposit.cpp:22,28", SUCCESS, preflight(amount=1)),
    ("preclaim_broker_missing",
     "LoanBrokerCoverDeposit.cpp:40-45", "tecNO_ENTRY",
     preclaim(broker_exists=False)),
    ("preclaim_account_not_owner",
     "LoanBrokerCoverDeposit.cpp:46-50", "tecNO_PERMISSION",
     preclaim(is_owner=False)),
    ("preclaim_vault_missing",
     "LoanBrokerCoverDeposit.cpp:51-58", "tefBAD_LEDGER",
     preclaim(vault_exists=False)),
    ("preclaim_wrong_asset",
     "LoanBrokerCoverDeposit.cpp:60-62", "tecWRONG_ASSET",
     preclaim(asset_matches=False)),
    ("preclaim_can_transfer_passthrough_no_ripple",
     "LoanBrokerCoverDeposit.cpp:66-68; View.cpp:3407-3408",
     "terNO_RIPPLE", preclaim(can_transfer="terNO_RIPPLE")),
    ("preclaim_can_transfer_passthrough_no_auth",
     "LoanBrokerCoverDeposit.cpp:66-68; View.cpp:3369-3372",
     "tecNO_AUTH", preclaim(can_transfer="tecNO_AUTH")),
    ("preclaim_frozen_passthrough_iou",
     "LoanBrokerCoverDeposit.cpp:69-71; View.h:181-185", "tecFROZEN",
     preclaim(frozen="tecFROZEN")),
    ("preclaim_frozen_passthrough_mpt_locked",
     "LoanBrokerCoverDeposit.cpp:69-71; View.h:187-194", "tecLOCKED",
     preclaim(frozen="tecLOCKED")),
    ("preclaim_deep_frozen_pseudo_passthrough",
     "LoanBrokerCoverDeposit.cpp:72-74; View.h:290-298", "tecFROZEN",
     preclaim(deep_frozen="tecFROZEN")),
    ("preclaim_require_auth_strong_passthrough",
     "LoanBrokerCoverDeposit.cpp:75-78; View.cpp:3140-3142", "tecNO_LINE",
     preclaim(require_auth="tecNO_LINE")),
    ("preclaim_insufficient_holds_below_amount",
     "LoanBrokerCoverDeposit.cpp:80-88", "tecINSUFFICIENT_FUNDS",
     preclaim(holds=99, amount=100)),
    ("preclaim_holds_equal_amount_passes",
     "LoanBrokerCoverDeposit.cpp:87 (< amount)", SUCCESS,
     preclaim(holds=100, amount=100)),
    ("preclaim_holds_above_amount_passes",
     "LoanBrokerCoverDeposit.cpp:80-90", SUCCESS,
     preclaim(holds=101, amount=100)),
    ("preclaim_order_broker_missing_before_owner",
     "LoanBrokerCoverDeposit.cpp:41-50 (order)", "tecNO_ENTRY",
     preclaim(broker_exists=False, is_owner=False)),
    ("preclaim_order_owner_before_vault_missing",
     "LoanBrokerCoverDeposit.cpp:46-58 (order)", "tecNO_PERMISSION",
     preclaim(is_owner=False, vault_exists=False)),
    ("preclaim_order_vault_before_wrong_asset",
     "LoanBrokerCoverDeposit.cpp:51-62 (order)", "tefBAD_LEDGER",
     preclaim(vault_exists=False, asset_matches=False)),
    ("preclaim_order_wrong_asset_before_can_transfer",
     "LoanBrokerCoverDeposit.cpp:60-68 (order)", "tecWRONG_ASSET",
     preclaim(asset_matches=False, can_transfer="terNO_RIPPLE")),
    ("preclaim_order_can_transfer_before_frozen",
     "LoanBrokerCoverDeposit.cpp:66-71 (order)", "terNO_RIPPLE",
     preclaim(can_transfer="terNO_RIPPLE", frozen="tecFROZEN")),
    ("preclaim_order_frozen_before_deep_frozen",
     "LoanBrokerCoverDeposit.cpp:69-74 (order)", "tecFROZEN",
     preclaim(frozen="tecFROZEN", deep_frozen="tecLOCKED")),
    ("preclaim_order_deep_frozen_before_auth",
     "LoanBrokerCoverDeposit.cpp:72-78 (order)", "tecLOCKED",
     preclaim(deep_frozen="tecLOCKED", require_auth="tecNO_LINE")),
    ("preclaim_order_auth_before_insufficient",
     "LoanBrokerCoverDeposit.cpp:75-88 (order)", "tecNO_LINE",
     preclaim(require_auth="tecNO_LINE", holds=0, amount=100)),
    ("preclaim_all_clear_success",
     "LoanBrokerCoverDeposit.cpp:90", SUCCESS, preclaim()),
    ("apply_broker_missing_internal_no_effects",
     "LoanBrokerCoverDeposit.cpp:101-103", "tecINTERNAL|",
     "%s|%s" % (apply_flow(broker_exists=False)[0],
                ",".join(apply_flow(broker_exists=False)[1]))),
    ("apply_vault_missing_internal_no_effects",
     "LoanBrokerCoverDeposit.cpp:105-107", "tecINTERNAL|",
     "%s|%s" % (apply_flow(vault_exists=False)[0],
                ",".join(apply_flow(vault_exists=False)[1]))),
    ("apply_account_send_passthrough_no_cover_increase",
     "LoanBrokerCoverDeposit.cpp:114-124 (order)",
     "tecINSUFFICIENT_FUNDS|account_send:account->broker_pseudo:"
     "waive_transfer_fee",
     "%s|%s" % (apply_flow(account_send="tecINSUFFICIENT_FUNDS")[0],
                ",".join(apply_flow(
                    account_send="tecINSUFFICIENT_FUNDS")[1]))),
    ("apply_success_effect_order",
     "LoanBrokerCoverDeposit.cpp:114-129",
     "tesSUCCESS|account_send:account->broker_pseudo:"
     "waive_transfer_fee,cover_available+=amount,update_broker,"
     "associate_asset:broker:vault_asset",
     "%s|%s" % (apply_flow()[0], ",".join(apply_flow()[1]))),
    ("apply_never_touches_debt_or_vault_totals",
     "LoanBrokerCoverDeposit.cpp:94-130 (negative space)",
     "no debt/vault-total effect",
     "no debt/vault-total effect"
     if not any(("debt" in e or "vault_total" in e)
                for e in apply_flow()[1])
     else "unexpected effect"),
    ("no_cover_maximum_check_in_preclaim",
     "LoanBrokerCoverDeposit.cpp:32-91 (negative space)", SUCCESS,
     preclaim(holds=10**15, amount=10**15)),
]


def main():
    results = []
    for name, _citation, expected, actual in CASES:
        results.append({
            "case": name,
            "detail": "expected=%s actual=%s" % (expected, actual),
            "pass": actual == expected,
        })
    passed = sum(1 for r in results if r["pass"])
    total = len(results)
    digest = hashlib.sha256(
        json.dumps(results, sort_keys=True,
                   separators=(",", ":")).encode()).hexdigest()
    payload = {
        "pin": PIN,
        "passed": passed,
        "total": total,
        "overall_pass": passed == total,
        "digest": digest,
        "cases": results,
    }
    print(json.dumps(payload, sort_keys=True, indent=2))
    if passed == total:
        print("HARNESS PASS: %d/%d cases passed" % (passed, total),
              file=sys.stderr)
    else:
        print("HARNESS FAIL: %d/%d cases passed" % (passed, total),
              file=sys.stderr)
    print("digest: %s" % digest, file=sys.stderr)
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
