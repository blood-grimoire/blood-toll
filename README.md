<p align="center"><img src="assets/logo.png" alt="Blood Toll" width="280"></p>

# Blood Toll

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Toll speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads the network's current fee view (fee) from a public node and returns it in a normalized shape with provenance. The spell speaks exactly one method, `fee`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_toll fixtures/policy-testnet.txt
TOLL base_fee_drops=10 minimum_fee_drops=10 median_fee_drops=5000 open_ledger_fee_drops=10 current_ledger_size=5 current_queue_size=0 expected_ledger_size=220 max_queue_size=4400
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=794979 retrieved_unix=1798243416 validated=false
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: the cross-check compares the spell's live fee view against a control fetched in the same run. The base fee and the minimum fee must match exactly. The ledger index must land within two ledgers of the control's. The median and open-ledger fees move with load, and the queue sizes move with traffic; those fields are checked for presence and shape, not equality, and this chapter says so.

## Caller

`toll.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 toll.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **2 of 2**
- Binary: `blood_toll`, 1,835,712 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (a real fee response captured 2026-12-25) and the spell rendered it whole
- Live run: the spell read the live testnet node; base fee and minimum fee matched the control exactly, and the ledger index landed inside the stated window
- Cross-check: `toll.py check` — **AGREE** on all 3 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
