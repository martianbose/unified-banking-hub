# Unified Banking Hub

A bank-agnostic reference architecture and simulation of how a modern global money-movement system keeps accounts, currency conversions, and compliance checks in sync without moving real funds. Licensed under the [MIT License](LICENSE).

> **Scope & Compliance Note:** Simulated rails (`MOCK_ACH`, `MOCK_SEPA`, `MOCK_FPS`), synthetic fixtures, and simulation adapters only. Not a licensed bank, broker-dealer, insurer, or tax advisor.

## Architecture Flow

```mermaid
flowchart LR
    A[User & Auth Gate] --> B[Sanctions & Travel Rule Check]
    B --> C[FX Quote & Corridor Router]
    C --> D[Transaction Engine & Fee Rules]
    D --> E[Double-Entry Ledger + FX Clearing]
    E --> F[Webhook Replay & Immutable Audit Log]
```

## Repository Contents

- `src/`: `transactions.py`, `fx_clearing.py`, `corridor_engine.py`, `routing.py`, and `hub_core.py`.
- `db/`: `schema.sql`, `corridor_schema.sql`, `ledger_invariants.sql`, and `fx_and_audit_hardening.sql`.
- `tests/`: `test_guardrails.py`, `test_transactions.py`, `test_corridor_integration.py`, and `fixtures/`.
- `.github/workflows/full-stack-gate.yml`: PostgreSQL 16 CI gate and SHA-256 evidence bundle.
- `pyproject.toml`, `Makefile`, `.env.example`: Test config, local commands, and environment template.
