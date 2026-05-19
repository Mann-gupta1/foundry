# Secrets Management

## Local: Vault

```bash
make vault-init
export VAULT_ADDR=http://127.0.0.1:8200
export VAULT_TOKEN=root
```

Policy: [vault/policy.hcl](../vault/policy.hcl)

## Production: AWS Secrets Manager

```python
import boto3
client = boto3.client("secretsmanager", region_name="us-east-1")
secret = client.get_secret_value(SecretId="foundry/hf-token")
```

Rotation: rotate HF tokens every 90 days; document in runbook.
