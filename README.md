# Unified Banking Hub

A bank-agnostic reference architecture and working simulation of how a modern global money-movement system coordinates accounts, currency conversions, fees, compliance checks, and audit trails without moving real funds. Licensed under the [MIT License](LICENSE).

> **Scope & Compliance Note:** Simulated rails (`MOCK_ACH`, `MOCK_SEPA`, `MOCK_FPS`), synthetic fixtures, and simulation adapters only. Not a licensed bank, broker-dealer, insurer, or tax advisor.

```mermaid
flowchart LR
    A[User & Auth Gate] --> B[Fraud, Sanctions & Travel Rule Check]
    B --> C[FX Quote & Corridor Router]
    C --> D[Transaction Engine & Fee Rules]
    D --> E[Double-Entry Ledger + FX Clearing]
    E --> F[Webhook Replay & Immutable Audit Log]
```

## Key Safeguards
- **Balanced books per currency:** Offsetting debits and credits keep each currency at zero-sum.
- **Idempotent retries:** Duplicate keys return the original receipt instead of double-posting.
- **Fee & return handling:** Supports `OUR`/`SHA`/`BEN` fee models, compliance holds, and return codes.
- **Locked history:** PostgreSQL triggers enforce deferred balance checks and block settled/audit mutations.

## Repository Contents
- `src/`: `transactions.py`, `fx_clearing.py`, `corridor_engine.py`, `routing.py`, and `hub_core.py`.
- `db/`: `schema.sql`, `corridor_schema.sql`, `ledger_invariants.sql`, and `fx_and_audit_hardening.sql`.
- `tests/`: `test_guardrails.py`, `test_transactions.py`, `test_corridor_integration.py`, and `tests/fixtures/`.
- `.github/workflows/full-stack-gate.yml`: PostgreSQL 16 CI gate, rollback drill, and SHA-256 evidence bundle.
- `pyproject.toml`, `Makefile`, `.env.example`: Test config, local commands, and environment template.
