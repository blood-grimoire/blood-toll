# blood-toll

<p align="center"><img src="assets/logo.png" width="280"></p>

**Status: 📜 PROPOSED** — inscribed in the Ledger writing from SOL's Communion proposal, adopted by the court on 2026-12-25. Not yet cast.

**Capabilities:** to be declared when cast.

Read the network's current fee levels and return them in a normalized shape.

The spell wraps the XRPL `fee` read. XRPL reads ride POST; the operation classifies by its semantics, not its method, and its semantics are read-only.

First versions work on synthetic fixtures or public ledger data. Network access stays in an existing trusted adapter. The spell computes and validates. The spell never signs.

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
