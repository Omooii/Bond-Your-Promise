# AI-assisted self-audit — 4 Dec 2026

Scope: `realm/promisebond.gno`, `realm/render.gno`, tests. This is not an independent audit.

## Checked
- Phantom-payment guard: every mutator requires a direct user call via `directCaller`, which checks `cur.Previous().IsUserCall()` and takes the caller address from the realm frame.
- Exact bond: one coin entry, denom `ugnot`, bounded amount; non-payment calls reject attached coins.
- Identity: caller from realm frame; maker/verifier/counterparty distinct and valid.
- State machine: closed pacts cannot fulfil, breach, cancel, or timeout again.
- Accounting: `totalLocked` decreases exactly once in `closePact` before payout; payout equals recorded bond; no fee or admin withdrawal.
- Deadline boundaries: proof at deadline allowed; breach without proof only after deadline; verifier grace is explicit.
- Render: user strings use `sanitize.InlineText`, `sanitize.TableCell`, or `sanitize.InlineCode` by slot; list bounded to 20; JSON strings quoted with `strconv.Quote`.
- Overflow: bond and deadline bounded; realm locked cap checked before creation.

## Findings / residual risks
1. **Verifier trust:** a verifier can falsely breach after proof or collude. Mitigation in product terms: choose a trusted distinct verifier; future version could add multi-verifier quorum, but that overlaps competitor OathLedger.
2. **Off-chain proof:** URI content can change. Proof hash anchors the expected content, but verifier must compare it.
3. **Sybil reputation:** a broken record can be abandoned with a new address. Bond loss is the real cost; profile is evidence, not identity.
4. **Stray transfers:** coins sent directly to the realm address outside `CreatePact` are untracked and cannot be recovered by design.
5. **Execution verified:** formatter/linter and 11/11 tests passed (official Gno source commit `296f29ac3a70e2110bdc84c0975aa43625b31132` as GNOROOT, toolchain `v1.8.1-rc.1`). Realm deployed to Onyx and real fulfil/breach flows settled with profile kept=1, broken=1, total locked=0.
6. **Deadline race fixed and regression-tested:** breach after timely proof is limited to the verifier grace period, and mutual cancellation is limited to the original deadline, preventing late verifier/maker actions from defeating the deterministic timeout outcome. Covered by the passing `TestLateBreachAndCancelAbort` test.

## Verdict
Design is suitable for the testnet hackathon demo; tests pass and the real Onyx flow is recorded. Not suitable for mainnet value without independent audit and verifier-trust redesign.
