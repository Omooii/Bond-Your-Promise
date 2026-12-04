# Lessons learned

- A slide video is not a demo. Judges need the closed loop: lock, proof, verdict, payout, receipt.
- Check title collisions before building branding; VouchSafe was already taken.
- Escrow/wager/reputation is crowded on Onyx. The wedge is promisor-funded bond + counterparty compensation + promise record.
- Pin the exact Onyx toolchain (`v1.8.1-rc.1`) and verify checksums.
- Prebuilt `gno` binaries can carry a baked-in GNOROOT path; test `gno fmt/test` immediately after install.
- Faucet/captcha is a human step; generate addresses early so funding does not block the build.
- Never claim live/tested status before deployment hashes and test output exist.
- New Onyx packages need GPAS enablement time after addpkg; query StatsJSON before calling.
- MsgCall simulation can panic on a newly enabled realm; the real call succeeded with `-simulate skip` after tests passed.
- If a second faucet claim hits an IP limit, fund verifier gas from the maker instead of retrying/circumventing the faucet.
