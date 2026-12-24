# Claim index — TrustSet gap closure

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`, ledger `src/libxrpl/ledger/`.
SetTrust.cpp/.h and Transactor.cpp/.h are transactor-detail files
unless pathed; View.cpp is the ledger file unless pathed.
Each row is a gap case only: branches already cased in
`evidence/2026-12-24-trustset/` are not repeated here.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| No tx feature, base extra-features, invoke order (G1) | transactions.macro:305-313; SetTrust.h:29-54; Transactor.h:375-379,412-435; gap_no_tx_feature_gate_invoke_order | tesSUCCESS / temDISABLED counterfactual | verified |
| Flag mask rejects outside bit, universal is two bits (G1) | TxFlags.h:60-62,115-124; SetTrust.cpp:70-74; Transactor.cpp:87-93; gap_flag_mask_rejects_outside_bit | temINVALID_FLAG | verified |
| Field numbers, ltRIPPLE_STATE fields, optional limit read (G2) | sfields.macro:84-89,145-146,253-258; ledger_entries.macro:295-307; SetTrust.cpp:94,118-125,370; gap_field_numbers_ripple_state_optional_limit | fields / temDST_NEEDED | verified |
| Line keylet canonical min/max, side by account order (G2) | Indexes.cpp:246-273; SetTrust.cpp:333,377-378; gap_line_keylet_canonical_minmax_bhigh | keylet / bHigh | verified |
| isLegalNet native mantissa boundary (G3) | STAmount.h:76,632-636; SetTrust.cpp:96-97; gap_islegalnet_native_mantissa_boundary | legal-net predicate | verified |
| Quality-in QUALITY_ONE stored, quality-out clears (G3) | SetTrust.cpp:370-372,408-413,495-571,529-533,601-605; Quality.h:102; gap_quality_in_one_asymmetry | stored / cleared / reserve 0 | verified |
| Delegate full permission passes granular limits (G4) | SetTrust.cpp:143-144; gap_delegate_full_permission_passes | tesSUCCESS | verified |
| Granular missing permission per flag (G4) | SetTrust.cpp:166-176; gap_delegate_granular_missing_each | tecNO_DELEGATE_PERMISSION | verified |
| Granular limit issuer rewrite and side selection (G4) | SetTrust.cpp:180-188; gap_delegate_limit_issuer_rewrite_side | tesSUCCESS / tecNO_DELEGATE_PERMISSION | verified |
| Missing destination ungated passes, each gate flips (G5) | SetTrust.cpp:241-247,442-449; AMMCore.cpp:128-132; gap_preclaim_missing_dst_ungated_passes | tesSUCCESS / tecNO_DST | verified |
| Disallow-incoming existing without fix, feature off (G5) | SetTrust.cpp:251-268; gap_disallow_existing_without_fixv1_and_feature_off | tecNO_PERMISSION / tesSUCCESS | verified |
| AMM existing line and LP-token pass (G5) | SetTrust.cpp:278-297; gap_amm_existing_line_and_lp_ok_pass | tesSUCCESS | verified |
| AMM missing object (G5) | SetTrust.cpp:284-296; gap_amm_missing_object_tec_internal | tecINTERNAL | verified |
| Vault/loan-broker existing line only (G5) | SetTrust.cpp:298-305; gap_vault_loanbroker_existing_passes | tesSUCCESS / tecNO_PERMISSION | verified |
| Clear freeze while deep, clear both, deep on frozen (G6) | SetTrust.cpp:34-64,333-360; gap_deepfreeze_clear_while_deep_and_clear_both | tecNO_PERMISSION / tesSUCCESS | verified |
| NoFreeze set deep freeze, compute set+clear no-op (G6) | SetTrust.cpp:34-64,313-321,590-599; gap_nofreeze_deep_and_compute_noop | tecNO_PERMISSION / flags unchanged | verified |
| Legacy self line deleted in apply (G7) | SetTrust.cpp:427-440; gap_apply_legacy_self_line_deleted | trustDelete | verified |
| Stored limit issuer rewritten, peer side untouched (G7) | SetTrust.cpp:451-452,483-489; gap_apply_stored_limit_issuer_rewritten | limits | verified |
| Reserve formula base+increment, not load-scaled (G7) | Fees.h:43-52; SetTrust.cpp:404-406,679,709-710; gap_reserve_formula_not_load_scaled | reserve | verified |
| Redundant despite freeze/no-ripple, quality-one split (G8) | SetTrust.cpp:408-413,696-708; gap_redundant_despite_flags_quality_one | tecNO_LINE_REDUNDANT branch | verified |
| Creation flag derivation set-and-clear (G8) | SetTrust.cpp:730-746; gap_create_flag_derivation_set_and_clear | booleans | verified |
| trustCreate dir-full stages and missing peer (G8) | View.cpp:1695-1709,1722-1725; gap_trustcreate_dir_full_and_no_target | tecDIR_FULL / tecNO_TARGET | verified |
| trustCreate nodes, peer zero limit, quality, signed balance (G8) | View.cpp:1728-1776; gap_trustcreate_nodes_peer_quality_balance | fields / flags / owner +1 | verified |
| Existing balance sign, limit side, quality retain/set/clear (G9) | SetTrust.cpp:467-489,495-571; gap_existing_balance_sign_limit_quality | fields | verified |
| No-ripple set/clear/both, zero balance (G9) | SetTrust.cpp:576-588; gap_existing_noripple_set_clear_both_zero | flag / tesSUCCESS | verified |
| Existing freeze/auth apply, NoFreeze clear works (G9) | SetTrust.cpp:590-599,630-633; gap_existing_freeze_auth_apply | flags | verified |
| Reserve triggers each, auth/deep alone do not (G10) | SetTrust.cpp:607-621; gap_reserve_triggers_auth_deep_alone | predicate | verified |
| Owner count both sides, sender-only increase gate (G10) | SetTrust.cpp:635-667,679-688; gap_owner_both_sides_and_sender_increase | owner +/-1 | verified |
| Bad-currency deletion, directory failure (G10) | SetTrust.cpp:623,672-678; View.cpp:1899-1923; gap_bad_currency_delete_and_dir_failure | trustDelete / tefBAD_LEDGER | verified |
| Result-code values/classes, amendment defaults, AMM gate (G11) | TER.h:89-114,170,174,217,287-293,304-305,310,332,362,364; features.macro:52,58,83,85,90,92,95,116; AMMCore.cpp:128-132; gap_result_codes_and_amendment_defaults | codes / declarations | verified |
