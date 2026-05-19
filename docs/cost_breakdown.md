# Cost Breakdown

| Component | Cost | Notes |
|-----------|------|-------|
| Colab T4 | $0 (free tier) | Primary training path |
| W&B | $0 | Free tier, single user |
| MLflow | $0 | Self-hosted SQLite |
| GitHub Actions | $0 | Public repo minutes |
| MinIO / S3 | $0 local | Production: ~$5/mo |
| g5.xlarge spot | ~$0.50–1.50/hr | Terraform coded, not applied |
| GPT-4 judge | ~$5–10/run | Mock by default |
| Vercel UI | $0 | Hobby tier |

**Total to prove the platform on Colab: $0**
