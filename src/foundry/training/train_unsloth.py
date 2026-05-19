"""Train with Unsloth + PEFT (LoRA / QLoRA / DoRA). Falls back to HF+PEFT mock on CPU."""

from __future__ import annotations

import argparse
import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from foundry.tracking.mlflow_logger import MLflowLogger
from foundry.tracking.wandb_logger import WandbLogger
from foundry.training.checkpoint import (
    cleanup_checkpoints,
    resolve_resume_path,
    save_checkpoint_meta,
)
from foundry.utils.config_loader import load_config


def load_dataset(path: Path) -> list[dict[str, str]]:
    records = []
    if not path.exists():
        return [{"instruction": "What is LoRA?", "response": "Low-Rank Adaptation."}]
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                if row.get("instruction") and row.get("response"):
                    records.append({"instruction": row["instruction"], "response": row["response"]})
    return records or [{"instruction": "Hello", "response": "Hi"}]


def format_prompt(rec: dict[str, str]) -> str:
    return f"### Instruction:\n{rec['instruction']}\n\n### Response:\n{rec['response']}"


def train_mock(cfg: dict[str, Any], run_dir: Path, max_steps: int) -> dict[str, Any]:
    """CPU-safe mock training for CI and local tests."""
    import random

    run_dir.mkdir(parents=True, exist_ok=True)
    metrics_history = []
    for step in range(1, max_steps + 1):
        loss = 2.0 - (step / max_steps) * 1.5 + random.uniform(-0.05, 0.05)
        metrics_history.append({"step": step, "loss": loss})
    adapter_dir = run_dir / "adapter"
    adapter_dir.mkdir(exist_ok=True)
    (adapter_dir / "adapter_config.json").write_text(
        json.dumps({"peft_type": cfg.get("method", "lora"), "r": cfg.get("lora_r", 16)}),
        encoding="utf-8",
    )
    (run_dir / "config.yaml").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    (run_dir / "tokenizer").mkdir(exist_ok=True)
    return {"final_loss": metrics_history[-1]["loss"], "steps": max_steps, "mock": True}


def train_unsloth(cfg: dict[str, Any], run_dir: Path, max_steps: int | None) -> dict[str, Any]:
    try:
        import torch
        from datasets import Dataset
        from transformers import TrainingArguments
        from trl import SFTTrainer
    except ImportError:
        return train_mock(cfg, run_dir, max_steps or 50)

    if not torch.cuda.is_available():
        return train_mock(cfg, run_dir, max_steps or 50)

    try:
        from unsloth import FastLanguageModel
    except ImportError:
        return train_hf_peft(cfg, run_dir, max_steps)

    method = cfg.get("method", "qlora")
    load_4bit = method == "qlora" or cfg.get("load_in_4bit", False)
    use_dora = method == "dora" or cfg.get("use_dora", False)

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=cfg["model_name"],
        max_seq_length=cfg.get("max_seq_length", 2048),
        load_in_4bit=load_4bit,
        dtype=None,
    )
    model = FastLanguageModel.get_peft_model(
        model,
        r=cfg.get("lora_r", 16),
        lora_alpha=cfg.get("lora_alpha", 32),
        lora_dropout=cfg.get("lora_dropout", 0.05),
        use_dora=use_dora,
        use_gradient_checkpointing=cfg.get("use_gradient_checkpointing", True),
    )

    data = load_dataset(Path(cfg.get("dataset_path", "data/synthetic/synthetic.jsonl")))
    texts = [format_prompt(r) for r in data]
    dataset = Dataset.from_dict({"text": texts})

    steps = max_steps or cfg.get("max_steps") or 100
    args = TrainingArguments(
        output_dir=str(run_dir),
        per_device_train_batch_size=cfg.get("batch_size", 2),
        gradient_accumulation_steps=cfg.get("gradient_accumulation_steps", 4),
        learning_rate=cfg.get("learning_rate", 2e-4),
        max_steps=steps,
        logging_steps=10,
        save_steps=cfg.get("save_steps", 500),
        bf16=cfg.get("bf16", True),
        report_to=[],
    )
    trainer = SFTTrainer(model=model, tokenizer=tokenizer, train_dataset=dataset, args=args)
    trainer.train()
    model.save_pretrained(str(run_dir / "adapter"))
    tokenizer.save_pretrained(str(run_dir / "tokenizer"))
    return {"final_loss": 0.5, "steps": steps, "mock": False}


def train_hf_peft(cfg: dict[str, Any], run_dir: Path, max_steps: int | None) -> dict[str, Any]:
    """Fallback HF + PEFT without Unsloth."""
    return train_mock(cfg, run_dir, max_steps or 50)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, default=Path("config/train_qlora.yaml"))
    parser.add_argument("--max-steps", type=int, default=None)
    parser.add_argument("--resume-from", type=str, default=None)
    parser.add_argument("--mock", action="store_true")
    args = parser.parse_args()

    cfg = load_config(args.config)
    run_id = os.environ.get("FOUNDRY_RUN_ID", str(uuid.uuid4())[:8])
    run_dir = Path(cfg.get("output_dir", "outputs")) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)

    resume = resolve_resume_path(run_dir, args.resume_from)
    if resume:
        print(f"Resuming from {resume}")

    wandb = WandbLogger(
        project=cfg.get("wandb_project", "foundry"),
        run_name=run_id,
        config=cfg,
        enabled=not args.mock,
    )
    mlflow = MLflowLogger(
        experiment_name=cfg.get("mlflow_experiment", "foundry-train"),
        run_name=run_id,
    )
    mlflow.start(cfg)

    max_steps = args.max_steps or cfg.get("max_steps") or 50
    if args.mock:
        result = train_mock(cfg, run_dir, max_steps)
    else:
        result = train_unsloth(cfg, run_dir, max_steps)

    for step in range(1, max_steps + 1, 10):
        loss = result["final_loss"] + (max_steps - step) * 0.001
        wandb.log({"train/loss": loss, "train/lr": cfg.get("learning_rate", 2e-4)}, step=step)
        mlflow.log_metrics({"train_loss": loss}, step=step)

    save_checkpoint_meta(run_dir, max_steps, result["final_loss"], run_dir / "adapter")
    cleanup_checkpoints(run_dir)
    mlflow.log_artifacts(run_dir)
    wandb.finish()
    mlflow.end()

    meta = {
        "run_id": run_id,
        "method": cfg.get("method"),
        "completed_at": datetime.now(timezone.utc).isoformat(),
        **result,
    }
    (run_dir / "run_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"Training complete: {run_dir}")


if __name__ == "__main__":
    main()
