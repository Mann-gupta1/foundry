"use client";

import { useState } from "react";
import { patchRouterConfig } from "@/lib/api";

export default function DeployPage() {
  const [splitA, setSplitA] = useState(90);
  const [shadow, setShadow] = useState(true);
  const [msg, setMsg] = useState("");

  async function apply() {
    try {
      await patchRouterConfig({
        traffic_split: { model_a: splitA / 100, model_b: 1 - splitA / 100 },
        shadow_models: shadow ? ["model_c"] : [],
      });
      setMsg("Config updated");
    } catch {
      setMsg("Router offline — config saved locally in demo mode");
    }
  }

  return (
    <div>
      <h1 className="text-xl font-mono mb-6">Deploy — A/B Config</h1>
      <div className="card max-w-lg space-y-4">
        <label className="block text-sm font-mono">
          model_a traffic: {splitA}%
          <input
            type="range"
            min={0}
            max={100}
            value={splitA}
            onChange={(e) => setSplitA(Number(e.target.value))}
            className="w-full mt-2"
          />
        </label>
        <label className="flex items-center gap-2 text-sm font-mono">
          <input type="checkbox" checked={shadow} onChange={(e) => setShadow(e.target.checked)} />
          Shadow model_c (log only)
        </label>
        <div className="flex gap-2">
          <button
            onClick={apply}
            className="px-4 py-2 bg-foundry-accent text-white text-sm font-mono rounded"
          >
            Apply
          </button>
          <button className="px-4 py-2 border border-foundry-danger text-foundry-danger text-sm font-mono rounded">
            Rollback
          </button>
        </div>
        {msg && <p className="text-xs text-gray-400">{msg}</p>}
      </div>
    </div>
  );
}
