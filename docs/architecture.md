# Foundry Architecture

## Layers

1. **Data** — ingest, filter, synthesize, annotate, DVC
2. **Training** — Unsloth + LoRA/QLoRA/DoRA, W&B, MLflow
3. **Eval & Safety** — lm-eval, domain QA, judge, regression guard, Llama Guard
4. **Registry & Serving** — MLflow stages, vLLM, A/B router, Triton (coded)
5. **DevOps** — GitHub Actions, Terraform (validate), Helm, Prometheus/Grafana, Vault
6. **Control Plane** — Next.js UI

## Key decisions

- **Unsloth** over raw HF for 2–5× training speed on Colab T4
- **QLoRA** as default (4-bit NF4, r=64) for 15GB VRAM
- **vLLM** over Triton for primary LLM serving; Triton for multi-backend production
- **MLflow + W&B** — registry/artifacts vs real-time metrics
- **Mock modes** everywhere for CI and CPU-only demos

See root [README.md](../README.md) for the full diagram.
