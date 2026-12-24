#!/usr/bin/env python3
"""Synthetic offline gap-closure model for TrustSet (SetTrust) branches
at pinned postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55.

Non-executing: this does not execute postfiatd, does not load a ledger,
and does not observe a network. It models only the branches that the
2026-12-24 evidence pack (46 cases) did not case-cover, as audited in
REPORT.md. Every constant and branch cites pinned source lines.
"""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
QUALITY_ONE = 1_000_000_000          # Quality.h:102
C_MAX_NATIVE_N = 100_000_000_000_000_000  # STAmount.h:76

# TxFlags.h:60-62,115-125. Note: tfUniversal is two bits, not one.
TF_FULLY_CANONICAL = 0x80000000
TF_INNER_BATCH = 0x40000000
TF_UNIVERSAL = TF_FULLY_CANONICAL | TF_INNER_BATCH
TF_SETF_AUTH = 0x00010000
TF_SET_NO_RIPPLE = 0x00020000
TF_CLEAR_NO_RIPPLE = 0x00040000
TF_SET_FREEZE = 0x00100000
TF_CLEAR_FREEZE = 0x00200000
TF_SET_DEEP_FREEZE = 0x00400000
TF_CLEAR_DEEP_FREEZE = 0x00800000
TRUSTSET_FLAGS = (TF_SETF_AUTH | TF_SET_NO_RIPPLE | TF_CLEAR_NO_RIPPLE |
                  TF_SET_FREEZE | TF_CLEAR_FREEZE | TF_SET_DEEP_FREEZE |
                  TF_CLEAR_DEEP_FREEZE)
TF_TRUSTSET_MASK = (~(TF_UNIVERSAL | TRUSTSET_FLAGS)) & 0xFFFFFFFF
TF_PERMISSION_MASK = (~(TF_UNIVERSAL | TF_SETF_AUTH | TF_SET_FREEZE |
                        TF_CLEAR_FREEZE)) & 0xFFFFFFFF

# LedgerFormats.h:159-168 (line flags)
LSF_LOW_RESERVE, LSF_HIGH_RESERVE = 0x00010000, 0x00020000
LSF_LOW_AUTH, LSF_HIGH_AUTH = 0x00040000, 0x00080000
LSF_LOW_NO_RIPPLE, LSF_HIGH_NO_RIPPLE = 0x00100000, 0x00200000
LSF_LOW_FREEZE, LSF_HIGH_FREEZE = 0x00400000, 0x00800000
LSF_LOW_DEEP_FREEZE, LSF_HIGH_DEEP_FREEZE = 0x02000000, 0x04000000

# sfields.macro:84-89,145-146,253-258 (name -> (type, field number))
SFIELDS = {
    "sfHighQualityIn": ("UINT32", 16), "sfHighQualityOut": ("UINT32", 17),
    "sfLowQualityIn": ("UINT32", 18), "sfLowQualityOut": ("UINT32", 19),
    "sfQualityIn": ("UINT32", 20), "sfQualityOut": ("UINT32", 21),
    "sfLowNode": ("UINT64", 7), "sfHighNode": ("UINT64", 8),
    "sfBalance": ("AMOUNT", 2), "sfLimitAmount": ("AMOUNT", 3),
    "sfLowLimit": ("AMOUNT", 6), "sfHighLimit": ("AMOUNT", 7),
}
# ledger_entries.macro:295-307
RIPPLE_STATE = {
    "type": 0x0072,
    "required": ("sfBalance", "sfLowLimit", "sfHighLimit",
                 "sfPreviousTxnID", "sfPreviousTxnLgrSeq"),
    "optional": ("sfLowNode", "sfLowQualityIn", "sfLowQualityOut",
                 "sfHighNode", "sfHighQualityIn", "sfHighQualityOut"),
}
# features.macro:52,58,83,85,90,92,95,116 (supported, vote default)
FEATURES = {
    "featureSingleAssetVault": ("yes", "DefaultNo"),   # :52
    "featureDeepFreeze": ("yes", "DefaultYes"),        # :58
    "fixDisallowIncomingV1": ("yes", "DefaultYes"),     # :83
    "featureAMM": ("yes", "DefaultYes"),                # :85
    "fixUniversalNumber": ("yes", "DefaultYes"),        # :90
    "featureDisallowIncoming": ("yes", "DefaultYes"),   # :92
    "fixTrustLinesToSelf": ("yes", "DefaultYes"),       # :95
    "fix1578": ("yes", "DefaultYes"),                   # :116
}
# TER.h:89-114,170,174,217,287-293,304-305,310,332,362,364.
# Malformed/failure/retryable codes are unnumbered enum entries in
# their class ranges; only the tec-class values below are explicit.
TEC_VALUES = {
    "tecDIR_FULL": 121, "tecINSUF_RESERVE_LINE": 122, "tecNO_DST": 124,
    "tecNO_LINE_INSUF_RESERVE": 126, "tecNO_LINE_REDUNDANT": 127,
    "tecNO_TARGET": 138, "tecNO_PERMISSION": 139, "tecINTERNAL": 144,
    "tecAMM_EMPTY": 166, "tecPSEUDO_ACCOUNT": 196,
    "tecNO_DELEGATE_PERMISSION": 198,
}
TER_CLASSES = {
    "temBAD_AMOUNT": "tem", "temBAD_CURRENCY": "tem",
    "temBAD_LIMIT": "tem", "temDST_IS_SRC": "tem",
    "temDST_NEEDED": "tem", "temINVALID_FLAG": "tem",
    "temDISABLED": "tem", "tefBAD_LEDGER": "tef",
    "tefNO_AUTH_REQUIRED": "tef", "terNO_ACCOUNT": "ter",
}


def invoke_preflight(tx_feature=None, feature_enabled=False,
                     extra_features=True, flags=0):
    """Transactor.h:412-435 order, with TrustSet's inputs.

    transactions.macro:305-313 gives ttTRUST_SET uint256{} (no feature)
    and SetTrust.h:29-54 declares no checkExtraFeatures override, so
    the base returning true (Transactor.h:375-379) applies. The flag
    mask is applied by preflight1/preflight0 (Transactor.cpp:87-93)
    before SetTrust::preflight itself runs.
    """
    if tx_feature is not None and not feature_enabled:
        return "temDISABLED"
    if not extra_features:
        return "temDISABLED"
    if flags & TF_TRUSTSET_MASK:
        return "temINVALID_FLAG"
    return "tesSUCCESS"  # then T::preflight, preflight2, sig checks


def is_legal_net(native, mantissa):
    # STAmount.h:632-636: only native amounts are bounded.
    return (not native) or mantissa <= C_MAX_NATIVE_N


def quality_apply(present_in, quality_in, present_out, quality_out,
                  stored_in=None, stored_out=None):
    """SetTrust.cpp:370-372,408-413,495-571,529-533,601-605.

    Returns (stored_in, stored_out, reserve_in, reserve_out) for the
    sender side. Present quality-out QUALITY_ONE is normalized to 0
    before the existing-line logic, so it clears the field; present
    quality-in QUALITY_ONE is stored as-is and only read as 0 for the
    reserve predicate. Absent fields retain stored values.
    """
    if present_out and quality_out == QUALITY_ONE:
        quality_out = 0
    new_in = (quality_in or None) if present_in else stored_in
    new_out = (quality_out or None) if present_out else stored_out
    reserve_in = 0 if (new_in or 0) == QUALITY_ONE else (new_in or 0)
    reserve_out = 0 if (new_out or 0) == QUALITY_ONE else (new_out or 0)
    return new_in, new_out, reserve_in, reserve_out


def check_permission_gap(delegate=True, entry=True, full=False, flags=0,
                         quality=False, line=True, granular=(),
                         account=10, issuer=20, low_limit=(100, 10),
                         high_limit=(100, 20), limit=(100, 20)):
    """SetTrust.cpp:130-191, gap branches only.

    Limits are (value, issuer). The granular limit comparison rewrites
    the submitted issuer to the sender (184-188) and compares against
    the sender-side stored limit (180-182: high iff account > issuer).
    """
    if not delegate:
        return "tesSUCCESS"
    if not entry:
        return "tecNO_DELEGATE_PERMISSION"
    if full:  # checkTxPermission success short-circuits (143-144)
        return "tesSUCCESS"
    if flags & TF_PERMISSION_MASK:
        return "tecNO_DELEGATE_PERMISSION"
    if quality:
        return "tecNO_DELEGATE_PERMISSION"
    if not line:
        return "tecNO_DELEGATE_PERMISSION"
    if flags & TF_SETF_AUTH and "authorize" not in granular:
        return "tecNO_DELEGATE_PERMISSION"
    if flags & TF_SET_FREEZE and "freeze" not in granular:
        return "tecNO_DELEGATE_PERMISSION"
    if flags & TF_CLEAR_FREEZE and "unfreeze" not in granular:
        return "tecNO_DELEGATE_PERMISSION"
    current = high_limit if account > issuer else low_limit
    if current != (limit[0], account):
        return "tecNO_DELEGATE_PERMISSION"
    return "tesSUCCESS"


def compute_freeze_flags(uflags, high, nofreeze, set_f, clear_f,
                         set_df, clear_df):
    # SetTrust.cpp:34-64, verbatim branch structure.
    if set_f and not clear_f and not nofreeze:
        uflags |= LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE
    elif clear_f and not set_f:
        uflags &= ~(LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE)
    if set_df and not clear_df and not nofreeze:
        uflags |= LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE
    elif clear_df and not set_df:
        uflags &= ~(LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE)
    return uflags


def preclaim_gap(dst_exists=True, disallow_feature=True, disallow=False,
                 fix_v1=True, line_exists=False, pseudo=None,
                 amm_object=True, amm_lp=10, amm_currency_match=True,
                 amm_enabled=False, vault_feature=False, flags=0,
                 nofreeze=False, line_flags=0, high=True,
                 deepfreeze=True):
    """SetTrust.cpp:241-360, gap branches only (auth/self already
    covered by the 2026-12-24 pack and assumed passed)."""
    gated = disallow_feature or amm_enabled or vault_feature
    if gated and not dst_exists:
        return "tecNO_DST"
    if disallow_feature and dst_exists and disallow:
        if not (fix_v1 and line_exists):
            return "tecNO_PERMISSION"
    if dst_exists and pseudo == "amm":
        if line_exists:
            pass
        elif amm_object:
            if amm_lp == 0:
                return "tecAMM_EMPTY"
            if not amm_currency_match:
                return "tecNO_PERMISSION"
        else:
            return "tecINTERNAL"  # 295-296
    elif dst_exists and pseudo in ("vault", "loanbroker"):
        if not line_exists:
            return "tecNO_PERMISSION"
    elif dst_exists and pseudo == "other":
        return "tecPSEUDO_ACCOUNT"
    if deepfreeze:
        set_f = bool(flags & TF_SET_FREEZE)
        set_df = bool(flags & TF_SET_DEEP_FREEZE)
        clear_f = bool(flags & TF_CLEAR_FREEZE)
        clear_df = bool(flags & TF_CLEAR_DEEP_FREEZE)
        if nofreeze and (set_f or set_df):
            return "tecNO_PERMISSION"
        if (set_f or set_df) and (clear_f or clear_df):
            return "tecNO_PERMISSION"
        uflags = compute_freeze_flags(line_flags, high, nofreeze,
                                      set_f, clear_f, set_df, clear_df)
        frozen = uflags & (LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE)
        deep = uflags & (LSF_HIGH_DEEP_FREEZE if high
                         else LSF_LOW_DEEP_FREEZE)
        if deep and not frozen:
            return "tecNO_PERMISSION"
    return "tesSUCCESS"


def account_reserve(owner_count, base=10, increment=2):
    # Fees.h:48-52: reserve base plus ownerCount increments.
    return base + owner_count * increment


def reserve_create(owner_count, load_factor=1):
    # SetTrust.cpp:404-406; not scaled by load (679,709-710), so the
    # load factor is accepted here only to prove it is unused.
    del load_factor
    return 0 if owner_count < 2 else account_reserve(owner_count + 1)


def create_derivation(flags, limit=100, present_in=False, quality_in=0,
                      present_out=False, quality_out=0):
    """SetTrust.cpp:696-746: redundant test and trustCreate booleans.

    Quality-out is normalized first (412-413); quality-in is not.
    No-ripple and freeze pass set-and-not-cleared (738-739); deep
    freeze passes the set bit as-is (740); auth as-is (737).
    """
    if present_out and quality_out == QUALITY_ONE:
        quality_out = 0
    redundant = (not limit and (not present_in or not quality_in)
                 and (not present_out or not quality_out)
                 and not flags & TF_SETF_AUTH)
    return {
        "redundant": redundant,
        "auth": bool(flags & TF_SETF_AUTH),
        "no_ripple": bool(flags & TF_SET_NO_RIPPLE)
                     and not flags & TF_CLEAR_NO_RIPPLE,
        "freeze": bool(flags & TF_SET_FREEZE)
                  and not flags & TF_CLEAR_FREEZE,
        "deep_freeze": bool(flags & TF_SET_DEEP_FREEZE),
        "quality_in": quality_in if present_in else 0,
        "quality_out": quality_out if present_out else 0,
    }


def trust_create_gap(src_high=False, low_dir_ok=True, high_dir_ok=True,
                     peer_exists=True, peer_default_ripple=True,
                     auth=False, no_ripple=False, freeze=False,
                     deep_freeze=False, balance=0, limit=100,
                     quality_in=0, quality_out=0, low_node=7,
                     high_node=8):
    """View.cpp:1658-1782 for the SetTrust call shape (limit issuer is
    the creator, so bSetDst is false and bSetHigh == bSrcHigh)."""
    if not low_dir_ok:
        return {"result": "tecDIR_FULL", "stage": "low_dir"}   # 1695-1701
    if not high_dir_ok:
        return {"result": "tecDIR_FULL", "stage": "high_dir"}  # 1703-1709
    if not peer_exists:
        return {"result": "tecNO_TARGET"}                       # 1722-1725
    flags = LSF_HIGH_RESERVE if src_high else LSF_LOW_RESERVE
    if auth:
        flags |= LSF_HIGH_AUTH if src_high else LSF_LOW_AUTH
    if no_ripple:
        flags |= LSF_HIGH_NO_RIPPLE if src_high else LSF_LOW_NO_RIPPLE
    if freeze:
        flags |= LSF_HIGH_FREEZE if src_high else LSF_LOW_FREEZE
    if deep_freeze:
        flags |= LSF_HIGH_DEEP_FREEZE if src_high else LSF_LOW_DEEP_FREEZE
    if not peer_default_ripple:
        flags |= LSF_LOW_NO_RIPPLE if src_high else LSF_HIGH_NO_RIPPLE
    return {
        "result": "tesSUCCESS", "flags": flags,
        "sfLowNode": low_node, "sfHighNode": high_node,  # 1728-1729
        "sfLowLimit": 0 if src_high else limit,          # 1731-1736
        "sfHighLimit": limit if src_high else 0,
        "sfLowQualityIn": quality_in if (quality_in and not src_high)
                          else None,                     # 1738-1744
        "sfHighQualityIn": quality_in if (quality_in and src_high)
                           else None,
        "sfLowQualityOut": quality_out if (quality_out and not src_high)
                           else None,
        "sfHighQualityOut": quality_out if (quality_out and src_high)
                            else None,
        "sfBalance": -balance if src_high else balance,  # 1775-1776
        "creator_owner_delta": 1, "peer_owner_delta": 0,  # 1772
    }


def existing_gap(high=True, low_balance=0, low_limit=111, high_limit=222,
                 new_limit=333, flags=0, line_flags=0, nofreeze=False,
                 fix1578=True):
    """SetTrust.cpp:467-633 gap branches: balance sign, sender-side
    limit overwrite, no-ripple set/clear/both, freeze/auth apply."""
    sender_balance = -low_balance if high else low_balance
    out = {
        "sfBalance": low_balance, "high_balance": -low_balance,
        "sfLowLimit": low_limit if high else new_limit,
        "sfHighLimit": new_limit if high else high_limit,
        "result": "tesSUCCESS", "flags": line_flags,
    }
    set_nr = bool(flags & TF_SET_NO_RIPPLE)
    clear_nr = bool(flags & TF_CLEAR_NO_RIPPLE)
    if set_nr and not clear_nr:                       # 576-584
        if sender_balance >= 0:
            out["flags"] |= LSF_HIGH_NO_RIPPLE if high else LSF_LOW_NO_RIPPLE
        elif fix1578:
            out["result"] = "tecNO_PERMISSION"
    elif clear_nr and not set_nr:                     # 585-588
        out["flags"] &= ~(LSF_HIGH_NO_RIPPLE if high
                          else LSF_LOW_NO_RIPPLE)
    out["flags"] = compute_freeze_flags(              # 590-599
        out["flags"], high, nofreeze, bool(flags & TF_SET_FREEZE),
        bool(flags & TF_CLEAR_FREEZE), bool(flags & TF_SET_DEEP_FREEZE),
        bool(flags & TF_CLEAR_DEEP_FREEZE))
    if flags & TF_SETF_AUTH:                          # 630-633
        out["flags"] |= LSF_HIGH_AUTH if high else LSF_LOW_AUTH
    return out


def reserve_set(quality_in=0, quality_out=0, no_ripple=False,
                default_ripple=False, freeze=False, limit=0, balance=0,
                auth=False, deep_freeze=False):
    """SetTrust.cpp:611-621. Auth/deep-freeze are accepted only to
    prove they are absent from the predicate."""
    del auth, deep_freeze
    return bool(quality_in or quality_out
                or (not no_ripple) != default_ripple
                or freeze or limit or balance > 0)


def owner_transitions(low_set, low_reserved, high_set, high_reserved,
                      sender_high):
    """SetTrust.cpp:635-667: per-side +/-1 and sender reserve-increase
    flag (only the sender side sets bReserveIncrease, 641-642/658-659)."""
    low_delta = (1 if low_set and not low_reserved else
                 -1 if not low_set and low_reserved else 0)
    high_delta = (1 if high_set and not high_reserved else
                  -1 if not high_set and high_reserved else 0)
    increase = (high_delta == 1) if sender_high else (low_delta == 1)
    return low_delta, high_delta, increase


def delete_decision(low_set, high_set, bad_currency=False,
                    low_remove_ok=True, high_remove_ok=True):
    """SetTrust.cpp:623,672-678 plus View.cpp:1899-1923."""
    if not (not low_set and not high_set) and not bad_currency:
        return "keep"
    if not low_remove_ok or not high_remove_ok:
        return "tefBAD_LEDGER"
    return "trustDelete"


CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco


@case("gap_no_tx_feature_gate_invoke_order")
def _():
    # TrustSet inputs: no feature, base extra-features true.
    assert invoke_preflight() == "tesSUCCESS"
    # Counterfactuals prove the order the pack never modelled.
    assert invoke_preflight(tx_feature="f") == "temDISABLED"
    assert invoke_preflight(tx_feature="f", feature_enabled=True,
                            extra_features=False) == "temDISABLED"
    return invoke_preflight(flags=0x00000001) == "temINVALID_FLAG"

@case("gap_flag_mask_rejects_outside_bit")
def _():
    assert TF_UNIVERSAL == 0xC0000000
    assert invoke_preflight(flags=TF_UNIVERSAL | TRUSTSET_FLAGS) == "tesSUCCESS"
    assert invoke_preflight(flags=0x00080000) == "temINVALID_FLAG"
    return invoke_preflight(flags=0x20000000) == "temINVALID_FLAG"

@case("gap_field_numbers_ripple_state_optional_limit")
def _():
    assert SFIELDS["sfLimitAmount"] == ("AMOUNT", 3)
    assert SFIELDS["sfQualityIn"] == ("UINT32", 20)
    assert SFIELDS["sfQualityOut"] == ("UINT32", 21)
    assert SFIELDS["sfLowNode"] == ("UINT64", 7)
    # Format-optional (transactions.macro:310-312) yet read
    # unconditionally in preflight/doApply (SetTrust.cpp:94,370):
    # an absent limit therefore behaves as a zero amount with no
    # issuer, which the issuer check rejects, not as a skipped check.
    absent = {"value": 0, "issuer": None}
    assert absent["issuer"] is None  # -> temDST_NEEDED at 121-125
    # Ledger object (ledger_entries.macro:295-307).
    assert RIPPLE_STATE["type"] == 0x0072
    assert "sfPreviousTxnID" in RIPPLE_STATE["required"]
    assert "sfLowQualityIn" in RIPPLE_STATE["optional"]
    return len(RIPPLE_STATE["required"]) == 5 and \
        len(RIPPLE_STATE["optional"]) == 6

@case("gap_line_keylet_canonical_minmax_bhigh")
def _():
    # Indexes.cpp:264-273: minmax order, currency in the hash input.
    def key(a, b, ccy):
        lo, hi = min(a, b), max(a, b)
        return (lo, hi, ccy)
    assert key(20, 10, "USD") == key(10, 20, "USD")
    assert key(10, 20, "USD") != key(10, 20, "EUR")
    # Side is account-ID order (SetTrust.cpp:333,378), not issuer role.
    return (20 > 10) is True and (10 > 20) is False

@case("gap_islegalnet_native_mantissa_boundary")
def _():
    assert is_legal_net(True, C_MAX_NATIVE_N)
    assert not is_legal_net(True, C_MAX_NATIVE_N + 1)
    return is_legal_net(False, C_MAX_NATIVE_N + 1)

@case("gap_quality_in_one_asymmetry")
def _():
    # Present out=QUALITY_ONE clears; present in=QUALITY_ONE stores.
    assert quality_apply(True, QUALITY_ONE, True, QUALITY_ONE,
                         stored_in=5, stored_out=6) == \
        (QUALITY_ONE, None, 0, 0)
    # Absent retains; present zero clears; non-zero sets.
    assert quality_apply(False, 0, False, 0, 5, 6) == (5, 6, 5, 6)
    assert quality_apply(True, 0, True, 7, 5, 6) == (None, 7, 0, 7)
    return quality_apply(True, 9, True, 0, 5, 6) == (9, None, 9, 0)

@case("gap_delegate_full_permission_passes")
def _():
    # Full grant bypasses granular limits entirely (143-144): even a
    # non-granular flag, quality field, new line, changed limit pass.
    return check_permission_gap(full=True, flags=TF_SET_NO_RIPPLE,
                                quality=True, line=False,
                                limit=(999, 20)) == "tesSUCCESS"

@case("gap_delegate_granular_missing_each")
def _():
    assert check_permission_gap(flags=TF_SETF_AUTH) == \
        "tecNO_DELEGATE_PERMISSION"
    assert check_permission_gap(flags=TF_SET_FREEZE,
                                granular=("authorize", "unfreeze")) == \
        "tecNO_DELEGATE_PERMISSION"
    assert check_permission_gap(flags=TF_CLEAR_FREEZE,
                                granular=("authorize", "freeze")) == \
        "tecNO_DELEGATE_PERMISSION"
    return check_permission_gap(
        flags=TF_SET_FREEZE | TF_CLEAR_FREEZE,
        granular=("freeze", "unfreeze")) == "tesSUCCESS"

@case("gap_delegate_limit_issuer_rewrite_side")
def _():
    # Sender low (10<20): compare low limit, issuer rewritten to 10.
    assert check_permission_gap(account=10, issuer=20,
                                low_limit=(100, 10),
                                limit=(100, 20)) == "tesSUCCESS"
    assert check_permission_gap(account=10, issuer=20,
                                low_limit=(100, 10),
                                limit=(101, 20)) == \
        "tecNO_DELEGATE_PERMISSION"
    # Sender high (30>20): compare high limit instead.
    return check_permission_gap(account=30, issuer=20,
                                high_limit=(50, 30),
                                limit=(50, 20)) == "tesSUCCESS"

@case("gap_preclaim_missing_dst_ungated_passes")
def _():
    ungated = dict(dst_exists=False, disallow_feature=False,
                   amm_enabled=False, vault_feature=False)
    assert preclaim_gap(**ungated) == "tesSUCCESS"  # 241-247
    # Each single gate flips it to tecNO_DST in preclaim.
    for gate in ("disallow_feature", "amm_enabled", "vault_feature"):
        kw = dict(ungated); kw[gate] = True
        assert preclaim_gap(**kw) == "tecNO_DST", gate
    return True  # ungated failure surfaces in doApply (442-449)

@case("gap_disallow_existing_without_fixv1_and_feature_off")
def _():
    assert preclaim_gap(disallow=True, line_exists=True,
                        fix_v1=False) == "tecNO_PERMISSION"
    assert preclaim_gap(disallow=True, line_exists=True,
                        fix_v1=True) == "tesSUCCESS"
    return preclaim_gap(disallow=True, line_exists=False,
                        disallow_feature=False) == "tesSUCCESS"

@case("gap_amm_existing_line_and_lp_ok_pass")
def _():
    # Existing line passes even with empty pool / wrong currency.
    assert preclaim_gap(pseudo="amm", line_exists=True, amm_lp=0,
                        amm_currency_match=False) == "tesSUCCESS"
    return preclaim_gap(pseudo="amm", amm_lp=5,
                        amm_currency_match=True) == "tesSUCCESS"

@case("gap_amm_missing_object_tec_internal")
def _():
    assert preclaim_gap(pseudo="amm", amm_object=False) == "tecINTERNAL"
    # Existing line never reaches the AMM-object lookup.
    return preclaim_gap(pseudo="amm", amm_object=False,
                        line_exists=True) == "tesSUCCESS"

@case("gap_vault_loanbroker_existing_passes")
def _():
    for pseudo in ("vault", "loanbroker"):
        assert preclaim_gap(pseudo=pseudo, line_exists=True) == "tesSUCCESS"
        assert preclaim_gap(pseudo=pseudo, line_exists=False) == \
            "tecNO_PERMISSION"
    return True

@case("gap_deepfreeze_clear_while_deep_and_clear_both")
def _():
    both = LSF_HIGH_FREEZE | LSF_HIGH_DEEP_FREEZE
    # Clearing plain freeze alone leaves deep-without-freeze.
    assert preclaim_gap(flags=TF_CLEAR_FREEZE,
                        line_flags=both) == "tecNO_PERMISSION"
    # Clearing both together is a valid end state.
    assert preclaim_gap(flags=TF_CLEAR_FREEZE | TF_CLEAR_DEEP_FREEZE,
                        line_flags=both) == "tesSUCCESS"
    # Deep-freezing an already frozen line passes.
    return preclaim_gap(flags=TF_SET_DEEP_FREEZE,
                        line_flags=LSF_HIGH_FREEZE) == "tesSUCCESS"

@case("gap_nofreeze_deep_and_compute_noop")
def _():
    assert preclaim_gap(flags=TF_SET_DEEP_FREEZE,
                        nofreeze=True) == "tecNO_PERMISSION"
    # Apply-time computeFreezeFlags: set+clear together is a no-op,
    # and NoFreeze blocks setting but not clearing (34-64).
    start = LSF_LOW_FREEZE | LSF_LOW_DEEP_FREEZE
    assert compute_freeze_flags(start, False, False, True, True,
                                True, True) == start
    assert compute_freeze_flags(0, False, True, True, False,
                                True, False) == 0
    return compute_freeze_flags(start, False, True, False, True,
                                False, True) == 0

@case("gap_apply_legacy_self_line_deleted")
def _():
    # SetTrust.cpp:431-440: fix off + self -> trustDelete result is
    # returned directly, before destination/reserve handling.
    def apply_self(fix_on, self_line):
        if not fix_on and self_line:
            return "trustDelete"
        return "continue"
    assert apply_self(False, True) == "trustDelete"
    return apply_self(True, True) == "continue"

@case("gap_apply_stored_limit_issuer_rewritten")
def _():
    # 451-452 + 483-489: stored sender-side limit issuer is the
    # sender, peer side untouched, whichever side the sender is.
    low = existing_gap(high=False, new_limit=333)
    high = existing_gap(high=True, new_limit=333)
    assert (low["sfLowLimit"], low["sfHighLimit"]) == (333, 222)
    return (high["sfLowLimit"], high["sfHighLimit"]) == (111, 333)

@case("gap_reserve_formula_not_load_scaled")
def _():
    assert account_reserve(3) == 10 + 3 * 2
    assert reserve_create(2) == account_reserve(3)
    assert reserve_create(5, load_factor=1) == \
        reserve_create(5, load_factor=100)
    return reserve_create(1) == 0

@case("gap_redundant_despite_flags_quality_one")
def _():
    # Freeze/no-ripple flags do not rescue a default creation.
    d = create_derivation(TF_SET_FREEZE | TF_SET_NO_RIPPLE, limit=0)
    assert d["redundant"]
    # Quality-out QUALITY_ONE normalizes away: still redundant.
    assert create_derivation(0, limit=0, present_out=True,
                             quality_out=QUALITY_ONE)["redundant"]
    # Quality-in QUALITY_ONE is not normalized: not redundant.
    assert not create_derivation(0, limit=0, present_in=True,
                                 quality_in=QUALITY_ONE)["redundant"]
    # Auth or a non-zero limit each rescue it.
    assert not create_derivation(TF_SETF_AUTH, limit=0)["redundant"]
    return not create_derivation(0, limit=1)["redundant"]

@case("gap_create_flag_derivation_set_and_clear")
def _():
    d = create_derivation(TF_SET_NO_RIPPLE | TF_CLEAR_NO_RIPPLE |
                          TF_SET_FREEZE | TF_CLEAR_FREEZE |
                          TF_SET_DEEP_FREEZE | TF_CLEAR_DEEP_FREEZE)
    assert d["no_ripple"] is False and d["freeze"] is False
    # Deep freeze is passed as the raw set bit (740). With the
    # amendment on, preclaim rejects set+clear first (325-331);
    # with it off, preflight rejects both bits (84-92).
    return d["deep_freeze"] is True

@case("gap_trustcreate_dir_full_and_no_target")
def _():
    assert trust_create_gap(low_dir_ok=False)["stage"] == "low_dir"
    assert trust_create_gap(high_dir_ok=False)["result"] == "tecDIR_FULL"
    return trust_create_gap(peer_exists=False)["result"] == "tecNO_TARGET"

@case("gap_trustcreate_nodes_peer_quality_balance")
def _():
    low = trust_create_gap(src_high=False, balance=40, limit=100,
                           quality_in=5, quality_out=0,
                           peer_default_ripple=False)
    assert low["sfLowNode"] == 7 and low["sfHighNode"] == 8
    assert (low["sfLowLimit"], low["sfHighLimit"]) == (100, 0)
    assert low["sfLowQualityIn"] == 5 and low["sfLowQualityOut"] is None
    assert low["sfBalance"] == 40
    assert low["flags"] & LSF_HIGH_NO_RIPPLE  # peer side default
    assert low["creator_owner_delta"] == 1 and low["peer_owner_delta"] == 0
    high = trust_create_gap(src_high=True, balance=40, limit=100,
                            peer_default_ripple=True)
    assert high["sfBalance"] == -40 and high["sfHighLimit"] == 100
    return not high["flags"] & LSF_LOW_NO_RIPPLE

@case("gap_existing_balance_sign_limit_quality")
def _():
    d = existing_gap(high=True, low_balance=40)
    assert d["sfBalance"] == 40 and d["high_balance"] == -40
    # Quality retain/set/clear per sender side (495-571).
    assert quality_apply(False, 0, True, 0, 5, 6) == (5, None, 5, 0)
    return quality_apply(True, 9, False, 0, 5, 6) == (9, 6, 9, 6)

@case("gap_existing_noripple_set_clear_both_zero")
def _():
    # Zero sender balance may set no-ripple (578: >= zero).
    d = existing_gap(high=False, low_balance=0, flags=TF_SET_NO_RIPPLE)
    assert d["flags"] & LSF_LOW_NO_RIPPLE and d["result"] == "tesSUCCESS"
    # Clear-only clears; set+clear together changes nothing.
    start = LSF_LOW_NO_RIPPLE
    assert not existing_gap(high=False, flags=TF_CLEAR_NO_RIPPLE,
                            line_flags=start)["flags"] & LSF_LOW_NO_RIPPLE
    both = existing_gap(high=False, low_balance=-1,
                        flags=TF_SET_NO_RIPPLE | TF_CLEAR_NO_RIPPLE,
                        line_flags=start)
    return both["flags"] & LSF_LOW_NO_RIPPLE and \
        both["result"] == "tesSUCCESS"

@case("gap_existing_freeze_auth_apply")
def _():
    d = existing_gap(high=True, flags=TF_SET_FREEZE | TF_SETF_AUTH)
    assert d["flags"] & LSF_HIGH_FREEZE and d["flags"] & LSF_HIGH_AUTH
    # NoFreeze blocks setting freeze at apply; clearing still works.
    blocked = existing_gap(high=True, flags=TF_SET_FREEZE, nofreeze=True)
    assert not blocked["flags"] & LSF_HIGH_FREEZE
    cleared = existing_gap(high=True, flags=TF_CLEAR_FREEZE,
                           line_flags=LSF_HIGH_FREEZE, nofreeze=True)
    return not cleared["flags"] & LSF_HIGH_FREEZE

@case("gap_reserve_triggers_auth_deep_alone")
def _():
    base = dict(no_ripple=True, default_ripple=False)
    assert not reserve_set(**base)
    for kw in (dict(quality_in=1), dict(quality_out=1),
               dict(freeze=True), dict(limit=1), dict(balance=1)):
        assert reserve_set(**{**base, **kw}), kw
    # No-ripple mismatch in either direction triggers (611-620).
    assert reserve_set(no_ripple=False, default_ripple=False)
    assert reserve_set(no_ripple=True, default_ripple=True)
    # Auth and deep-freeze alone do not appear in the predicate.
    return not reserve_set(auth=True, deep_freeze=True, **base)

@case("gap_owner_both_sides_and_sender_increase")
def _():
    assert owner_transitions(True, False, True, False, True) == (1, 1, True)
    assert owner_transitions(False, True, False, True, False) == \
        (-1, -1, False)
    # Peer-side increase alone does not set the sender reserve gate.
    assert owner_transitions(True, False, False, False, True) == \
        (1, 0, False)
    return owner_transitions(True, True, True, True, True) == (0, 0, False)

@case("gap_bad_currency_delete_and_dir_failure")
def _():
    # Bad currency deletes even when a side is non-default (672).
    assert delete_decision(True, True, bad_currency=True) == "trustDelete"
    assert delete_decision(True, False) == "keep"
    assert delete_decision(False, False) == "trustDelete"
    assert delete_decision(False, False, low_remove_ok=False) == \
        "tefBAD_LEDGER"
    return delete_decision(False, False, high_remove_ok=False) == \
        "tefBAD_LEDGER"

@case("gap_result_codes_and_amendment_defaults")
def _():
    assert TEC_VALUES["tecNO_PERMISSION"] == 139
    assert TEC_VALUES["tecNO_DELEGATE_PERMISSION"] == 198
    assert TER_CLASSES["temDISABLED"] == "tem"
    assert TER_CLASSES["terNO_ACCOUNT"] == "ter"
    # Declaration defaults are not enablement on any network.
    assert FEATURES["featureSingleAssetVault"] == ("yes", "DefaultNo")
    assert FEATURES["featureDeepFreeze"] == ("yes", "DefaultYes")
    # ammEnabled needs both amendments (AMMCore.cpp:128-132).
    def amm_enabled(enabled):
        return "featureAMM" in enabled and "fixUniversalNumber" in enabled
    assert not amm_enabled({"featureAMM"})
    return amm_enabled({"featureAMM", "fixUniversalNumber"})


def main():
    results = []
    for name, fn in CASES:
        try:
            ok = bool(fn()); detail = "ok" if ok else "assertion false"
        except Exception as exc:
            ok, detail = False, f"{type(exc).__name__}: {exc}"
        results.append({"case": name, "pass": ok, "detail": detail})
    payload = {"pin": PIN, "cases": results,
               "passed": sum(r["pass"] for r in results),
               "total": len(results),
               "overall_pass": all(r["pass"] for r in results)}
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    payload["digest"] = hashlib.sha256(canonical.encode()).hexdigest()
    print(json.dumps(payload, indent=2, sort_keys=True))
    print(f"HARNESS {'PASS' if payload['overall_pass'] else 'FAIL'}: "
          f"{payload['passed']}/{payload['total']} cases passed",
          file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
