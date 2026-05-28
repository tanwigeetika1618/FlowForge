import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getStats, getWorkflows, DashboardStats, Workflow } from "../api/client";

const STATUS_COLORS: Record<string, string> = {
  draft: "bg-slate-500",
  pending_approval: "bg-amber-500",
  approved: "bg-blue-500",
  running: "bg-indigo-500 animate-pulse",
  completed: "bg-emerald-500",
  failed: "bg-red-500",
  cancelled: "bg-slate-400",
};

function StatCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="bg-slate-800/50 border border-slate-700/50 rounded-2xl p-6 hover:border-slate-600/50 transition-all">
      <p className="text-sm text-slate-400 mb-1">{label}</p>
      <p className={`text-3xl font-bold ${color}`}>{value}</p>
    </div>
  );
}

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([getStats(), getWorkflows()])
      .then(([statsRes, wfRes]) => {
        setStats(statsRes.data);
        setWorkflows(wfRes.data.results || (wfRes.data as any));
      })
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
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">Dashboard</h1>
          <p className="text-slate-400 mt-1">Your automation workflows at a glance</p>
        </div>
        <Link
          to="/new"
          className="bg-indigo-600 hover:bg-indigo-500 px-5 py-2.5 rounded-xl font-medium transition-all shadow-lg shadow-indigo-500/20 hover:shadow-indigo-500/40"
        >
          + New Workflow
        </Link>
      </div>

      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-8">
          <StatCard label="Total Workflows" value={stats.total_workflows} color="text-white" />
          <StatCard label="Active" value={stats.active_workflows} color="text-indigo-400" />
          <StatCard label="Executions" value={stats.total_executions} color="text-slate-300" />
          <StatCard label="Successful" value={stats.successful_executions} color="text-emerald-400" />
          <StatCard label="Failed" value={stats.failed_executions} color="text-red-400" />
        </div>
      )}

      <h2 className="text-xl font-semibold mb-4">Recent Workflows</h2>
      {workflows.length === 0 ? (
        <div className="bg-slate-800/30 border border-slate-700/50 rounded-2xl p-12 text-center">
          <p className="text-slate-400 text-lg mb-4">No workflows yet</p>
          <Link
            to="/new"
            className="text-indigo-400 hover:text-indigo-300 font-medium"
          >
            Create your first workflow →
          </Link>
        </div>
      ) : (
        <div className="grid gap-3">
          {workflows.map((wf) => (
            <Link
              key={wf.id}
              to={`/workflow/${wf.id}`}
              className="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5 hover:border-indigo-500/50 hover:bg-slate-800/80 transition-all group"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-4">
                  <div className={`w-2.5 h-2.5 rounded-full ${STATUS_COLORS[wf.status] || "bg-slate-500"}`} />
                  <div>
                    <h3 className="font-semibold group-hover:text-indigo-400 transition-colors">
                      {wf.name}
                    </h3>
                    <p className="text-sm text-slate-400 mt-0.5 line-clamp-1">
                      {wf.description}
                    </p>
                  </div>
                </div>
                <div className="flex items-center gap-4 text-sm text-slate-500">
                  <span>{wf.step_count || wf.steps?.length || 0} steps</span>
                  <span>{new Date(wf.created_at).toLocaleDateString()}</span>
                  {wf.is_destructive && (
                    <span className="text-amber-400 text-xs bg-amber-400/10 px-2 py-0.5 rounded-full">
                      destructive
                    </span>
                  )}
                  <span className="text-xs px-2 py-0.5 rounded-full bg-slate-700">
                    {wf.status.replace("_", " ")}
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
