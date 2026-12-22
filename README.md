# Unified Banking Hub

Plain-language reference architecture and simulation for idempotent transfers, FX clearing, compliance holds, and PostgreSQL ledger invariants. Mock rails only; licensed under [MIT](LICENSE).

## Contents
- `src/`: Transfer engine, FX clearing, corridor routing, and guardrails
- `db/`: Schemas, zero-sum triggers, and immutable audit logs
- `tests/`: Unit and PostgreSQL integration tests
- `.github/workflows/full-stack-gate.yml`: CI verification and SHA-256 evidence bundle
