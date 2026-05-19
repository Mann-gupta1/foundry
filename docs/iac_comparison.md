# Terraform vs Pulumi

| | Terraform | Pulumi |
|---|-----------|--------|
| Language | HCL | Python/TS/Go |
| Foundry status | Full `infra/terraform/` | Comparison doc only |
| CI | `terraform validate` | Optional |

Both define VPC, GPU instances, S3, ECR, EKS. Use Terraform for this repo's validated path.
