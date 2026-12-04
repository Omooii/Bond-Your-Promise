#!/usr/bin/env python3
"""Deploy + real Onyx demo flow for Bond Your Promise, Build Your Name.

Testnet only (Onyx, chain onyx-1). Never use mainnet keys or real funds.

Required environment:
  GNOKEY_HOME          path to your gnokey keybase home
  MAKER_ADDRESS        maker address (owns the realm namespace)
  VERIFIER_ADDRESS     distinct verifier address
  COUNTERPARTY_ADDRESS distinct counterparty address
Optional environment:
  GNOKEY_BIN           gnokey binary (default: gnokey on PATH)
  MAKER_KEY            key name for maker (default: maker)
  VERIFIER_KEY         key name for verifier (default: verifier)
  GNOKEY_PASSWORD      key password; if unset, prompted without echo

Prerequisite: maker funded from the official Onyx faucet. If the verifier
holds less than 1 test GNOT, the script sends 1 test GNOT of gas from maker.
Refuses to create duplicate demo pacts if the realm already has pacts.
Writes public evidence to ../evidence/onyx-demo.json. Never prints secrets.
"""
import getpass
import json
import os
import pathlib
import re
import subprocess
import sys
import time

PROJECT = pathlib.Path(__file__).resolve().parents[1]
GN = os.environ.get("GNOKEY_BIN", "gnokey")
HOME = os.environ.get("GNOKEY_HOME", "")
REMOTE = os.environ.get("ONYX_RPC", "https://rpc.onyx.testnets.gno.land:443")
CHAIN = "onyx-1"
MAKER = os.environ.get("MAKER_ADDRESS", "")
VERIFIER = os.environ.get("VERIFIER_ADDRESS", "")
COUNTERPARTY = os.environ.get("COUNTERPARTY_ADDRESS", "")
MAKER_KEY = os.environ.get("MAKER_KEY", "maker")
VERIFIER_KEY = os.environ.get("VERIFIER_KEY", "verifier")
PKG = f"gno.land/r/{MAKER}/promisebond"
PASSWORD = os.environ.get("GNOKEY_PASSWORD", "")
evidence = {"network": CHAIN, "pkgpath": PKG, "maker": MAKER, "verifier": VERIFIER,
            "counterparty": COUNTERPARTY, "steps": []}


def require_env():
    missing = [name for name, value in (
        ("GNOKEY_HOME", HOME), ("MAKER_ADDRESS", MAKER),
        ("VERIFIER_ADDRESS", VERIFIER), ("COUNTERPARTY_ADDRESS", COUNTERPARTY),
    ) if not value]
    if missing:
        sys.exit("missing required environment: " + ", ".join(missing))
    if len({MAKER, VERIFIER, COUNTERPARTY}) != 3:
        sys.exit("maker, verifier, and counterparty must be three distinct addresses")


def run(args, key=None, label=""):
    cmd = [GN] + args
    inp = None
    if key:
        cmd += ["-home", HOME, "-insecure-password-stdin", key]
        inp = PASSWORD + "\n"
    r = subprocess.run(cmd, input=inp, text=True, capture_output=True,
                       cwd=PROJECT / "realm")
    out = (r.stdout + r.stderr).replace(PASSWORD, "[redacted]") if PASSWORD else r.stdout + r.stderr
    print(f"\n== {label} ==\n{out}")
    if r.returncode != 0 or ("OK!" not in out and label not in ("balance", "query")):
        raise SystemExit(f"step failed: {label}")
    tx = re.search(r"TX HASH:\s*(\S+)", out)
    evidence["steps"].append({"label": label,
                              "tx_hash": tx.group(1) if tx else None,
                              "output_tail": out[-1200:]})
    return out


def balance(addr):
    return run(["query", f"bank/balances/{addr}", "-remote", REMOTE], label="balance")


def call(key, func, args, label, send=None):
    a = ["maketx", "call", "-pkgpath", PKG, "-func", func,
         "-gas-fee", "10000ugnot", "-gas-wanted", "10000000", "-simulate", "skip",
         "-chainid", CHAIN, "-remote", REMOTE]
    for arg in args:
        a += ["-args", str(arg)]
    if send:
        a += ["-send", send]
    return run(a, key=key, label=label)


def main():
    global PASSWORD
    require_env()
    if not PASSWORD:
        PASSWORD = getpass.getpass("gnokey password (not echoed): ")
    for addr in (MAKER, VERIFIER, COUNTERPARTY):
        balance(addr)
    verifier_balance = balance(VERIFIER)
    if "1000000ugnot" not in verifier_balance:
        run(["maketx", "send", "-to", VERIFIER, "-send", "1000000ugnot",
             "-gas-fee", "10000ugnot", "-gas-wanted", "10000000",
             "-chainid", CHAIN, "-remote", REMOTE], key=MAKER_KEY,
            label="fund_verifier_gas")
        balance(VERIFIER)
    stats = run(["query", "vm/qeval", "-data", f"{PKG}.StatsJSON()",
                 "-remote", REMOTE], label="query")
    if "pacts" in stats:
        m = re.search(r'"pacts":(\d+)', stats.replace("\\", ""))
        if m and int(m.group(1)) > 0:
            sys.exit("realm already has pacts; refusing to create duplicate demo pacts")
    else:
        run(["maketx", "addpkg", "-pkgpath", PKG, "-pkgdir", ".",
             "-gas-fee", "50000ugnot", "-gas-wanted", "50000000",
             "-max-deposit", "20000000ugnot",
             "-chainid", CHAIN, "-remote", REMOTE], key=MAKER_KEY, label="deploy")
        time.sleep(30)
    deadline = int(time.time()) + 3600
    out = call(MAKER_KEY, "CreatePact",
               [VERIFIER, COUNTERPARTY, "Ship the real Onyx demo",
                "Submit proof of the live realm before the deadline", deadline],
               "create_pact_1", send="1000000ugnot")
    m = re.search(r"\((\d+) int\)", out)
    pact1 = int(m.group(1)) if m else 1
    call(MAKER_KEY, "SubmitProof",
         [pact1, "sha256:onyx-demo-proof",
          "https://onyx.testnets.gno.land/r/" + MAKER + "/promisebond"],
         "submit_proof_1")
    call(VERIFIER_KEY, "Fulfil", [pact1], "fulfil_1")

    deadline2 = int(time.time()) + 3600
    out = call(MAKER_KEY, "CreatePact",
               [VERIFIER, COUNTERPARTY, "Deliver the second report",
                "Submit the report proof before the deadline", deadline2],
               "create_pact_2", send="1000000ugnot")
    m = re.search(r"\((\d+) int\)", out)
    pact2 = int(m.group(1)) if m else pact1 + 1
    call(MAKER_KEY, "SubmitProof",
         [pact2, "sha256:invalid-proof", "https://example.invalid/invalid"],
         "submit_proof_2")
    call(VERIFIER_KEY, "Breach", [pact2], "breach_2")

    for expr in (f"{PKG}.PactJSON({pact1})", f"{PKG}.PactJSON({pact2})",
                 f'{PKG}.ProfileJSON("{MAKER}")', f"{PKG}.StatsJSON()"):
        run(["query", "vm/qeval", "-data", expr, "-remote", REMOTE], label="query")
    for addr in (MAKER, VERIFIER, COUNTERPARTY):
        balance(addr)
    evidence["pact_fulfilled"] = pact1
    evidence["pact_breached"] = pact2
    evidence["gnoweb"] = f"https://onyx.testnets.gno.land/r/{MAKER}/promisebond"
    out_path = PROJECT / "evidence/onyx-demo.json"
    out_path.write_text(json.dumps(evidence, indent=2))
    print(f"\nEvidence written to {out_path}")


if __name__ == "__main__":
    main()
