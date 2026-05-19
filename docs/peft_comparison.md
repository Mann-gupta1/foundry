# PEFT Comparison

Run on Colab T4 after `make benchmark-peft`:

```bash
python -m foundry.training.benchmark_peft --max-steps 30
```

Results are written to `results/peft_comparison.json`. Example mock output:

| Method | Final Loss | Time (s) | Peak GPU (GB) |
|--------|------------|----------|---------------|
| lora   | ~0.55      | ~2       | TBD on GPU    |
| qlora  | ~0.52      | ~2       | TBD on GPU    |
| dora   | ~0.54      | ~2       | TBD on GPU    |

Replace with real numbers after your first Colab run.
