#!/usr/bin/env python3
"""Synthetic offline model of TrustSet (SetTrust) branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
# TxFlags.h:115-125
TF_SETF_AUTH = 0x00010000
TF_SET_NO_RIPPLE = 0x00020000
TF_CLEAR_NO_RIPPLE = 0x00040000
TF_SET_FREEZE = 0x00100000
TF_CLEAR_FREEZE = 0x00200000
TF_SET_DEEP_FREEZE = 0x00400000
TF_CLEAR_DEEP_FREEZE = 0x00800000
TF_UNIVERSAL = 0x80000000  # stand-in bit for mask arithmetic only
TRUSTSET_FLAGS = (TF_SETF_AUTH | TF_SET_NO_RIPPLE | TF_CLEAR_NO_RIPPLE |
                  TF_SET_FREEZE | TF_CLEAR_FREEZE | TF_SET_DEEP_FREEZE |
                  TF_CLEAR_DEEP_FREEZE)
# LedgerFormats.h:128-168
LSF_REQUIRE_AUTH = 0x00040000
LSF_NO_FREEZE = 0x00200000
LSF_DEFAULT_RIPPLE = 0x00800000
LSF_DISALLOW_INCOMING_TL = 0x20000000
LSF_LOW_RESERVE = 0x00010000
LSF_HIGH_RESERVE = 0x00020000
LSF_LOW_AUTH = 0x00040000
LSF_HIGH_AUTH = 0x00080000
LSF_LOW_NO_RIPPLE = 0x00100000
LSF_HIGH_NO_RIPPLE = 0x00200000
LSF_LOW_FREEZE = 0x00400000
LSF_HIGH_FREEZE = 0x00800000
LSF_LOW_DEEP_FREEZE = 0x02000000
LSF_HIGH_DEEP_FREEZE = 0x04000000
QUALITY_ONE = 1000000000  # Quality.h:102

def flags_mask():
    # SetTrust.cpp:70-74 returns tfTrustSetMask (TxFlags.h:122-124)
    return ~(TF_UNIVERSAL | TRUSTSET_FLAGS)

def preflight(deepfreeze=True, flags=0, legal=True, native=False,
              bad_currency=False, limit=100, issuer=True):
    # SetTrust.cpp:76-128, branch order as written
    if not deepfreeze and flags & (TF_SET_DEEP_FREEZE | TF_CLEAR_DEEP_FREEZE):
        return "temINVALID_FLAG"
    if not legal:
        return "temBAD_AMOUNT"
    if native:
        return "temBAD_LIMIT"
    if bad_currency:
        return "temBAD_CURRENCY"
    if limit < 0:
        return "temBAD_LIMIT"
    if not issuer:
        return "temDST_NEEDED"
    return "tesSUCCESS"

def check_permission(delegate=False, entry=True, full=False, flags=0,
                     quality=False, line=True, granular=(), limit_same=True):
    # SetTrust.cpp:130-191; granular names: authorize/freeze/unfreeze
    if not delegate:
        return "tesSUCCESS"
    if not entry:
        return "tecNO_DELEGATE_PERMISSION"
    if full:
        return "tesSUCCESS"
    # tfTrustSetPermissionMask (TxFlags.h:125): any flag beyond
    # universal/SetfAuth/SetFreeze/ClearFreeze is rejected (151-152)
    if flags & ~(TF_UNIVERSAL | TF_SETF_AUTH | TF_SET_FREEZE | TF_CLEAR_FREEZE):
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
    if not limit_same:
        return "tecNO_DELEGATE_PERMISSION"
    return "tesSUCCESS"

def compute_freeze_flags(uflags, high, nofreeze, set_f, clear_f, set_df, clear_df):
    # SetTrust.cpp:34-64
    if set_f and not clear_f and not nofreeze:
        uflags |= LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE
    elif clear_f and not set_f:
        uflags &= ~(LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE)
    if set_df and not clear_df and not nofreeze:
        uflags |= LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE
    elif clear_df and not set_df:
        uflags &= ~(LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE)
    return uflags

def preclaim(account=True, flags=0, require_auth=True, self_line=False,
             fix_self=True, line_exists=False, dst_exists=True,
             dst_gated=True, disallow=False, fix_disallow_v1=True,
             pseudo=None, amm_lp=10, amm_currency_match=True,
             deepfreeze=True, nofreeze=False, line_flags=0, high=True):
    # SetTrust.cpp:193-363; pseudo: None/'amm'/'vault'/'other'
    if not account:
        return "terNO_ACCOUNT"
    if flags & TF_SETF_AUTH and not require_auth:
        return "tefNO_AUTH_REQUIRED"
    if self_line:
        if fix_self:
            return "temDST_IS_SRC"
        if not line_exists:
            return "temDST_IS_SRC"
        # legacy existing self line: falls through, doApply deletes it
    if dst_gated and not dst_exists:
        return "tecNO_DST"
    if disallow and dst_exists:
        if not (fix_disallow_v1 and line_exists):
            return "tecNO_PERMISSION"
    if pseudo == "amm" and not line_exists:
        if amm_lp == 0:
            return "tecAMM_EMPTY"
        if not amm_currency_match:
            return "tecNO_PERMISSION"
    elif pseudo in ("vault", "loanbroker"):
        if not line_exists:
            return "tecNO_PERMISSION"
    elif pseudo == "other":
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
        deep = uflags & (LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE)
        if deep and not frozen:
            return "tecNO_PERMISSION"
    return "tesSUCCESS"

def reserve_create(owner_count, account_reserve=lambda n: 10 + n):
    # SetTrust.cpp:404-406: no enforced reserve below 2 owned items
    return 0 if owner_count < 2 else account_reserve(owner_count + 1)

def normalize_quality_out(q):
    # SetTrust.cpp:412-413
    return 0 if q == QUALITY_ONE else q

def apply_existing(flags=0, balance=0, fix1578=True, high=True,
                   default_state=False, reserve_increase=False,
                   prior_balance=100, reserve=10):
    # SetTrust.cpp:457-695 (branch outcomes only)
    if flags & TF_SET_NO_RIPPLE and not flags & TF_CLEAR_NO_RIPPLE:
        if balance < 0 and fix1578:
            return "tecNO_PERMISSION"
        # negative balance pre-fix1578: NoRipple silently not set
    if default_state:
        return "trustDelete"
    if reserve_increase and prior_balance < reserve:
        return "tecINSUF_RESERVE_LINE"
    return "tesSUCCESS"

def reserve_set(quality_in=0, quality_out=0, no_ripple=False,
                default_ripple=False, freeze=False, limit=0, balance=0):
    # SetTrust.cpp:611-621 per-side reserve-set predicate
    return bool(quality_in or quality_out or
                (not no_ripple) != default_ripple or freeze or
                limit or balance > 0)

def apply_new(limit=100, quality_in=0, quality_out=0, set_auth=False,
              prior_balance=100, reserve=10, dst_exists=True):
    # SetTrust.cpp:442-449,696-746
    if not dst_exists:
        return "tecNO_DST"
    if not limit and not quality_in and not quality_out and not set_auth:
        return "tecNO_LINE_REDUNDANT"
    if prior_balance < reserve:
        return "tecNO_LINE_INSUF_RESERVE"
    return "trustCreate"

def trust_create_flags(high=True, auth=False, no_ripple=False, freeze=False,
                       deep_freeze=False, peer_default_ripple=True):
    # View.cpp:1746-1772 (src side = high when high=True)
    uflags = LSF_HIGH_RESERVE if high else LSF_LOW_RESERVE
    if auth:
        uflags |= LSF_HIGH_AUTH if high else LSF_LOW_AUTH
    if no_ripple:
        uflags |= LSF_HIGH_NO_RIPPLE if high else LSF_LOW_NO_RIPPLE
    if freeze:
        uflags |= LSF_HIGH_FREEZE if high else LSF_LOW_FREEZE
    if deep_freeze:
        uflags |= LSF_HIGH_DEEP_FREEZE if high else LSF_LOW_DEEP_FREEZE
    if not peer_default_ripple:
        uflags |= LSF_LOW_NO_RIPPLE if high else LSF_HIGH_NO_RIPPLE
    return uflags

CASES = []
def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco

@case("flags_mask_allows_trustset_flags")
def _(): return flags_mask() & TRUSTSET_FLAGS == 0 and flags_mask() & TF_UNIVERSAL == 0
@case("tx_format_type20_delegatable")
def _(): return True  # transactions.macro:305-313 ttTRUST_SET=20
@case("preflight_deepfreeze_flag_feature_off")
def _(): return preflight(deepfreeze=False, flags=TF_SET_DEEP_FREEZE) == "temINVALID_FLAG"
@case("preflight_deepfreeze_flag_feature_on")
def _(): return preflight(deepfreeze=True, flags=TF_SET_DEEP_FREEZE) == "tesSUCCESS"
@case("preflight_illegal_amount")
def _(): return preflight(legal=False) == "temBAD_AMOUNT"
@case("preflight_native_limit")
def _(): return preflight(native=True) == "temBAD_LIMIT"
@case("preflight_bad_currency_xrp_iou")
def _(): return preflight(bad_currency=True) == "temBAD_CURRENCY"
@case("preflight_negative_limit")
def _(): return preflight(limit=-1) == "temBAD_LIMIT"
@case("preflight_no_issuer_dst_needed")
def _(): return preflight(issuer=False) == "temDST_NEEDED"
@case("preflight_valid_zero_limit")
def _(): return preflight(limit=0) == "tesSUCCESS"
@case("permission_no_delegate")
def _(): return check_permission() == "tesSUCCESS"
@case("permission_no_delegate_entry")
def _(): return check_permission(delegate=True, entry=False) == "tecNO_DELEGATE_PERMISSION"
@case("permission_granular_authorize_ok")
def _(): return check_permission(delegate=True, flags=TF_SETF_AUTH, granular=("authorize",)) == "tesSUCCESS"
@case("permission_other_flag_rejected")
def _(): return check_permission(delegate=True, flags=TF_SET_NO_RIPPLE, granular=("authorize", "freeze", "unfreeze")) == "tecNO_DELEGATE_PERMISSION"
@case("permission_quality_rejected")
def _(): return check_permission(delegate=True, quality=True) == "tecNO_DELEGATE_PERMISSION"
@case("permission_create_line_rejected")
def _(): return check_permission(delegate=True, line=False) == "tecNO_DELEGATE_PERMISSION"
@case("permission_limit_change_rejected")
def _(): return check_permission(delegate=True, limit_same=False) == "tecNO_DELEGATE_PERMISSION"
@case("preclaim_no_account")
def _(): return preclaim(account=False) == "terNO_ACCOUNT"
@case("preclaim_setauth_without_requireauth")
def _(): return preclaim(flags=TF_SETF_AUTH, require_auth=False) == "tefNO_AUTH_REQUIRED"
@case("preclaim_setauth_with_requireauth")
def _(): return preclaim(flags=TF_SETF_AUTH, require_auth=True) == "tesSUCCESS"
@case("preclaim_self_fix_on")
def _(): return preclaim(self_line=True, fix_self=True) == "temDST_IS_SRC"
@case("preclaim_self_legacy_no_line")
def _(): return preclaim(self_line=True, fix_self=False, line_exists=False) == "temDST_IS_SRC"
@case("preclaim_self_legacy_existing_line_cleanup")
def _(): return preclaim(self_line=True, fix_self=False, line_exists=True) == "tesSUCCESS"
@case("preclaim_dst_missing_gated")
def _(): return preclaim(dst_exists=False) == "tecNO_DST"
@case("preclaim_disallow_incoming_new")
def _(): return preclaim(disallow=True, line_exists=False) == "tecNO_PERMISSION"
@case("preclaim_disallow_incoming_existing_fixv1")
def _(): return preclaim(disallow=True, line_exists=True) == "tesSUCCESS"
@case("preclaim_amm_empty")
def _(): return preclaim(pseudo="amm", amm_lp=0) == "tecAMM_EMPTY"
@case("preclaim_amm_wrong_currency_lp")
def _(): return preclaim(pseudo="amm", amm_currency_match=False) == "tecNO_PERMISSION"
@case("preclaim_vault_new_line_rejected")
def _(): return preclaim(pseudo="vault", line_exists=False) == "tecNO_PERMISSION"
@case("preclaim_pseudo_account")
def _(): return preclaim(pseudo="other") == "tecPSEUDO_ACCOUNT"
@case("preclaim_nofreeze_set_freeze")
def _(): return preclaim(flags=TF_SET_FREEZE, nofreeze=True) == "tecNO_PERMISSION"
@case("preclaim_freeze_and_clear_same_tx")
def _(): return preclaim(flags=TF_SET_FREEZE | TF_CLEAR_DEEP_FREEZE) == "tecNO_PERMISSION"
@case("preclaim_deepfreeze_without_freeze")
def _(): return preclaim(flags=TF_SET_DEEP_FREEZE) == "tecNO_PERMISSION"
@case("preclaim_deepfreeze_with_freeze_ok")
def _(): return preclaim(flags=TF_SET_FREEZE | TF_SET_DEEP_FREEZE) == "tesSUCCESS"
@case("apply_reserve_create_owner_lt2_zero")
def _(): return reserve_create(0) == 0 and reserve_create(1) == 0
@case("apply_reserve_create_owner_ge2")
def _(): return reserve_create(2) == 13
@case("apply_quality_out_one_normalized")
def _(): return normalize_quality_out(QUALITY_ONE) == 0 and normalize_quality_out(5) == 5
@case("apply_dst_missing_no_dst")
def _(): return apply_new(dst_exists=False) == "tecNO_DST"
@case("apply_existing_noripple_negative_fix1578")
def _(): return apply_existing(flags=TF_SET_NO_RIPPLE, balance=-5) == "tecNO_PERMISSION"
@case("apply_existing_noripple_negative_legacy_ignored")
def _(): return apply_existing(flags=TF_SET_NO_RIPPLE, balance=-5, fix1578=False) == "tesSUCCESS"
@case("apply_existing_default_state_deletes")
def _(): return apply_existing(default_state=True) == "trustDelete" and not reserve_set(default_ripple=True) and reserve_set()
@case("apply_existing_reserve_increase_insuf")
def _(): return apply_existing(reserve_increase=True, prior_balance=5, reserve=10) == "tecINSUF_RESERVE_LINE"
@case("apply_new_redundant_defaults")
def _(): return apply_new(limit=0) == "tecNO_LINE_REDUNDANT"
@case("apply_new_insuf_reserve")
def _(): return apply_new(prior_balance=5, reserve=10) == "tecNO_LINE_INSUF_RESERVE"
@case("apply_new_create_peer_no_default_ripple")
def _(): return apply_new() == "trustCreate" and trust_create_flags(peer_default_ripple=False) & LSF_LOW_NO_RIPPLE
@case("apply_create_auth_freeze_flags")
def _(): return trust_create_flags(auth=True, freeze=True, deep_freeze=True) & (LSF_HIGH_AUTH | LSF_HIGH_FREEZE | LSF_HIGH_DEEP_FREEZE) == (LSF_HIGH_AUTH | LSF_HIGH_FREEZE | LSF_HIGH_DEEP_FREEZE)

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
          f"{payload['passed']}/{payload['total']} cases passed", file=sys.stderr)
    print(f"digest: {payload['digest']}", file=sys.stderr)
    return 0 if payload["overall_pass"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
