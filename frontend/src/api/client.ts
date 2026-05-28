import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:8000/api",
  headers: { "Content-Type": "application/json" },
});

export interface Step {
  id: string;
  order: number;
  name: string;
  description: string;
  step_type: "python" | "ansible" | "shell";
  action: string;
  is_destructive: boolean;
  requires_approval: boolean;
  config: Record<string, unknown>;
  status: string;
}

export interface Workflow {
  id: string;
  name: string;
  description: string;
  status: string;
  schedule: string;
  is_destructive: boolean;
  steps: Step[];
  generated_code: string;
  generated_playbook: string;
  step_count?: number;
  created_at: string;
  updated_at: string;
}

export interface Execution {
  id: string;
  workflow: string;
  workflow_name: string;
  status: string;
  started_at: string | null;
  finished_at: string | null;
  output: string;
  error: string;
  step_results: Array<{
    step_id: string;
    name: string;
    status: string;
    output?: string;
    error?: string;
  }>;
  triggered_by: string;
}

export interface DashboardStats {
  total_workflows: number;
  active_workflows: number;
  total_executions: number;
  successful_executions: number;
  failed_executions: number;
}

export const getStats = () => api.get<DashboardStats>("/stats/");

export const getWorkflows = () => api.get<{ results: Workflow[] }>("/workflows/");
export const getWorkflow = (id: string) => api.get<Workflow>(`/workflows/${id}/`);
export const createWorkflow = (description: string) =>
  api.post<Workflow>("/workflows/", { description });
export const deleteWorkflow = (id: string) => api.delete(`/workflows/${id}/`);

export const generateCode = (id: string) =>
  api.post<Workflow>(`/workflows/${id}/generate_code/`);
export const approveWorkflow = (id: string) =>
  api.post<Workflow>(`/workflows/${id}/approve/`);
export const executeWorkflow = (id: string) =>
  api.post<Execution>(`/workflows/${id}/execute/`);

export const getExecutions = () =>
  api.get<{ results: Execution[] }>("/executions/");
export const getExecution = (id: string) =>
  api.get<Execution>(`/executions/${id}/`);

export default api;
