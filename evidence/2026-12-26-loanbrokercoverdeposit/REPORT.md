# LoanBrokerCoverDeposit — source evidence report

Pinned upstream commit: `0085a1ff885d6a446369cf73a4430f75af22be55`. All line citations below were taken with `grep
-n` / direct reading of a local checkout at that commit. Paths are relative to the upstream tree.

Labels: [FAKTA] = directly read from pinned source, with citation. [ANALISIS] = modelled inference from that
source. [ESTIMASI] = numeric example in modelled units, not a measured ledger value.

The accompanying harness (`harness/model.py`) is synthetic. It does not execute postfiatd, does not open a ledger,
and no ledger state was observed. It mirrors branch order only; helper results are pass-through inputs.

## A1. Format, feature gates, flags

- [FAKTA] The macro comment describes the transaction as depositing First Loss Capital into a Loan Broker
  (`include/xrpl/protocol/detail/transactions.macro:979`).
- [FAKTA] The transaction type is `ttLOAN_BROKER_COVER_DEPOSIT`, numeric type 76, handled by class
  `LoanBrokerCoverDeposit` (`transactions.macro:983`).
- [FAKTA] It is `Delegation::delegatable`, gated on `featureLendingProtocol`, and carries the `noPriv` privilege
  marker (`transactions.macro:984-986`).
- [FAKTA] Exactly two transaction-specific fields are declared: `sfLoanBrokerID` (required) and `sfAmount`
  (required, MPT-supported) (`transactions.macro:987-989`). There is no destination field and no optional
  transaction-specific field in the macro entry.
- [FAKTA] The class derives from `Transactor`, uses the `Normal` consequences factory, and declares
  `checkExtraFeatures`, `preflight`, `preclaim`, and `doApply`
  (`src/xrpld/app/tx/detail/LoanBrokerCoverDeposit.h:8-27`).
- [FAKTA] No `getFlagsMask` override is declared in the header or defined in the source file (`.h:8-27`;
  `.cpp:1-134` contains only the four functions above). The base class therefore supplies `tfUniversalMask`
  (`src/xrpld/app/tx/detail/Transactor.h:297-299`).
- [FAKTA] `tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn` (`0x80000000 | 0x40000000`); the mask is its
  complement (`include/xrpl/protocol/TxFlags.h:60-63`). Any other flag bit is rejected with `temINVALID_FLAG` by
  the generic preflight path (`src/xrpld/app/tx/detail/Transactor.cpp:87-93`).
- [FAKTA] Gate order in `invokePreflight`: first the macro feature (`featureLendingProtocol`) must be enabled, then
  `checkExtraFeatures` must return true; either failure returns `temDISABLED`. Only then do flag checking
  (`preflight1`) and the transactor's own `preflight` run (`Transactor.h:419-429`).
- [FAKTA] `checkExtraFeatures` delegates to `checkLendingProtocolDependencies`
  (`src/xrpld/app/tx/detail/LoanBrokerCoverDeposit.cpp:10-13`).
- [FAKTA] That helper requires `featureSingleAssetVault` AND `VaultCreate::checkExtraFeatures`
  (`src/xrpld/app/misc/detail/LendingHelpers.cpp:8-12`).
- [FAKTA] `VaultCreate::checkExtraFeatures` requires `featureMPTokensV1`, and additionally requires
  `featurePermissionedDomains` if `sfDomainID` is present on the transaction
  (`src/xrpld/app/tx/detail/VaultCreate.cpp:40-50`).
- [ANALISIS] The effective gate set is therefore four-deep: LendingProtocol (macro), SingleAssetVault, MPTokensV1,
  and conditionally PermissionedDomains. The conditional arm can only fire if a DomainID field is present on a
  transaction whose macro entry does not declare one; the harness models both signs of that input without claiming
  such a transaction is constructible on-ledger.
- [FAKTA] Amendment declarations: `LendingProtocol` and `SingleAssetVault` and `MPTokensV1` are `Supported::yes`,
  `VoteBehavior::DefaultNo` (`include/xrpl/protocol/detail/features.macro:36,52,64`); `PermissionedDomains` is
  `Supported::yes`, `DefaultNo` (line 59).
- [FAKTA] The LoanBroker ledger entry (`ltLOAN_BROKER`, `0x0088`) carries required `sfVaultID`, `sfAccount` (the
  pseudo-account), and `sfOwner`, plus defaulted `sfDebtTotal`, `sfDebtMaximum`, `sfCoverAvailable`,
  `sfCoverRateMinimum`, and `sfCoverRateLiquidation` (`include/xrpl/protocol/detail/ledger_entries.macro:535-553`).
- [FAKTA] The Vault entry (`ltVAULT`, `0x0084`) carries required `sfOwner`, `sfAccount`, `sfAsset`, `sfShareMPTID`,
  and `sfWithdrawalPolicy` (`ledger_entries.macro:494-512`). This transactor reads only `sfAsset` from it (see
  A3/A4).

## A2. Preflight

Source: `LoanBrokerCoverDeposit.cpp:15-29`. Checks run in this order:

1. [FAKTA] If `sfLoanBrokerID` equals zero, return `temINVALID` (lines 18-19). This is checked before the amount,
so a zero broker ID with a bad amount still yields `temINVALID`. 2. [FAKTA] If `sfAmount <= 0`, return
`temBAD_AMOUNT` (lines 21-23). Zero and negative amounts take the same branch; the smallest positive amount passes
this check. 3. [FAKTA] If `!isLegalNet(sfAmount)`, return `temBAD_AMOUNT` (lines 25-26). `isLegalNet` is true for
every non-native amount, and for native amounts only when the mantissa does not exceed `cMaxNativeN =
100'000'000'000'000'000` (`include/xrpl/protocol/STAmount.h:76,632-636`). The boundary is inclusive: mantissa
exactly equal to the maximum passes. 4. [FAKTA] Otherwise return `tesSUCCESS` (line 28).

- [ANALISIS] Preflight performs no ledger reads: broker existence, ownership, and balances are all deferred to
  preclaim. A preflight pass therefore says nothing about whether the broker exists.
- [FAKTA] `temINVALID` and `temBAD_AMOUNT` are malformed-class (tem) codes, declared in the negative range starting
  at `temMALFORMED = -299` (`include/xrpl/protocol/TER.h:87-114`).

## A3. Preclaim

Source: `LoanBrokerCoverDeposit.cpp:31-91`. The account, broker ID, and amount are read from the transaction first
(lines 36-38). Then, in exact source order:

1. [FAKTA] Read the LoanBroker by `keylet::loanbroker(brokerID)`; if it does not exist, log a warning and return
`tecNO_ENTRY` (lines 40-45). 2. [FAKTA] If the transaction account is not the broker's `sfOwner`, return
`tecNO_PERMISSION` (lines 46-50). Only the owner may deposit cover; there is no third-party depositor path. 3.
[FAKTA] Read the Vault via the broker's `sfVaultID`; if missing, log fatal and return `tefBAD_LEDGER` (lines
51-58). The branch is wrapped in coverage-exclusion markers, i.e. treated as unreachable in a consistent ledger. 4.
[FAKTA] If the amount's asset differs from the vault's `sfAsset`, return `tecWRONG_ASSET` (lines 60-62). The
deposit asset is pinned to the vault asset, not chosen freely by the depositor. 5. [FAKTA] `canTransfer(view,
vaultAsset, account, pseudoAccountID)` where the pseudo-account is the broker's `sfAccount`; any non-success result
is returned unchanged (lines 64-68). Examples from the helper: `terNO_RIPPLE` when rippling is disabled on both
trust lines (`src/libxrpl/ledger/View.cpp:3407-3408`), `tecNO_AUTH` for a non-transferable MPT between non-issuers
(lines 3369-3372), `tecOBJECT_NOT_FOUND` if the MPT issuance is missing (line 3367). 6. [FAKTA] `checkFrozen(view,
account, vaultAsset)` on the depositor; non-success returned unchanged (lines 69-71). The helper yields `tecFROZEN`
for IOU assets and `tecLOCKED` for MPT assets (`include/xrpl/ledger/View.h:181-202`). 7. [FAKTA]
`checkDeepFrozen(view, pseudoAccountID, vaultAsset)` on the receiving pseudo-account; non-success returned
unchanged (lines 72-74; helper at `View.h:290-321`, same tecFROZEN/tecLOCKED split). 8. [FAKTA] `requireAuth(view,
vaultAsset, account, AuthType::StrongAuth)` on the depositor; non-success returned unchanged (lines 75-78). Under
StrongAuth a missing trust line yields `tecNO_LINE` (`View.cpp:3140-3142`); an unauthorized line under
`lsfRequireAuth` yields `tecNO_AUTH` (lines 3146-3154). 9. [FAKTA] Balance check: `accountHolds` with
`fhZERO_IF_FROZEN`, `ahZERO_IF_UNAUTHORIZED`, and `shFULL_BALANCE`; if the result is strictly less than the amount,
return `tecINSUFFICIENT_FUNDS` (lines 80-88). Holding exactly the amount passes (strict `<`).
10. [FAKTA] Otherwise return `tesSUCCESS` (line 90).

- [ANALISIS] Ordering consequences, all modelled as harness cases: a missing broker masks a non-owner account; a
  non-owner masks a missing vault; a missing vault masks a wrong asset; a wrong asset masks every
  transferability/freeze/auth failure; `canTransfer` masks frozen, frozen masks deep-frozen, deep-frozen masks
  auth, and auth masks insufficient funds. The balance check is last, so an underfunded but frozen or unauthorized
  depositor reports the freeze/auth code, not insufficient funds.
- [ANALISIS] There is no cover maximum, cover-rate, or debt check in preclaim: nothing compares the deposit against
  `sfDebtMaximum`, `sfCoverRateMinimum`, or any ceiling on `sfCoverAvailable`. A very large deposit passes preclaim
  provided the owner holds the funds (harness case `no_cover_maximum_check_in_preclaim`).
- [ESTIMASI] Numeric example in modelled units: holds 99 against amount 100 returns `tecINSUFFICIENT_FUNDS`; holds
  100 or 101 passes the balance branch. These are branch illustrations, not ledger observations.

## A4. Apply — guard branches

Source: `LoanBrokerCoverDeposit.cpp:93-130`.

- [FAKTA] `doApply` re-reads `sfLoanBrokerID` and `sfAmount` from the transaction (lines 96-99), then peeks the
  LoanBroker entry; if it is absent, return `tecINTERNAL` (lines 101-103, coverage-excluded).
- [FAKTA] It then reads the Vault via the broker's `sfVaultID`; if absent, return `tecINTERNAL` (lines 105-107,
  coverage-excluded). Note the asymmetry with preclaim: the same missing-vault condition is `tefBAD_LEDGER` in
  preclaim but `tecINTERNAL` in apply, and a missing broker is `tecNO_ENTRY` in preclaim but `tecINTERNAL` here.
- [ANALISIS] Both apply guards are defensive re-checks of state preclaim already validated; in a consistent
  single-threaded apply they should not fire. The harness models them as reachable inputs purely to pin the result
  codes and the absence of effects.

## A5. Apply — effects and their order

- [FAKTA] The vault asset and the broker pseudo-account ID (`sfAccount`) are read before any mutation (lines
  109-111).
- [FAKTA] First effect: `accountSend(view, account_, brokerPseudoID, amount, j_, WaiveTransferFee::Yes)` moves the
  amount from the depositor to the broker pseudo-account with the transfer fee waived; any non-success result is
  returned immediately (lines 113-121).
- [FAKTA] Second effect, only after a successful send: `broker->at(sfCoverAvailable) += amount`, then
  `view().update(broker)` (lines 123-125).
- [FAKTA] Third effect: `associateAsset(*broker, vaultAsset)` (line 127), which binds the broker's asset-typed
  fields to the vault asset (`include/xrpl/protocol/STTakesAsset.h:47-59`).
- [FAKTA] Return `tesSUCCESS` (line 129).
- [ANALISIS] Effect ordering matters for failure atomicity as modelled: if `accountSend` fails, its code propagates
  and `sfCoverAvailable` is not increased, the broker is not updated, and no asset association happens. Cover is
  credited only after the funds have actually moved to the pseudo-account.
- [ANALISIS] Negative space — what apply never does: it does not create or delete a LoanBroker or Vault, does not
  touch `sfDebtTotal`/`sfDebtMaximum`/cover-rate fields, does not change vault totals
  (`sfAssetsTotal`/`sfAssetsAvailable`), does not pay the vault owner, and does not mint or burn shares. The only
  ledger fields mutated by this transactor are account balances (via `accountSend`) and the broker's
  `sfCoverAvailable`.
- [ESTIMASI] Numeric example: cover available 250 plus a deposit of 100 yields 350 after apply, with 100 moved from
  owner to pseudo-account and no transfer fee taken. Modelled units only.

## A6. Result codes and negative cases

Codes this transactor can return directly, in pipeline order:

| Stage | Code | Condition |
|---|---|---|
| gate | `temDISABLED` | any required amendment off |
| flags | `temINVALID_FLAG` | non-universal flag bit set |
| preflight | `temINVALID` | zero `sfLoanBrokerID` |
| preflight | `temBAD_AMOUNT` | amount <= 0, or not legal-net |
| preclaim | `tecNO_ENTRY` | broker does not exist |
| preclaim | `tecNO_PERMISSION` | account is not broker owner |
| preclaim | `tefBAD_LEDGER` | vault missing for broker |
| preclaim | `tecWRONG_ASSET` | amount asset != vault asset |
| preclaim | pass-through | canTransfer/frozen/deepFrozen/auth |
| preclaim | `tecINSUFFICIENT_FUNDS` | spendable holds < amount |
| apply | `tecINTERNAL` | broker or vault vanished |
| apply | pass-through | `accountSend` failure |
| apply | `tesSUCCESS` | deposit completed |

- [FAKTA] Numeric values where declared: `tesSUCCESS = 0`, `tecNO_PERMISSION = 139`, `tecNO_ENTRY = 140`,
  `tecINTERNAL = 144`, `tecINSUFFICIENT_FUNDS = 159`, `tecWRONG_ASSET = 194`
  (`include/xrpl/protocol/TER.h:244,305-360`).
- [ANALISIS] Negative-case summary: every rejection above is a first-match return, so combined failures report only
  the earliest branch in source order. The harness pins each adjacent ordering pair in preclaim plus
  gate-before-flags and flags-before-preflight.

## A7. Limitations

- [ANALISIS] The harness is a synthetic branch model. It does not execute postfiatd, does not serialize
  transactions, does not verify signatures, fees, sequence, or invariant checks, and observes no ledger. Generic
  pipeline stages outside `invokePreflight` ordering (fee/sequence/signature handling in the base transactor) are
  out of scope except where cited.
- [ANALISIS] Helper internals (`canTransfer`, `checkFrozen`, `checkDeepFrozen`, `requireAuth`, `accountHolds`,
  `accountSend`) are modelled as pass-through result inputs. Only the example codes cited from their pinned
  definitions are claimed; their full branch structure is not modelled.
- [ANALISIS] Amount arithmetic is modelled with plain integers. STAmount precision, MPT scale, rounding, and
  asset-typed field behaviour (`associateAsset`) are represented only as branch/effect labels, not numerically.
- [ANALISIS] The conditional PermissionedDomains gate arm depends on `sfDomainID` presence, which the macro entry
  does not declare; the model treats presence as an input and makes no claim that such a transaction can be
  constructed or would survive deserialization.
- [FAKTA] Coverage-excluded branches (`tefBAD_LEDGER` in preclaim, both `tecINTERNAL` guards in apply) are marked
  unreachable by the source itself (`LoanBrokerCoverDeposit.cpp:54-58,103,107`); they are modelled to pin codes,
  not because they are expected to fire.
