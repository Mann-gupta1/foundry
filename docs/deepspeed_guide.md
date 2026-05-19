# DeepSpeed ZeRO-3 Multi-GPU Guide

Foundry ships `config/deepspeed_zero3.json` and `scripts/launch_deepspeed.sh` as **coded, not run** for the production multi-GPU path.

## When you need it

| Scenario | Use ZeRO-3? |
|---|---|
| Adapter (LoRA/QLoRA/DoRA) on one GPU | No — Unsloth handles it |
| Full fine-tune 7B+ on one A100/H100 | Maybe (ZeRO-2 / activation checkpointing first) |
| Full fine-tune 13B+ across multiple GPUs | Yes |
| Training a 70B+ model | Yes — with CPU/NVMe offload |

## Cost estimate (mid-2025)

| Cloud | Instance | GPUs | Spot $/hr | On-Demand $/hr |
|---|---|---:|---:|---:|
| AWS | `p4d.24xlarge` | 8 × A100 40GB | ~$9.83 | $32.77 |
| AWS | `p5.48xlarge` | 8 × H100 80GB | ~$30 | $98.32 |
| GCP | `a2-highgpu-8g` | 8 × A100 40GB | ~$8.82 | $29.39 |
| Lambda | A100 80GB | 1 | $1.29 | $1.29 |

Run `python -m foundry.infrastructure.cost_estimator train --instance aws_p4d_24xlarge --hours 4 --spot` for a fresh estimate.

## Validate config without running

```bash
python -c "import json; json.load(open('config/deepspeed_zero3.json')); print('OK')"
bash -n scripts/launch_deepspeed.sh
```

## Launch (when you have GPUs)

```bash
deepspeed --num_gpus 8 \
  src/foundry/training/train_unsloth.py \
  --config config/train_qlora.yaml \
  --deepspeed config/deepspeed_zero3.json
```

## ZeRO-3 stages

| Stage | What is partitioned | Memory savings |
|---|---|---|
| 1 | Optimizer states | ~4× |
| 2 | + Gradients | ~8× |
| 3 | + Parameters | linear with GPU count |

Foundry's config uses Stage 3 with CPU offload for optimizer and parameters, suitable for 13B+ on 8× A100 40GB.

## Resume from spot preemption

Spot instances can be reclaimed at any time. Pair ZeRO-3 with:

- `--save-steps 500` in training args
- `--resume-from outputs/{run_id}/adapter`
- Sync `outputs/` to S3 every checkpoint (script can `aws s3 sync` on save hook)

See `docs/spot_training.md` for the broader spot workflow.

## References

- [DeepSpeed ZeRO docs](https://www.deepspeed.ai/tutorials/zero/)
- [HF Accelerate + DeepSpeed integration](https://huggingface.co/docs/accelerate/usage_guides/deepspeed)
- Run `bash scripts/launch_deepspeed.sh` for syntax-checked dry run
