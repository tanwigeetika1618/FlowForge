import React from "react";
import { BrowserRouter as Router, Routes, Route, Link, useLocation } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import NewWorkflow from "./pages/NewWorkflow";
import WorkflowDetail from "./pages/WorkflowDetail";
import Executions from "./pages/Executions";

function NavLink({ to, children }: { to: string; children: React.ReactNode }) {
  const location = useLocation();
  const isActive = location.pathname === to || (to !== "/" && location.pathname.startsWith(to));
  return (
    <Link
      to={to}
      className={`px-4 py-2 rounded-lg text-sm font-medium transition-all ${
        isActive
          ? "bg-indigo-600 text-white shadow-lg shadow-indigo-500/30"
          : "text-slate-300 hover:text-white hover:bg-slate-700"
      }`}
    >
      {children}
    </Link>
  );
}

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-slate-900 text-white">
        <nav className="border-b border-slate-700/50 bg-slate-900/80 backdrop-blur-xl sticky top-0 z-50">
          <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
            <Link to="/" className="flex items-center gap-3 group">
              <div className="w-9 h-9 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center text-lg font-bold shadow-lg shadow-indigo-500/20 group-hover:shadow-indigo-500/40 transition-shadow">
                F
              </div>
              <span className="text-xl font-bold bg-gradient-to-r from-indigo-400 to-purple-400 bg-clip-text text-transparent">
                FlowForge
              </span>
            </Link>
            <div className="flex gap-2">
              <NavLink to="/">Dashboard</NavLink>
              <NavLink to="/new">New Workflow</NavLink>
              <NavLink to="/executions">Executions</NavLink>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto px-6 py-8">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/new" element={<NewWorkflow />} />
            <Route path="/workflow/:id" element={<WorkflowDetail />} />
            <Route path="/executions" element={<Executions />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
