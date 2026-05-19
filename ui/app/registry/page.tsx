import { mockRegistry, mlflowUiUrl } from "@/lib/api";

export default function RegistryPage() {
  return (
    <div>
      <h1 className="text-xl font-mono mb-6">Model Registry</h1>
      <p className="text-sm text-gray-500 mb-4">
        MLflow UI:{" "}
        <a href={mlflowUiUrl()} className="text-foundry-accent hover:underline">
          {mlflowUiUrl()}
        </a>
      </p>
      <table className="w-full text-sm font-mono border border-foundry-border">
        <thead className="bg-foundry-card text-gray-400">
          <tr>
            <th className="text-left p-2">Model</th>
            <th className="text-left p-2">Version</th>
            <th className="text-left p-2">Stage</th>
            <th className="text-left p-2">Actions</th>
          </tr>
        </thead>
        <tbody>
          {mockRegistry.map((m, i) => (
            <tr key={i} className="border-t border-foundry-border">
              <td className="p-2">{m.name}</td>
              <td className="p-2">v{m.version}</td>
              <td className="p-2">
                <StageBadge stage={m.stage} />
              </td>
              <td className="p-2">
                {m.stage === "Staging" && (
                  <button className="text-foundry-accent text-xs">Promote</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function StageBadge({ stage }: { stage: string }) {
  const cls =
    stage === "Production"
      ? "badge-green"
      : stage === "Staging"
        ? "badge-yellow"
        : "badge-red";
  return <span className={cls}>{stage}</span>;
}
