export default function MetricsPage() {
  const grafanaUrl = process.env.NEXT_PUBLIC_GRAFANA_URL || "http://localhost:3000";
  return (
    <div>
      <h1 className="text-xl font-mono mb-6">Metrics</h1>
      <div className="card">
        <iframe
          src={`${grafanaUrl}/d/foundry`}
          className="w-full h-[600px] border-0 bg-black rounded"
          title="Grafana"
        />
        <p className="text-xs text-gray-500 mt-2 font-mono">
          Start stack: docker compose -f monitoring/docker-compose.yml up
        </p>
      </div>
    </div>
  );
}
