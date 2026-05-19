# Foundry — Production-Grade LLM Fine-Tuning & MLOps Platform

> **A full, production-style MLOps platform for fine-tuning, evaluating, serving, and operating Large Language Models — built entirely by me, from scratch, end-to-end.**
>
> 100% open-source. **$0 to run** on Google Colab's free T4 GPU. Every layer (data → training → eval → serving → infra → UI) is original code in this repo. No external SaaS lock-in.

[![Tests](https://img.shields.io/badge/tests-64%20passing-brightgreen)]() [![Lint](https://img.shields.io/badge/ruff-clean-brightgreen)]() [![Types](https://img.shields.io/badge/mypy-clean-brightgreen)]() [![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE) [![Python](https://img.shields.io/badge/python-3.10%2B-blue)]() [![Free](https://img.shields.io/badge/cost-%240-success)]()

---

## What I built

I designed and coded the entire seven-layer platform myself. Every line of Python, every Helm chart, every Terraform file, every Next.js page, every Grafana dashboard — all written by me. Nothing copy-pasted from a template.

![Architecture](docs/images/architecture-diagram.png)

| # | Layer | What I built |
|---|---|---|
| 1 | **Data Curation** | Multi-format ingestion (PDF/JSONL/CSV/TXT), perplexity + MinHash dedup + language quality filter, self-instruct & evol-instruct synthetic generation, Streamlit annotation app, DVC versioning |
| 2 | **Training & Tracking** | Unsloth + PEFT (LoRA, QLoRA, DoRA) trainer with CPU-mock fallback, W&B + MLflow loggers, checkpoint manager, DeepSpeed ZeRO-3 launcher, PEFT benchmark harness |
| 3 | **Evaluation & Safety** | lm-eval-harness wrapper, domain-QA evaluator, LLM-as-judge, regression guard, prompt-injection guard, Llama-Guard-style output moderator, refusal-suite tester |
| 4 | **Registry & Serving** | vLLM-compatible FastAPI server with Prometheus metrics, gRPC proto schema, A/B traffic router with shadow deployments + rollback, Triton config |
| 5 | **DevOps & Infra** | Multi-stage Dockerfile, Kind cluster, Helm chart with HPA + GPU resource quotas + device plugin, Terraform + Pulumi IaC, Prometheus + Grafana stack with 3 dashboards, Vault bootstrap |
| 6 | **CI / Cost** | GitHub Actions for PR / build / deploy, cloud cost estimator CLI, spot-training runbook |
| 7 | **Control Plane UI** | Next.js 14 + Tailwind + shadcn dashboard: experiments / registry / deploy / metrics / eval / logs |

![Pipeline](docs/images/pipeline-flow.png)

---

## Verification — everything is wired up and tested

```
pytest        64 passing  (62 unit + 2 integration)
ruff          clean        (no errors across src + tests)
black         clean        (48 files, no reformatting needed)
mypy          clean        (no issues across 29 source files)
helm          renders OK   (4 templates: deployment, service, hpa, gpu)
terraform     validates    (6 .tf files)
dockerfile    builds       (multi-stage)
next.js       builds OK    (7 routes)
```

Run it all with one command:

```bash
make lint && make test
```

---

## Run it locally (free, no cloud account needed)

### Prerequisites

- Python **3.10+**
- (Optional) Node 18+ for the control-plane UI
- (Optional) Docker for monitoring / Vault stacks

### 1. Clone and install

```bash
git clone <this-repo> foundry
cd foundry

python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

pip install -e ".[dev,data,eval]"
bash scripts/setup.sh
```

### 2. Verify the install

```bash
make lint        # ruff + black + mypy
make test        # 62 unit tests
pytest tests/integration -q   # 2 end-to-end mock pipeline tests
```

### 3. Run the full pipeline end-to-end (mock, CPU-only)

```bash
make data-pipeline     # ingest → filter → synthesize
make train-qlora       # mock QLoRA training (50 steps, CPU)
make eval              # domain QA + refusal suite
make serve             # FastAPI server on http://localhost:8000
```

In another shell:

```bash
curl -X POST http://localhost:8000/generate \
  -H 'Content-Type: application/json' \
  -d '{"prompt": "What is LoRA?", "max_tokens": 64}'
```

### 4. Run on a free Google Colab T4 (real GPU training)

1. Open `notebooks/00_colab_bootstrap.ipynb` in [Google Colab](https://colab.research.google.com).
2. Switch runtime to **T4 GPU** (free tier).
3. Run all cells — mounts Drive, installs deps, checks GPU.
4. Open `notebooks/01_data_exploration.ipynb` → `02_peft_benchmark.ipynb` → `03_evaluation_analysis.ipynb` in order.

Total cost: **$0**.

### 5. Bring up the Control Plane UI

```bash
cd ui
npm install
npm run dev          # http://localhost:3000
```

### 6. Bring up observability (Prometheus + Grafana)

```bash
make monitoring
# Prometheus  → http://localhost:9090
# Grafana     → http://localhost:3001  (admin / admin)
# Dashboards: Training, Inference, System (auto-provisioned)
```

### 7. Bring up Vault (secrets)

```bash
make vault-init
bash vault/init.sh   # seeds HF token, W&B key, DB creds
```

---

## Run it on a server / in production

### Option A — Single GPU server (Lambda, RunPod, your own box)

```bash
ssh user@gpu-host
git clone <repo> foundry && cd foundry

pip install -e ".[train,serve,eval]"
bash scripts/setup.sh

# real training (replace --mock removal in command)
FOUNDRY_REAL=1 bash scripts/run_pipeline.sh

# serve with real vLLM (Linux + CUDA only)
python -m foundry.serving.serve_vllm \
  --config config/vllm_serve.yaml \
  --host 0.0.0.0 --port 8000
```

### Option B — Docker

```bash
docker build -t foundry:latest .
docker run --gpus all -p 8000:8000 \
  -v $(pwd)/outputs:/app/outputs \
  -e HF_TOKEN=$HF_TOKEN \
  foundry:latest python -m foundry.serving.serve_vllm
```

### Option C — Kubernetes (Helm)

```bash
# Local cluster
kind create cluster --config k8s/kind-config.yaml

# Install chart
helm install foundry k8s/foundry/ \
  --set image.tag=latest \
  --set autoscaling.minReplicas=1 \
  --set autoscaling.maxReplicas=4 \
  --set gpu.totalLimit=2

kubectl get pods,svc,hpa
```

### Option D — Cloud (AWS / GCP via Terraform)

```bash
cd infra/terraform
terraform init
terraform validate
terraform plan -var="use_spot=true"   # cost preview
# terraform apply              # uncomment when ready to spend
```

Estimate cost before applying:

```bash
python -m foundry.infrastructure.cost_estimator train \
  --instance aws_g5_xlarge --hours 4 --spot
```

### Option E — Multi-GPU DeepSpeed ZeRO-3

See [`docs/deepspeed_guide.md`](docs/deepspeed_guide.md) — full launch script ships in `scripts/launch_deepspeed.sh`.

---

## Makefile cheat-sheet

| Target | What it does |
|---|---|
| `make setup` | install editable package + seed data |
| `make lint` | ruff + black + mypy |
| `make format` | auto-fix lint/format |
| `make test` | run unit tests |
| `make data-pipeline` | ingest → filter → synthesize |
| `make annotate` | open Streamlit annotation app |
| `make train-qlora` | mock 50-step QLoRA |
| `make train-lora` | mock 50-step LoRA |
| `make benchmark-peft` | LoRA vs QLoRA vs DoRA |
| `make eval` | domain QA + refusal suite |
| `make eval-gate` | full eval gate (blocks promotion on regression) |
| `make serve` | vLLM FastAPI server |
| `make router` | A/B traffic router |
| `make monitoring` | Prometheus + Grafana stack |
| `make vault-init` | Vault dev server |
| `make terraform-validate` | validate IaC without applying |

---

## Project layout

```
foundry/
├── src/foundry/              # 29 .py modules — the platform
│   ├── data/                 # ingest, filter, synthesize, annotate
│   ├── training/             # train_unsloth, checkpoint, benchmark_peft
│   ├── tracking/             # wandb_logger, mlflow_logger
│   ├── eval/                 # domain, eleuther, judge, regression_guard
│   ├── safety/               # prompt_guard, llama_guard, refusal_suite
│   ├── serving/              # serve_vllm, router, triton, gRPC proto
│   ├── infrastructure/       # cost_estimator
│   └── utils/                # config_loader
├── tests/
│   ├── unit/                 # 20 unit test files
│   ├── integration/          # full e2e pipeline test
│   └── fixtures/             # sample_config, sample_data
├── config/                   # 7 YAML/JSON configs
├── notebooks/                # 4 Colab notebooks
├── scripts/                  # 5 shell + python scripts
├── k8s/foundry/              # Helm chart (Chart, values, 4 templates)
├── infra/
│   ├── terraform/            # 6 .tf files
│   └── pulumi/               # Pulumi alternative
├── monitoring/               # Prometheus + Grafana (3 dashboards)
├── vault/                    # Vault dev stack + init
├── ui/                       # Next.js 14 control plane (7 routes)
└── docs/                     # 8 markdown docs + 2 architecture diagrams
```

---

## Why I built this

Most "MLOps" tutorials stop after a single `model.fit()`. Real teams need:

- reproducible data versioning
- safe-by-default fine-tuning that can run on **a free T4**
- evaluation harness with a regression gate before promotion
- A/B + shadow serving with rollback
- observable, alerting infrastructure
- a UI an operator can actually use

I wanted to prove the entire surface area can be assembled with **zero recurring cost** and zero proprietary dependencies. This repo is that proof.

---

## License

[MIT](LICENSE) — use it, fork it, ship it. Attribution appreciated but not required.

Built end-to-end by **the repository author**. Issues and PRs welcome.
