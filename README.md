# LoanBrokerCoverDeposit — evidence pack

Source-level evidence for the `LoanBrokerCoverDeposit` transaction
(type 76) at pinned upstream commit
`0085a1ff885d6a446369cf73a4430f75af22be55`: the four-deep feature gate
(LendingProtocol, SingleAssetVault, MPTokensV1, and conditionally
PermissionedDomains), the universal-flags-only mask, preflight checks
(zero broker ID, non-positive amount, legal-net amount), preclaim
checks in source order (broker existence, owner-only deposit, vault
presence, vault-asset match, transferability, frozen and deep-frozen
state, strong authorization, spendable balance), and the apply effects
in order (fee-waived transfer to the broker pseudo-account, then
`sfCoverAvailable` increase, broker update, and asset association),
including negative cases, check ordering, and pass-through result
codes. A synthetic, standard-library-only Python harness models the
branch structure; it does not execute upstream code and observes no
ledger.

Evidence lives in `evidence/2026-12-26-loanbrokercoverdeposit/`:
`REPORT.md` (cited analysis), `INDEX.md` (claim-to-case mapping),
`harness/model.py`, `logs/harness.json` and `logs/harness.log`
(unedited harness output), `scripts/verify-upstream-pin.sh`
(fresh-fetch anchor check at the pin), `clean-clone-transcript.txt`,
and `MANIFEST.sha256` covering seven evidence files.

CI (`.github/workflows/ci.yml`, workflow name `evidence`) runs on push
and manual dispatch: it reruns the harness and asserts overall pass
with the passed/total count and full digest printed, runs the
upstream pin script, verifies the manifest with `sha256sum -c`,
checks that a one-byte tamper of `REPORT.md` is detected, and reruns
the harness plus manifest check in a clean clone at the pushed commit,
requiring byte-identical harness JSON. A separate manual workflow,
`.github/workflows/tamper-abort.yml`, demonstrates the tamper-abort
path on its own.

See `ci-evidence.md` for the local verification record and the hosted
verification placeholder to be completed after push.
