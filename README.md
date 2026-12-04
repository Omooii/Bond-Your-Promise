# Bond Your Promise, Build Your Name

**Lock GNOT behind a commitment. Keep it and build public standing; break it and compensate the person who relied on you.**

- **Live realm (Gno.land Onyx testnet):** https://onyx.testnets.gno.land/r/g125ulguluc3mdxjatrkd4f4aqdpfkw64gqlxj83/promisebond
- **Realm path:** `gno.land/r/g125ulguluc3mdxjatrkd4f4aqdpfkw64gqlxj83/promisebond`
- **Network:** Onyx testnet (`onyx-1`) only. Test GNOT has no mainnet value.
- **Demo video:** [`video/bond-your-promise-onyx-demo-male-voice-2026-12-04.mp4`](video/bond-your-promise-onyx-demo-male-voice-2026-12-04.mp4) — 80 seconds, real Onyx fulfil and breach transactions, clear male English narration with exact-match captions. Public video upload is still pending; the file in this repo is the final cut.
- **Tests:** formatter and linter pass; **11/11 unit tests pass** (see [`evidence/test-output-2026-12-04.txt`](evidence/test-output-2026-12-04.txt)).

![Demo contact sheet: test proof, live deployment, bond locked, proof submitted, fulfil, breach, public record, gnoweb receipt](video/male-voice-contact-sheet.jpg)

## The strong action

1. The **maker** locks their own test GNOT and creates a promise for a named **counterparty**, with a distinct **verifier**.
2. The maker submits a proof hash and URI before the deadline.
3. **Kept:** the verifier fulfils the pact — the full bond returns to the maker and the maker's public kept count rises.
4. **Broken:** the verifier declares breach — the bond pays the counterparty as compensation and the maker's broken count rises.
5. Anyone can read the pact, the maker's public record, JSON state, source, and transaction receipts on gnoweb.

This is not a bounty board (someone else funds a reward) and not a wager (a bet on an outcome). The promisor's own bond is at risk, and reputation measures promises kept or broken.

Both paths were executed for real on Onyx on 4 Dec 2026: pact 1 was fulfilled (1 GNOT returned to the maker), pact 2 was breached (1 GNOT paid to the counterparty), and nothing remains locked.

## Architecture

A single Gno realm, no frontend server and no off-chain backend:

- [`realm/promisebond.gno`](realm/promisebond.gno) — pact state machine, escrow accounting, profiles, JSON getters.
- [`realm/render.gno`](realm/render.gno) — zero-frontend gnoweb UI (home, pact, and profile pages) with slot-appropriate Markdown sanitisation.
- [`realm/promisebond_test.gno`](realm/promisebond_test.gno) — 11 unit tests.
- [`realm/gnomod.toml`](realm/gnomod.toml) — module declaration for the deployed package path.
- [`scripts/onyx_demo.py`](scripts/onyx_demo.py) — sanitised reproduction script for the deploy + fulfil/breach demo flow (testnet only; reads key names, addresses, and password from the environment/prompt, never from committed files).
- [`evidence/`](evidence/) — recorded test output, transaction hashes, gnoweb snapshots, final balances, and profile state.
- [`video/`](video/) — final demo video, contact sheet, and narration text.

State is two AVL trees (pacts by padded ID, profiles by address) plus a pact sequence counter and a total-locked counter. There is no admin, fee, upgrade key, or withdrawal function.

## Realm API

| Function | Caller | Effect |
|---|---|---|
| `CreatePact(verifier, counterparty, title, terms, deadlineUnix)` + ugnot | maker | Locks the exact attached bond; maker, verifier, and counterparty must be three distinct valid addresses |
| `SubmitProof(id, proofHash, proofURI)` | maker | Records timely proof (at or before the deadline) |
| `Fulfil(id)` | verifier | Returns the bond to the maker; kept +1 |
| `Breach(id)` | verifier | Pays the bond to the counterparty; broken +1 |
| `ApproveCancel(id)` | maker and verifier | Second approval before the deadline refunds the maker; neither kept nor broken increases |
| `ClaimTimeout(id)` | anyone | No proof by deadline: counterparty paid, record broken. Timely proof but verifier silent past the 7-day grace: maker refunded |
| `PactJSON(id)`, `ProfileJSON(address)`, `StatsJSON()` | read-only | Machine-readable state |
| `GetPactStatus(id)`, `GetPactCount()`, `GetTotalLocked()`, `GetProfile(address)` | read-only | Typed getters |
| `Render(path)` | gnoweb | Home, pact, and profile pages |

Bounds enforced in code: bond 0.01–100 GNOT; deadline 60 seconds to 30 days ahead; title 3–120 bytes; terms 3–500 bytes; proof hash 8–128 bytes; proof URI 3–300 bytes; verifier grace period 7 days after the deadline.

## Safety model

- Every mutator requires a direct user call (`Previous().IsUserCall()`), preventing phantom payments through intermediary or ephemeral realms.
- `CreatePact` requires exactly one attached coin entry, denom `ugnot`, within the bond bounds; every other mutator rejects attached coins, so stray funds cannot be silently absorbed into a pact.
- Caller identity comes from the realm frame, never from an address parameter.
- Maker, verifier, and counterparty must be distinct valid addresses.
- State and locked accounting are finalised before payout; a closed pact cannot fulfil, breach, cancel, or time out again (no double claim).
- Deadline races are closed: breach after timely proof is limited to the verifier grace period, and mutual cancellation is limited to the original deadline, so late actions cannot defeat the deterministic timeout outcome.
- User text is escaped per slot (`sanitize.InlineText`, `sanitize.TableCell`, `sanitize.InlineCode`); home rendering is bounded to the latest 20 pacts; JSON strings are quoted with `strconv.Quote`.

### Honest limits

- The verifier is trusted to judge proof honestly; a dishonest verifier can falsely breach or collude. Choose a trusted, distinct verifier. A future version could use a multi-verifier quorum.
- Proof content lives off-chain at the URI and can change; the proof hash anchors the expected content, but the verifier must compare it.
- Reputation is address-based and can be abandoned by creating a new address. The bond loss is the real cost; the profile is evidence, not identity.
- Coins sent directly to the realm address outside `CreatePact` are untracked and cannot be recovered, by design.
- Review so far is an **AI-assisted self-audit** ([`AUDIT.md`](AUDIT.md)), not an independent audit. This is a testnet hackathon realm, not audited production software, and must not hold mainnet value without an independent audit and a verifier-trust redesign.

## Evidence (Onyx testnet, 4 Dec 2026)

| Step | Transaction hash |
|---|---|
| Fund verifier test gas (1 GNOT from maker) | `VdeW8P5AXxI5sB536DU0b36f3tzpIN19NxqdgtcHo6o=` |
| Deploy realm | `ScUEgxT1Hy6PrMI786flNTg+cBjQrX7tNqzVzM8mNzM=` |
| Create pact 1 (lock 1 GNOT) | `4sD0GcRzZ51GG685uLi2EK5jV7TLcQUyhaaQOubD5pc=` |
| Submit proof 1 | `V3zzGeXLVJ5FWQlLbpQ52OuByBsVKcfuya6QVE/GrTs=` |
| Fulfil pact 1 (bond returned) | `B5gJJX4tGn8b5sUdy5KUS8msvCYQoQV5epTz2CDikOs=` |
| Create pact 2 (lock 1 GNOT) | `dbPnE/TXWQVaby8poP+D3THYRcLefBbqmSfx6kGAd4g=` |
| Submit proof 2 | `Z7Hce8gI2h/ZhnrvJjGuyHWPkXiEDbsZDKZ0oM2AbZg=` |
| Breach pact 2 (counterparty paid) | `lYK7kcx2Rc9FnzuLW1HjUJ26gJ+JOCGJye/ZyAjeg3w=` |

Final recorded state:

- Pact 1: **fulfilled** · Pact 2: **breached** · Pacts created: **2** · Currently locked: **0 GNOT**
- Maker profile: kept **1**, broken **1**, bonded **2 GNOT**, returned **1 GNOT**, forfeited **1 GNOT**
- Final balances: maker **93.5871 GNOT**, verifier **0.9652 GNOT**, counterparty **1 GNOT** (all testnet)
- Maker `g125ulguluc3mdxjatrkd4f4aqdpfkw64gqlxj83` · Verifier `g1xdge3za5ucjt04p5nlfdkgckq6l0tam6y3sdl4` · Counterparty `g1e0u8x74wn34cy6lwq8na2hr3yghka3maavzqqf`

Full records: [`evidence/STATUS-2026-12-04.json`](evidence/STATUS-2026-12-04.json), [`evidence/onyx-demo.json`](evidence/onyx-demo.json), [`evidence/onyx-demo-run-2026-12-04.txt`](evidence/onyx-demo-run-2026-12-04.txt), and the gnoweb snapshots in [`evidence/`](evidence/).

## Tests

`realm/promisebond_test.gno` contains 11 tests covering fulfilment, breach, both timeout paths, unauthorised verifier, double claim, expired proof, mutual cancel, late breach/cancel guards, creation/payment validation guards, and Render escaping.

Verified 4 Dec 2026: `gno fmt -diff`, `gno lint`, and `gno test ./... -v` pass with **11/11 tests**, using official Gno source commit `296f29ac3a70e2110bdc84c0975aa43625b31132` as GNOROOT and the checksum-verified Onyx toolchain `v1.8.1-rc.1`.

```bash
cd realm
gno fmt ./...
gno lint ./...
gno test ./... -v
```

## Run / redeploy (testnet only)

The deployed package path belongs to the maker's namespace. To redeploy under your own namespace, change the module path in `realm/gnomod.toml` to your own `gno.land/r/<your-address>/promisebond`, fund maker and verifier testnet keys from the official Onyx faucet, then run the reproduction script with your own values supplied through the environment:

```bash
export GNOKEY_HOME=/path/to/your/keybase
export MAKER_ADDRESS=g1...        # your maker address
export VERIFIER_ADDRESS=g1...     # distinct verifier address
export COUNTERPARTY_ADDRESS=g1... # distinct counterparty address
python3 scripts/onyx_demo.py
```

The script prompts for the key password, never prints it, refuses to create duplicate demo pacts if the realm already has pacts, and writes fresh evidence JSON. Never use mainnet keys or real funds with this project.

## Licence

MIT — see [`LICENSE`](LICENSE).
