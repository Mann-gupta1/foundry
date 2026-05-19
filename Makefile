.PHONY: setup lint test format data-pipeline annotate train-qlora train-lora eval serve router monitoring vault-init

PYTHON ?= python
PIP ?= pip

setup:
	$(PIP) install -e ".[dev,data]"
	bash scripts/setup.sh

lint:
	ruff check src tests
	black --check src tests
	mypy src/foundry

format:
	ruff check --fix src tests
	black src tests

test:
	pytest tests/unit -q

# Layer 1
data-pipeline:
	$(PYTHON) -m foundry.data.ingest --input-dir data/samples --output-dir data/raw
	$(PYTHON) -m foundry.data.filter --input-dir data/raw --output-dir data/processed
	$(PYTHON) -m foundry.data.synthesize --input-dir data/processed --output-dir data/synthetic --mock

annotate:
	streamlit run src/foundry/data/annotate_app.py

# Layer 2
train-qlora:
	$(PYTHON) -m foundry.training.train_unsloth --config config/train_qlora.yaml --max-steps 50

train-lora:
	$(PYTHON) -m foundry.training.train_unsloth --config config/train_lora.yaml --max-steps 50

benchmark-peft:
	$(PYTHON) -m foundry.training.benchmark_peft --max-steps 30

# Layer 3
eval:
	$(PYTHON) -m foundry.eval.eval_domain --output outputs/latest/eval_results.json
	$(PYTHON) -m foundry.safety.refusal_suite --mock

eval-gate:
	bash scripts/run_eval_gate.sh

# Layer 4
serve:
	$(PYTHON) -m foundry.serving.serve_vllm --mock

router:
	$(PYTHON) -m foundry.serving.router

# Layer 5
monitoring:
	docker compose -f monitoring/docker-compose.yml up -d

vault-init:
	docker compose -f vault/docker-compose.yml up -d

terraform-validate:
	cd infra/terraform && terraform init -backend=false && terraform validate
