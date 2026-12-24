# Claim index — TrustSet

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `src/libxrpl/ledger/`.
SetTrust.cpp is a transactor-detail file unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| Seven flags; mask excludes universal+seven (A1) | TxFlags.h:115-124; SetTrust.cpp:70-74; flags_mask_allows_trustset_flags | mask | verified |
| ttTRUST_SET=20 delegatable, fields optional (A1) | transactions.macro:305-313; tx_format_type20_delegatable | format | verified |
| Deep-freeze flag, feature off (A2) | SetTrust.cpp:84-92; preflight_deepfreeze_flag_feature_off | temINVALID_FLAG | verified |
| Deep-freeze flag, feature on (A2) | SetTrust.cpp:84-92; preflight_deepfreeze_flag_feature_on | tesSUCCESS | verified |
| Illegal-net limit amount (A2) | SetTrust.cpp:96-97; preflight_illegal_amount | temBAD_AMOUNT | verified |
| Native XRP limit (A2) | SetTrust.cpp:99-104; preflight_native_limit | temBAD_LIMIT | verified |
| XRP as IOU currency (A2) | SetTrust.cpp:106-110; preflight_bad_currency_xrp_iou | temBAD_CURRENCY | verified |
| Negative limit (A2) | SetTrust.cpp:112-116; preflight_negative_limit | temBAD_LIMIT | verified |
| Missing issuer/destination (A2) | SetTrust.cpp:119-125; preflight_no_issuer_dst_needed | temDST_NEEDED | verified |
| Zero limit passes preflight (A2) | SetTrust.cpp:94-127; preflight_valid_zero_limit | tesSUCCESS | verified |
| No delegate passes permission (A3) | SetTrust.cpp:133-135; permission_no_delegate | tesSUCCESS | verified |
| Delegate entry missing (A3) | SetTrust.cpp:137-141; permission_no_delegate_entry | tecNO_DELEGATE_PERMISSION | verified |
| Granular authorize allowed (A3) | SetTrust.cpp:166-171; permission_granular_authorize_ok | tesSUCCESS | verified |
| Non-granular flag via delegate (A3) | SetTrust.cpp:146-152; TxFlags.h:125; permission_other_flag_rejected | tecNO_DELEGATE_PERMISSION | verified |
| Quality fields via delegate (A3) | SetTrust.cpp:154-155; permission_quality_rejected | tecNO_DELEGATE_PERMISSION | verified |
| Delegate creating line (A3) | SetTrust.cpp:157-164; permission_create_line_rejected | tecNO_DELEGATE_PERMISSION | verified |
| Delegate changing limit (A3) | SetTrust.cpp:178-188; permission_limit_change_rejected | tecNO_DELEGATE_PERMISSION | verified |
| Sender account missing (A4) | SetTrust.cpp:196-200; preclaim_no_account | terNO_ACCOUNT | verified |
| SetAuth without RequireAuth (A4) | SetTrust.cpp:204-210; preclaim_setauth_without_requireauth | tefNO_AUTH_REQUIRED | verified |
| SetAuth with RequireAuth (A4) | SetTrust.cpp:204-210; preclaim_setauth_with_requireauth | tesSUCCESS | verified |
| Self line, fix enabled (A4) | SetTrust.cpp:217-221; preclaim_self_fix_on | temDST_IS_SRC | verified |
| Self line legacy, none exists (A4) | SetTrust.cpp:222-237; preclaim_self_legacy_no_line | temDST_IS_SRC | verified |
| Self line legacy, exists (cleanup) (A4) | SetTrust.cpp:229-239,427-440; preclaim_self_legacy_existing_line_cleanup | tesSUCCESS | verified |
| Destination missing, gated (A4) | SetTrust.cpp:241-247; preclaim_dst_missing_gated | tecNO_DST | verified |
| DisallowIncoming, new line (A4) | SetTrust.cpp:251-267; preclaim_disallow_incoming_new | tecNO_PERMISSION | verified |
| DisallowIncoming, existing line fixV1 (A4) | SetTrust.cpp:260-264; preclaim_disallow_incoming_existing_fixv1 | tesSUCCESS | verified |
| AMM destination empty (A4) | SetTrust.cpp:288-291; preclaim_amm_empty | tecAMM_EMPTY | verified |
| AMM destination wrong LP currency (A4) | SetTrust.cpp:292-293; preclaim_amm_wrong_currency_lp | tecNO_PERMISSION | verified |
| Vault destination, new line (A4) | SetTrust.cpp:298-304; preclaim_vault_new_line_rejected | tecNO_PERMISSION | verified |
| Other pseudo-account destination (A4) | SetTrust.cpp:306-307; preclaim_pseudo_account | tecPSEUDO_ACCOUNT | verified |
| NoFreeze sender sets freeze (A4) | SetTrust.cpp:313-321; preclaim_nofreeze_set_freeze | tecNO_PERMISSION | verified |
| Freeze+clear in one tx (A4) | SetTrust.cpp:323-331; preclaim_freeze_and_clear_same_tx | tecNO_PERMISSION | verified |
| Deep freeze without freeze (A4) | SetTrust.cpp:340-359; preclaim_deepfreeze_without_freeze | tecNO_PERMISSION | verified |
| Deep freeze with freeze (A4) | SetTrust.cpp:340-359; preclaim_deepfreeze_with_freeze_ok | tesSUCCESS | verified |
| Creation reserve, ownerCount<2 (A5) | SetTrust.cpp:404-406; apply_reserve_create_owner_lt2_zero | 0 | verified |
| Creation reserve, ownerCount>=2 (A5) | SetTrust.cpp:404-406; apply_reserve_create_owner_ge2 | accountReserve(n+1) | verified |
| QualityOut QUALITY_ONE normalized (A5) | SetTrust.cpp:412-413; Quality.h:102; apply_quality_out_one_normalized | 0 | verified |
| Destination missing at apply (A5) | SetTrust.cpp:442-449; apply_dst_missing_no_dst | tecNO_DST | verified |
| Set NoRipple negative balance fix1578 (A5) | SetTrust.cpp:576-584; apply_existing_noripple_negative_fix1578 | tecNO_PERMISSION | verified |
| Set NoRipple negative balance legacy (A5) | SetTrust.cpp:578-584; apply_existing_noripple_negative_legacy_ignored | tesSUCCESS (not set) | verified |
| Default state deletes line (A5) | SetTrust.cpp:607-623,672-678; apply_existing_default_state_deletes | trustDelete | verified |
| Reserve increase unaffordable (A5) | SetTrust.cpp:680-688; apply_existing_reserve_increase_insuf | tecINSUF_RESERVE_LINE | verified |
| New line set to defaults (A6) | SetTrust.cpp:696-708; apply_new_redundant_defaults | tecNO_LINE_REDUNDANT | verified |
| New line reserve unaffordable (A6) | SetTrust.cpp:709-718; apply_new_insuf_reserve | tecNO_LINE_INSUF_RESERVE | verified |
| Create, peer lacks DefaultRipple (A6) | View.cpp:1746-1772; apply_new_create_peer_no_default_ripple | trustCreate + peer NoRipple | verified |
| Create with auth/freeze/deep-freeze (A6) | View.cpp:1748-1763; apply_create_auth_freeze_flags | lsf flags set | verified |
