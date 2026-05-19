#!/usr/bin/env bash
# Bootstrap a Vault dev server: unseal, write policy, seed initial secrets.
# Vault dev mode runs unsealed already, but this script idempotently sets up
# Foundry policies and secrets so apps can read HF tokens etc.
set -euo pipefail

VAULT_ADDR="${VAULT_ADDR:-http://127.0.0.1:8200}"
VAULT_TOKEN="${VAULT_TOKEN:-root}"
export VAULT_ADDR VAULT_TOKEN

echo "==> Waiting for Vault at $VAULT_ADDR ..."
for _ in $(seq 1 30); do
  if curl -fsS "$VAULT_ADDR/v1/sys/health" >/dev/null 2>&1; then
    break
  fi
  sleep 1
done

if ! command -v vault >/dev/null 2>&1; then
  echo "vault CLI not installed; falling back to curl"
  curl -fsS --header "X-Vault-Token: $VAULT_TOKEN" \
    "$VAULT_ADDR/v1/sys/policies/acl/foundry-app" \
    -X PUT -d "$(cat <<JSON
{"policy":"$(sed -e 's/"/\\\\\"/g' -e ':a;N;$!ba;s/\n/\\\\n/g' vault/policy.hcl)"}
JSON
)" || echo "  (policy write skipped)"
  curl -fsS --header "X-Vault-Token: $VAULT_TOKEN" \
    "$VAULT_ADDR/v1/secret/data/foundry/hf-token" \
    -X POST -d '{"data":{"token":"hf_placeholder_replace_me"}}' || true
  echo "==> Done (curl mode)"
  exit 0
fi

echo "==> Writing foundry-app policy ..."
vault policy write foundry-app vault/policy.hcl

echo "==> Enabling KV v2 at secret/ ..."
vault secrets enable -path=secret kv-v2 2>/dev/null || true

echo "==> Seeding initial secrets ..."
vault kv put secret/foundry/hf-token token="${HF_TOKEN:-hf_placeholder_replace_me}"
vault kv put secret/foundry/wandb api_key="${WANDB_API_KEY:-replace_me}"
vault kv put secret/foundry/db user=foundry password=foundry_local

echo "==> Done. Read example:"
echo "    vault kv get secret/foundry/hf-token"
