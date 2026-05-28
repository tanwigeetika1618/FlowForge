import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getExecutions, Execution } from "../api/client";

const STATUS_COLORS: Record<string, string> = {
  queued: "bg-slate-500",
  running: "bg-indigo-500 animate-pulse",
  completed: "bg-emerald-500",
  failed: "bg-red-500",
  cancelled: "bg-slate-400",
};

export default function Executions() {
  const [executions, setExecutions] = useState<Execution[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getExecutions()
      .then((res) => setExecutions(res.data.results || (res.data as any)))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-3xl font-bold mb-2">Executions</h1>
      <p className="text-slate-400 mb-8">History of all workflow runs</p>

      {executions.length === 0 ? (
        <div className="bg-slate-800/30 border border-slate-700/50 rounded-2xl p-12 text-center">
          <p className="text-slate-400 text-lg">No executions yet</p>
          <p className="text-slate-500 text-sm mt-2">
            Create and run a workflow to see execution history here.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {executions.map((exec) => (
            <Link
              key={exec.id}
              to={`/workflow/${exec.workflow}`}
              className="block bg-slate-800/50 border border-slate-700/50 rounded-xl p-5 hover:border-indigo-500/50 transition-all"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`w-2.5 h-2.5 rounded-full ${STATUS_COLORS[exec.status] || "bg-slate-500"}`} />
                  <div>
                    <h3 className="font-semibold">{exec.workflow_name}</h3>
                    <p className="text-xs text-slate-500 mt-0.5">
                      Triggered: {exec.triggered_by}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-4 text-sm">
                  <span className={`capitalize ${
                    exec.status === "completed" ? "text-emerald-400" : exec.status === "failed" ? "text-red-400" : "text-slate-400"
                  }`}>
                    {exec.status}
                  </span>
                  {exec.started_at && (
                    <span className="text-slate-500 text-xs">
                      {new Date(exec.started_at).toLocaleString()}
                    </span>
                  )}
                  {exec.step_results && (
                    <span className="text-xs text-slate-500">
                      {exec.step_results.filter((s) => s.status === "completed").length}/
                      {exec.step_results.length} steps
                    </span>
                  )}
                </div>
              </div>
              {exec.error && (
                <p className="mt-2 text-xs text-red-400 bg-red-500/10 rounded-lg px-3 py-2">
                  {exec.error}
                </p>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
