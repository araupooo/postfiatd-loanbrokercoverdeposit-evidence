# LoanBrokerCoverDeposit — claim index

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`.
One row per harness case in `harness/model.py` (synthetic branch model; does not execute postfiatd).

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| format type76 delegatable nopriv | transactions.macro:983-986; `format_type76_delegatable_nopriv` | `76/delegatable/noPriv` | verified |
| format required fields mpt amount | transactions.macro:987-989; `format_required_fields_mpt_amount` | `sfLoanBrokerID:REQUIRED,sfAmount:REQUIRED+MPTSupported` | verified |
| gate lending protocol off | transactions.macro:985; Transactor.h:419-420; `gate_lending_protocol_off` | `temDISABLED` | verified |
| gate single asset vault off | LendingHelpers.cpp:10-11; Transactor.h:422-423; `gate_single_asset_vault_off` | `temDISABLED` | verified |
| gate mptokens v1 off | VaultCreate.cpp:42-43 via LendingHelpers.cpp:11; `gate_mptokens_v1_off` | `temDISABLED` | verified |
| gate domain present permissioned domains off | VaultCreate.cpp:45-47; `gate_domain_present_permissioned_domains_off` | `temDISABLED` | verified |
| gate domain absent permissioned domains off passes | VaultCreate.cpp:45-49; `gate_domain_absent_permissioned_domains_off_passes` | `tesSUCCESS` | verified |
| gate domain present permissioned domains on passes | VaultCreate.cpp:45-49; `gate_domain_present_permissioned_domains_on_passes` | `tesSUCCESS` | verified |
| gate all dependencies on passes | LoanBrokerCoverDeposit.cpp:10-13; `gate_all_dependencies_on_passes` | `tesSUCCESS` | verified |
| gate checked before flags | Transactor.h:419-426; `gate_checked_before_flags` | `temDISABLED` | verified |
| flags universal only pass | TxFlags.h:60-63; Transactor.h:297-299; `flags_universal_only_pass` | `tesSUCCESS` | verified |
| flags no flags pass | Transactor.cpp:87-95; `flags_no_flags_pass` | `tesSUCCESS` | verified |
| flags nonuniversal rejected | Transactor.cpp:87-93; `flags_nonuniversal_rejected` | `temINVALID_FLAG` | verified |
| flags checked before preflight | Transactor.h:425-429; `flags_checked_before_preflight` | `temINVALID_FLAG` | verified |
| preflight zero broker id | LoanBrokerCoverDeposit.cpp:18-19; `preflight_zero_broker_id` | `temINVALID` | verified |
| preflight zero amount | LoanBrokerCoverDeposit.cpp:21-23; `preflight_zero_amount` | `temBAD_AMOUNT` | verified |
| preflight negative amount | LoanBrokerCoverDeposit.cpp:21-23; `preflight_negative_amount` | `temBAD_AMOUNT` | verified |
| preflight native over legal net max | LoanBrokerCoverDeposit.cpp:25-26; STAmount.h:76,632-636; `preflight_native_over_legal_net_max` | `temBAD_AMOUNT` | verified |
| preflight native at legal net max passes | STAmount.h:635 (mantissa <= cMaxNativeN); `preflight_native_at_legal_net_max_passes` | `tesSUCCESS` | verified |
| preflight nonnative always legal net | STAmount.h:635 (!value.native()); `preflight_nonnative_always_legal_net` | `tesSUCCESS` | verified |
| preflight zero broker before bad amount | LoanBrokerCoverDeposit.cpp:18-23 (order); `preflight_zero_broker_before_bad_amount` | `temINVALID` | verified |
| preflight smallest positive amount passes | LoanBrokerCoverDeposit.cpp:22,28; `preflight_smallest_positive_amount_passes` | `tesSUCCESS` | verified |
| preclaim broker missing | LoanBrokerCoverDeposit.cpp:40-45; `preclaim_broker_missing` | `tecNO_ENTRY` | verified |
| preclaim account not owner | LoanBrokerCoverDeposit.cpp:46-50; `preclaim_account_not_owner` | `tecNO_PERMISSION` | verified |
| preclaim vault missing | LoanBrokerCoverDeposit.cpp:51-58; `preclaim_vault_missing` | `tefBAD_LEDGER` | verified |
| preclaim wrong asset | LoanBrokerCoverDeposit.cpp:60-62; `preclaim_wrong_asset` | `tecWRONG_ASSET` | verified |
| preclaim can transfer passthrough no ripple | LoanBrokerCoverDeposit.cpp:66-68; View.cpp:3407-3408; `preclaim_can_transfer_passthrough_no_ripple` | `terNO_RIPPLE` | verified |
| preclaim can transfer passthrough no auth | LoanBrokerCoverDeposit.cpp:66-68; View.cpp:3369-3372; `preclaim_can_transfer_passthrough_no_auth` | `tecNO_AUTH` | verified |
| preclaim frozen passthrough iou | LoanBrokerCoverDeposit.cpp:69-71; View.h:181-185; `preclaim_frozen_passthrough_iou` | `tecFROZEN` | verified |
| preclaim frozen passthrough mpt locked | LoanBrokerCoverDeposit.cpp:69-71; View.h:187-194; `preclaim_frozen_passthrough_mpt_locked` | `tecLOCKED` | verified |
| preclaim deep frozen pseudo passthrough | LoanBrokerCoverDeposit.cpp:72-74; View.h:290-298; `preclaim_deep_frozen_pseudo_passthrough` | `tecFROZEN` | verified |
| preclaim require auth strong passthrough | LoanBrokerCoverDeposit.cpp:75-78; View.cpp:3140-3142; `preclaim_require_auth_strong_passthrough` | `tecNO_LINE` | verified |
| preclaim insufficient holds below amount | LoanBrokerCoverDeposit.cpp:80-88; `preclaim_insufficient_holds_below_amount` | `tecINSUFFICIENT_FUNDS` | verified |
| preclaim holds equal amount passes | LoanBrokerCoverDeposit.cpp:87 (< amount); `preclaim_holds_equal_amount_passes` | `tesSUCCESS` | verified |
| preclaim holds above amount passes | LoanBrokerCoverDeposit.cpp:80-90; `preclaim_holds_above_amount_passes` | `tesSUCCESS` | verified |
| preclaim order broker missing before owner | LoanBrokerCoverDeposit.cpp:41-50 (order); `preclaim_order_broker_missing_before_owner` | `tecNO_ENTRY` | verified |
| preclaim order owner before vault missing | LoanBrokerCoverDeposit.cpp:46-58 (order); `preclaim_order_owner_before_vault_missing` | `tecNO_PERMISSION` | verified |
| preclaim order vault before wrong asset | LoanBrokerCoverDeposit.cpp:51-62 (order); `preclaim_order_vault_before_wrong_asset` | `tefBAD_LEDGER` | verified |
| preclaim order wrong asset before can transfer | LoanBrokerCoverDeposit.cpp:60-68 (order); `preclaim_order_wrong_asset_before_can_transfer` | `tecWRONG_ASSET` | verified |
| preclaim order can transfer before frozen | LoanBrokerCoverDeposit.cpp:66-71 (order); `preclaim_order_can_transfer_before_frozen` | `terNO_RIPPLE` | verified |
| preclaim order frozen before deep frozen | LoanBrokerCoverDeposit.cpp:69-74 (order); `preclaim_order_frozen_before_deep_frozen` | `tecFROZEN` | verified |
| preclaim order deep frozen before auth | LoanBrokerCoverDeposit.cpp:72-78 (order); `preclaim_order_deep_frozen_before_auth` | `tecLOCKED` | verified |
| preclaim order auth before insufficient | LoanBrokerCoverDeposit.cpp:75-88 (order); `preclaim_order_auth_before_insufficient` | `tecNO_LINE` | verified |
| preclaim all clear success | LoanBrokerCoverDeposit.cpp:90; `preclaim_all_clear_success` | `tesSUCCESS` | verified |
| apply broker missing internal no effects | LoanBrokerCoverDeposit.cpp:101-103; `apply_broker_missing_internal_no_effects` | `tecINTERNAL|` | verified |
| apply vault missing internal no effects | LoanBrokerCoverDeposit.cpp:105-107; `apply_vault_missing_internal_no_effects` | `tecINTERNAL|` | verified |
| apply account send passthrough no cover increase | LoanBrokerCoverDeposit.cpp:114-124 (order); `apply_account_send_passthrough_no_cover_increase` | `tecINSUFFICIENT_FUNDS|account_send:account->broker_pseudo:waive_transfer_fee` | verified |
| apply success effect order | LoanBrokerCoverDeposit.cpp:114-129; `apply_success_effect_order` | `tesSUCCESS|account_send:account->broker_pseudo:waive_transfer_fee,cover_available+=amount,update_broker,associate_asset:broker:vault_asset` | verified |
| apply never touches debt or vault totals | LoanBrokerCoverDeposit.cpp:94-130 (negative space); `apply_never_touches_debt_or_vault_totals` | `no debt/vault-total effect` | verified |
| no cover maximum check in preclaim | LoanBrokerCoverDeposit.cpp:32-91 (negative space); `no_cover_maximum_check_in_preclaim` | `tesSUCCESS` | verified |
