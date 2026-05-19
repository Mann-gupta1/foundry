import { mockExperiments, mockRegistry } from "@/lib/api";

export default function OverviewPage() {
  const active = mockExperiments.filter((e) => e.status === "running").length;
  const production = mockRegistry.find((m) => m.stage === "Production");

  return (
    <>
      <h1 className="text-xl font-mono mb-6">Overview</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <StatCard title="Active runs" value={String(active)} status="warn" />
        <StatCard
          title="Production model"
          value={production ? `v${production.version}` : "—"}
          status="ok"
        />
        <StatCard title="Recent alerts" value="0" status="ok" />
      </div>
    </>
  );
}

function StatCard({
  title,
  value,
  status,
}: {
  title: string;
  value: string;
  status: "ok" | "warn" | "danger";
}) {
  const badge =
    status === "ok" ? "badge-green" : status === "warn" ? "badge-yellow" : "badge-red";
  return (
    <div className="card">
      <p className="text-gray-500 text-xs font-mono mb-1">{title}</p>
      <p className="text-2xl font-mono">{value}</p>
      <span className={`${badge} mt-2 inline-block`}>{status}</span>
    </div>
  );
}
