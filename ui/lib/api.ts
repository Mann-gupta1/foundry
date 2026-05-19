const ROUTER_URL = process.env.NEXT_PUBLIC_ROUTER_URL || "http://127.0.0.1:8080";
const MLFLOW_URL = process.env.NEXT_PUBLIC_MLFLOW_URL || "http://127.0.0.1:5000";

export async function fetchRouterConfig() {
  const res = await fetch(`${ROUTER_URL}/config`, { cache: "no-store" });
  if (!res.ok) return null;
  return res.json();
}

export async function patchRouterConfig(patch: Record<string, unknown>) {
  const res = await fetch(`${ROUTER_URL}/config`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
  return res.json();
}

export async function fetchEvalResults() {
  const res = await fetch("/api/eval", { cache: "no-store" });
  if (!res.ok) return null;
  return res.json();
}

export function mlflowUiUrl() {
  return MLFLOW_URL;
}

export const mockExperiments = [
  { id: "a1b2c3d4", method: "qlora", status: "completed", gpuHours: 0.4, bestLoss: 0.52 },
  { id: "e5f6g7h8", method: "lora", status: "running", gpuHours: 0.1, bestLoss: 0.71 },
  { id: "i9j0k1l2", method: "dora", status: "failed", gpuHours: 0.2, bestLoss: null },
];

export const mockRegistry = [
  { name: "foundry-llm", version: 3, stage: "Production" },
  { name: "foundry-llm", version: 2, stage: "Staging" },
  { name: "foundry-llm", version: 1, stage: "Archived" },
];
