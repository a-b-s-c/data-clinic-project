.PHONY: test lint tf-validate run-sim run-stream ge-smoke

test:
	pytest -q tests/unit tests/integration

lint:
	python3 -m compileall orchestration quality processing feature_store analytics tests

tf-validate:
	cd infra/terraform/envs/dev && terraform init -backend=false && terraform validate

run-sim:
	python processing/realtime_simulator/event_generator.py

run-stream:
	python processing/flink/window_aggregation.py

ge-smoke:
	python docs/scripts/run_ge_smoke.py
