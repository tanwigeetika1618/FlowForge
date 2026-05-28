import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { createWorkflow } from "../api/client";

const EXAMPLES = [
  "Every Friday at 6pm, backup the production database to S3, run a security scan on the server, and send a summary report to Slack.",
  "When a new PR is merged, run the test suite, build the Docker image, push to ECR, and deploy to the staging K8s cluster.",
  "Every morning at 9am, check disk usage on all web servers. If any server is above 85%, clean up old logs and send an alert email.",
  "Set up a new Ubuntu server: install nginx, configure SSL with Let's Encrypt, deploy the Flask app, and set up monitoring with Prometheus.",
];

export default function NewWorkflow() {
  const [description, setDescription] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!description.trim()) return;

    setLoading(true);
    setError("");

    try {
      const res = await createWorkflow(description);
      navigate(`/workflow/${res.data.id}`);
    } catch (err: any) {
      setError(err.response?.data?.error || "Something went wrong. Check your API key.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold mb-2">Create Workflow</h1>
      <p className="text-slate-400 mb-8">
        Describe what you want to automate in plain English. FlowForge will break it into executable steps.
      </p>

      <form onSubmit={handleSubmit}>
        <div className="relative">
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Describe your automation workflow..."
            rows={6}
            className="w-full bg-slate-800/50 border border-slate-700/50 rounded-2xl p-5 text-white placeholder-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/50 focus:border-indigo-500/50 resize-none text-lg"
            disabled={loading}
          />
          {loading && (
            <div className="absolute inset-0 bg-slate-900/50 rounded-2xl flex items-center justify-center backdrop-blur-sm">
              <div className="flex items-center gap-3">
                <div className="w-5 h-5 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin" />
                <span className="text-indigo-400 font-medium">AI is parsing your workflow...</span>
              </div>
            </div>
          )}
        </div>

        {error && (
          <div className="mt-4 bg-red-500/10 border border-red-500/30 rounded-xl p-4 text-red-400 text-sm">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading || !description.trim()}
          className="mt-4 w-full bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 disabled:text-slate-500 px-6 py-3.5 rounded-xl font-semibold text-lg transition-all shadow-lg shadow-indigo-500/20 hover:shadow-indigo-500/40 disabled:shadow-none"
        >
          {loading ? "Processing..." : "Generate Workflow"}
        </button>
      </form>

      <div className="mt-10">
        <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-4">
          Try an example
        </h2>
        <div className="grid gap-3">
          {EXAMPLES.map((ex, i) => (
            <button
              key={i}
              onClick={() => setDescription(ex)}
              className="text-left bg-slate-800/30 border border-slate-700/50 rounded-xl p-4 text-sm text-slate-300 hover:border-indigo-500/50 hover:text-white transition-all"
            >
              {ex}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
