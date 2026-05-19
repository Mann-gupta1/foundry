# Spot Instance Training

1. Launch spot GPU via `infra/terraform/gpu.tf` (`use_spot = true`).
2. Checkpoint every 500 steps to S3 (`outputs/` synced).
3. On preemption, resume: `python -m foundry.training.train_unsloth --resume-from outputs/{run_id}/adapter`.

Colab equivalent: save adapters to Google Drive and use `--resume-from`.
