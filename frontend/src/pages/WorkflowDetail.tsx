import React, { useEffect, useState, useCallback } from "react";
import { useParams, useNavigate } from "react-router-dom";
import {
  getWorkflow,
  generateCode,
  approveWorkflow,
  executeWorkflow,
  deleteWorkflow,
  Workflow,
  Execution,
} from "../api/client";

const STEP_TYPE_LABELS: Record<string, { label: string; color: string }> = {
  python: { label: "Python", color: "bg-blue-500/20 text-blue-400" },
  ansible: { label: "Ansible", color: "bg-red-500/20 text-red-400" },
  shell: { label: "Shell", color: "bg-green-500/20 text-green-400" },
};

const STATUS_STYLES: Record<string, string> = {
  pending: "text-slate-400",
  running: "text-indigo-400 animate-pulse",
  completed: "text-emerald-400",
  failed: "text-red-400",
  skipped: "text-slate-500",
};

export default function WorkflowDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [workflow, setWorkflow] = useState<Workflow | null>(null);
  const [execution, setExecution] = useState<Execution | null>(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState("");
  const [error, setError] = useState("");

  const load = useCallback(() => {
    if (!id) return;
    getWorkflow(id)
      .then((res) => setWorkflow(res.data))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => { load(); }, [load]);

  const handleAction = async (action: string) => {
    if (!id) return;
    setActionLoading(action);
    setError("");
    try {
      if (action === "generate") {
        const res = await generateCode(id);
        setWorkflow(res.data);
      } else if (action === "approve") {
        const res = await approveWorkflow(id);
        setWorkflow(res.data);
      } else if (action === "execute") {
        const res = await executeWorkflow(id);
        setExecution(res.data);
        load();
      } else if (action === "delete") {
        await deleteWorkflow(id);
        navigate("/");
      }
    } catch (err: any) {
      setError(err.response?.data?.error || `${action} failed`);
    } finally {
      setActionLoading("");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!workflow) {
    return <p className="text-slate-400">Workflow not found.</p>;
  }

  const canGenerate = workflow.status === "draft";
  const canApprove = workflow.status === "pending_approval";
  const canExecute = ["approved", "completed", "failed"].includes(workflow.status);

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex items-start justify-between mb-6">
        <div>
          <h1 className="text-3xl font-bold">{workflow.name}</h1>
          <p className="text-slate-400 mt-1">{workflow.description}</p>
          <div className="flex items-center gap-3 mt-3">
            <span className="text-xs px-3 py-1 rounded-full bg-slate-700 capitalize">
              {workflow.status.replace("_", " ")}
            </span>
            {workflow.schedule && (
              <span className="text-xs px-3 py-1 rounded-full bg-indigo-500/20 text-indigo-400">
                {workflow.schedule}
              </span>
            )}
            {workflow.is_destructive && (
              <span className="text-xs px-3 py-1 rounded-full bg-amber-500/20 text-amber-400">
                Contains destructive actions
              </span>
            )}
          </div>
        </div>
      </div>

      {error && (
        <div className="mb-6 bg-red-500/10 border border-red-500/30 rounded-xl p-4 text-red-400 text-sm">
          {error}
        </div>
      )}

      <div className="flex gap-3 mb-8">
        {canGenerate && (
          <button
            onClick={() => handleAction("generate")}
            disabled={!!actionLoading}
            className="bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 px-5 py-2.5 rounded-xl font-medium transition-all"
          >
            {actionLoading === "generate" ? "Generating..." : "Generate Code"}
          </button>
        )}
        {canApprove && (
          <button
            onClick={() => handleAction("approve")}
            disabled={!!actionLoading}
            className="bg-emerald-600 hover:bg-emerald-500 disabled:bg-slate-700 px-5 py-2.5 rounded-xl font-medium transition-all"
          >
            {actionLoading === "approve" ? "Approving..." : "Approve Workflow"}
          </button>
        )}
        {canExecute && (
          <button
            onClick={() => handleAction("execute")}
            disabled={!!actionLoading}
            className="bg-purple-600 hover:bg-purple-500 disabled:bg-slate-700 px-5 py-2.5 rounded-xl font-medium transition-all"
          >
            {actionLoading === "execute" ? "Running..." : "Execute Workflow"}
          </button>
        )}
        <button
          onClick={() => handleAction("delete")}
          disabled={!!actionLoading}
          className="bg-red-600/20 hover:bg-red-600/40 text-red-400 px-5 py-2.5 rounded-xl font-medium transition-all ml-auto"
        >
          Delete
        </button>
      </div>

      <h2 className="text-xl font-semibold mb-4">
        Steps ({workflow.steps.length})
      </h2>
      <div className="space-y-3">
        {workflow.steps.map((step, i) => {
          const typeInfo = STEP_TYPE_LABELS[step.step_type] || { label: step.step_type, color: "bg-slate-700 text-slate-300" };
          return (
            <div
              key={step.id}
              className="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center gap-3">
                  <span className="w-7 h-7 bg-slate-700 rounded-lg flex items-center justify-center text-xs font-bold">
                    {step.order}
                  </span>
                  <h3 className="font-semibold">{step.name}</h3>
                  <span className={`text-xs px-2 py-0.5 rounded-full ${typeInfo.color}`}>
                    {typeInfo.label}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  {step.is_destructive && (
                    <span className="text-xs text-amber-400">Destructive</span>
                  )}
                  <span className={`text-xs font-medium ${STATUS_STYLES[step.status] || ""}`}>
                    {step.status}
                  </span>
                </div>
              </div>
              <p className="text-sm text-slate-400 mb-3">{step.description}</p>
              {step.action && workflow.status !== "draft" && (
                <details className="group">
                  <summary className="text-xs text-indigo-400 cursor-pointer hover:text-indigo-300">
                    View generated code
                  </summary>
                  <pre className="mt-2 bg-slate-900 rounded-lg p-4 text-xs text-slate-300 overflow-x-auto max-h-64 overflow-y-auto">
                    {step.action}
                  </pre>
                </details>
              )}
            </div>
          );
        })}
      </div>

      {execution && (
        <div className="mt-8">
          <h2 className="text-xl font-semibold mb-4">Latest Execution</h2>
          <div className="bg-slate-800/50 border border-slate-700/50 rounded-xl p-5">
            <div className="flex items-center gap-3 mb-3">
              <span className={`font-medium capitalize ${
                execution.status === "completed" ? "text-emerald-400" : "text-red-400"
              }`}>
                {execution.status}
              </span>
              {execution.started_at && (
                <span className="text-xs text-slate-500">
                  {new Date(execution.started_at).toLocaleString()}
                </span>
              )}
            </div>
            {execution.output && (
              <pre className="bg-slate-900 rounded-lg p-4 text-xs text-slate-300 overflow-x-auto max-h-96 overflow-y-auto whitespace-pre-wrap">
                {execution.output}
              </pre>
            )}
            {execution.error && (
              <pre className="mt-2 bg-red-500/10 border border-red-500/20 rounded-lg p-4 text-xs text-red-400 overflow-x-auto">
                {execution.error}
              </pre>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
