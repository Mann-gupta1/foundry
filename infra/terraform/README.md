# Terraform (coded, not applied)

```bash
cd infra/terraform
terraform init -backend=false
terraform validate
terraform plan  # requires AWS credentials; shows estimated resources
```

**Do not apply** without an AWS account and cost review. Estimated GPU training: ~$1–3/hr (g5.xlarge spot).
