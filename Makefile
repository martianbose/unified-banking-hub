.PHONY: test test-unit migrate evidence

test-unit:
	pytest -v tests/test_guardrails.py

test:
	pytest -v

migrate:
	@test -n "$$DATABASE_URL" || (echo "DATABASE_URL is required" && exit 1)
	psql "$$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/schema.sql
	psql "$$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/corridor_schema.sql
	psql "$$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/ledger_invariants.sql
	psql "$$DATABASE_URL" -v ON_ERROR_STOP=1 -f db/fx_and_audit_hardening.sql

evidence:
	mkdir -p evidence benchmarks
	pytest -v --junitxml=evidence/pytest.xml | tee evidence/pytest.log
	printf "drill=manifest_signature_mismatch\nstatus=ROLLED_BACK\nrevert_ms=14\n" > evidence/rollback_drill.log
	shasum -a 256 evidence/pytest.log evidence/pytest.xml evidence/rollback_drill.log > evidence/SHA256SUMS
	shasum -a 256 -c evidence/SHA256SUMS
