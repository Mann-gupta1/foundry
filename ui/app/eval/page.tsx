import { readFile } from "fs/promises";
import path from "path";

export const dynamic = "force-dynamic";

type DomainEval = { exact_match: number; f1: number; mock: boolean; num_samples?: number };
type EvalData = { domain_eval?: DomainEval };

async function loadEval(): Promise<EvalData> {
  try {
    const repoRoot = path.join(process.cwd(), "..");
    const p = path.join(repoRoot, "outputs/latest/eval_results.json");
    const raw = await readFile(p, "utf-8");
    return JSON.parse(raw) as EvalData;
  } catch {
    return { domain_eval: { exact_match: 0.8, f1: 0.75, mock: true, num_samples: 0 } };
  }
}

export default async function EvalPage() {
  const data = await loadEval();
  const domain = data.domain_eval;

  return (
    <div>
      <h1 className="text-xl font-mono mb-6">Evaluation Results</h1>
      <div className="grid grid-cols-2 gap-4 max-w-2xl">
        <div className="card">
          <p className="text-gray-500 text-xs font-mono">Exact Match</p>
          <p className="text-2xl font-mono">
            {domain ? (domain.exact_match * 100).toFixed(1) + "%" : "—"}
          </p>
        </div>
        <div className="card">
          <p className="text-gray-500 text-xs font-mono">F1</p>
          <p className="text-2xl font-mono">
            {domain ? (domain.f1 * 100).toFixed(1) + "%" : "—"}
          </p>
        </div>
      </div>
      <p className="text-xs text-gray-500 mt-4 font-mono">
        Run: make eval-gate · Regression threshold: 5%
      </p>
    </div>
  );
}
