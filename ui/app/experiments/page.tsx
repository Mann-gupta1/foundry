import { mockExperiments } from "@/lib/api";

export default function ExperimentsPage() {
  return (
    <div>
      <h1 className="text-xl font-mono mb-6">Experiments</h1>
      <p className="text-sm text-gray-500 mb-4">
        <a
          href="https://wandb.ai"
          target="_blank"
          rel="noreferrer"
          className="text-foundry-accent hover:underline"
        >
          Open W&B project →
        </a>
      </p>
      <table className="w-full text-sm font-mono border border-foundry-border">
        <thead className="bg-foundry-card text-gray-400">
          <tr>
            <th className="text-left p-2">Run ID</th>
            <th className="text-left p-2">Method</th>
            <th className="text-left p-2">Status</th>
            <th className="text-left p-2">GPU hrs</th>
            <th className="text-left p-2">Best loss</th>
          </tr>
        </thead>
        <tbody>
          {mockExperiments.map((e) => (
            <tr key={e.id} className="border-t border-foundry-border">
              <td className="p-2">{e.id}</td>
              <td className="p-2">{e.method}</td>
              <td className="p-2">
                <StatusBadge status={e.status} />
              </td>
              <td className="p-2">{e.gpuHours}</td>
              <td className="p-2">{e.bestLoss ?? "—"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const cls =
    status === "completed"
      ? "badge-green"
      : status === "running"
        ? "badge-yellow"
        : "badge-red";
  return <span className={cls}>{status}</span>;
}
