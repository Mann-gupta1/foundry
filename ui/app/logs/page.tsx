"use client";

import { useEffect, useState } from "react";

export default function LogsPage() {
  const [lines, setLines] = useState<string[]>([]);

  useEffect(() => {
    const es = new EventSource("/api/logs");
    es.onmessage = (e) => {
      setLines((prev) => [...prev.slice(-200), e.data]);
    };
    es.onerror = () => {
      setLines((prev) => [
        ...prev,
        `[${new Date().toISOString()}] demo: foundry serve mock ready`,
      ]);
      es.close();
    };
    return () => es.close();
  }, []);

  return (
    <div>
      <h1 className="text-xl font-mono mb-6">System Logs</h1>
      <pre className="card h-[500px] overflow-auto text-xs font-mono text-green-400 bg-black/50 p-4">
        {lines.length ? lines.join("\n") : "Waiting for log stream…"}
      </pre>
    </div>
  );
}
