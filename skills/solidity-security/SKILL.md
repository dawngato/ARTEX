---
name: solidity-security
description: Authorized Solidity smart-contract security review through the artex-solidity MCP tools (inventory, build, test, static, fuzz, reproduce, report). Use for contract audits, invariant design, fuzz campaigns and reproduction against the isolated local Anvil EVM (127.0.0.1:8545, chain 31337) only.
---

# Solidity security review (isolated local EVM only)

All execution goes through the `artex-solidity` MCP tools. The runner enforces
allowlists, path scope, loopback-only Anvil, and approval gates. Never attempt
deployment, broadcasting, fork testing, or mainnet/testnet RPC access — the
runner blocks these; do not try to work around the block.

ARTEX is the orchestration, triage and reporting layer. Foundry, Slither and
Echidna perform compilation, testing, static analysis and fuzzing. Do not
present ARTEX reasoning as a substitute for tool output.

## Workflow (follow in order)

1. **Inventory** — `solidity_inventory`. Record versions, source commit,
   contracts, tests, proxies, roles, oracle dependencies, token flows.
   These are surface markers, not proven properties.
2. **Baseline** — `solidity_build`, then `solidity_test`, then
   `solidity_static`. No source modification during baseline.
   Slither results are candidates requiring review, never confirmed findings.
3. **Threat model and properties** — propose protocol-specific invariants
   before writing harnesses. Candidate patterns: role-change authorization,
   asset/share accounting, mint/burn rules, pause behavior, oracle staleness,
   liquidation bounds, solvency across call sequences, cross-user isolation.
   Adapt to the protocol; these are not universal assumptions.
4. **Harness approval** — harnesses and source changes require explicit human
   approval. Writes go only under `test/security` and only through
   `solidity_reproduce` with `approved=true` after the operator approves.
5. **Bounded campaigns** — `solidity_fuzz` (forge or echidna against an
   explicitly selected local harness). Prefer ordered transaction sequences
   over isolated inputs. Respect the configured timeout/memory bounds.
6. **Reproduction and triage** — `solidity_reproduce` every candidate failure;
   minimize where supported. Never confirm from scanner output alone.
7. **Reporting** — `solidity_report`. Assign each candidate exactly one
   status: confirmed (only with locally reproducible evidence plus plausible
   impact analysis), needs_manual_review, false_positive, or inconclusive.
   Link every finding to its artifact directory.

## Hard limits

- Isolated local EVM only: 127.0.0.1:8545, chain ID 31337, ephemeral accounts.
- No broadcast, no public deployment, no fork testing without separate
  explicit operator approval and a new scope.
- Missing tool => that capability is unavailable; say so, never fake output.
- Passing tests or fuzz campaigns never prove a protocol secure; report
  residual limitations.

## Finding format

ID/title, status, severity+confidence with rationale, source commit and tool
versions, affected contracts/functions/lines, violated property, impact and
preconditions, initial state and actors, ordered call sequence, expected vs
observed, reproduction artifact path, raw artifact references, false-positive
considerations, remediation, residual limitations.
