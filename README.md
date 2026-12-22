# Unified Banking Hub

Plain-language reference architecture and simulation for idempotent transfers, FX clearing, compliance holds, and PostgreSQL ledger invariants. Mock rails only; licensed under [MIT](LICENSE).

## How It Works

```mermaid
flowchart LR
    A[User & Auth Gate] --> B[Sanctions & FX Router]
    B --> C[Fee & Hold Rules]
    C --> D[Double-Entry Ledger]
    D --> E[Immutable Audit Log]
```

## Contents

- `src/`: Transfer engine (`transactions.py`), FX clearing (`fx_clearing.py`), corridor rules (`corridor_engine.py`), routing (`routing.py`), and guardrails (`hub_core.py`).
- `db/`: PostgreSQL schemas, deferred zero-sum triggers, settled-history locks, and immutable audit logs.
- `tests/`: Unit and PostgreSQL integration tests plus JSON fixtures.
- `.github/workflows/full-stack-gate.yml`: CI verification and SHA-256 evidence bundle.
- `pyproject.toml`, `Makefile`, `.env.example`: Test config, local commands, and environment template.
