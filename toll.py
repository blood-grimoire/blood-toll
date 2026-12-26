#!/usr/bin/env python3
"""Independent cross-check for Blood Toll.

A second implementation in Python of the render. It runs the Blood
binary against the court's Blood Mock (the recorded fixture),
against a denying policy, and against the live XRPL testnet node
with a control this script fetches itself.

The live comparison rules, stated in the open: base_fee and
minimum_fee are the network's standing reference values and must
match the control exactly. ledger_current_index must land within
two ledgers of the control's, since the open ledger advances
between the two calls. The median and open-ledger fees move with
load, and the queue sizes move with traffic; those fields are
checked for presence and shape, not equality. The chapter says
so.

Usage: python3 toll.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_toll")
PORT = 8912
NODE = "http://s.altnet.rippletest.net:51234/"


def toll_line(r) -> str:
    d = r["drops"]
    return (f"TOLL base_fee_drops={d['base_fee']} minimum_fee_drops={d['minimum_fee']} "
            f"median_fee_drops={d['median_fee']} open_ledger_fee_drops={d['open_ledger_fee']} "
            f"current_ledger_size={r['current_ledger_size']} "
            f"current_queue_size={r['current_queue_size']} "
            f"expected_ledger_size={r['expected_ledger_size']} "
            f"max_queue_size={r['max_queue_size']}")


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=60)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 toll.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-fee.json")))
    want_line = toll_line(recorded["result"])

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-fee.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_spell(["fixtures/policy-lab.txt", lab_url])
        lines = proc.stdout.splitlines()
        ok = (proc.returncode == 0 and len(lines) == 2 and lines[0] == want_line
              and kv(lines[1]).get("node") == lab_url
              and kv(lines[1]).get("ledger_index") == str(recorded["result"]["ledger_current_index"])
              and kv(lines[1]).get("validated") == "false")
        results.append(report("lab fixture toll", ok, f"stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    control = rpc({"method": "fee", "params": [{}]})["result"]
    proc = run_spell(["fixtures/policy-testnet.txt"])
    lines = proc.stdout.splitlines()
    if proc.returncode != 0 or len(lines) != 2:
        results.append(report("live testnet toll", False, f"stdout={proc.stdout!r} exit={proc.returncode}"))
    else:
        got = kv(lines[0][len("TOLL "):])
        ok = (got["base_fee_drops"] == control["drops"]["base_fee"]
              and got["minimum_fee_drops"] == control["drops"]["minimum_fee"]
              and got["median_fee_drops"].isdigit()
              and got["open_ledger_fee_drops"].isdigit()
              and abs(int(kv(lines[1])["ledger_index"]) - control["ledger_current_index"]) <= 2)
        results.append(report("live testnet toll", ok,
                              f"got={got} control_index={control['ledger_current_index']}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
