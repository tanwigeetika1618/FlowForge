<div align="center">

# FlowForge

### Plain English → Automated Workflows

Describe what you want to automate in natural language.
FlowForge breaks it into steps, generates executable code, and runs it — with safety guardrails.

[![Python](https://img.shields.io/badge/Python-3.12-3670A0?logo=python&logoColor=ffdd54)](https://python.org)
[![Django](https://img.shields.io/badge/Django-6.0-092E20?logo=django)](https://djangoproject.com)
[![React](https://img.shields.io/badge/React-18-61DAFB?logo=react)](https://react.dev)
[![Claude](https://img.shields.io/badge/Claude-AI-cc785c?logo=anthropic)](https://anthropic.com)
[![Docker](https://img.shields.io/badge/Docker-Ready-0db7ed?logo=docker)](https://docker.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

</div>

---

## What is FlowForge?

FlowForge is a natural language workflow automation engine. Instead of manually writing scripts, playbooks, and cron jobs, you **describe what you want in plain English** and FlowForge handles the rest:

1. **Describe** — Write what you want automated in plain English
2. **Review** — AI breaks it into structured steps (Python, Ansible, or Shell)
3. **Generate** — Executable code is auto-generated for each step
4. **Approve** — Review the code; destructive actions require explicit approval
5. **Execute** — Run the workflow and monitor results in real-time

### Example

> *"Every Friday at 6pm, backup the production database to S3, run a security scan on the server, and send a summary report to Slack."*

FlowForge converts this into:
| Step | Type | Action |
|------|------|--------|
| 1 | Python | Connect to DB, run pg_dump, upload to S3 |
| 2 | Ansible | Run security scan playbook on target servers |
| 3 | Python | Collect results, format report, POST to Slack webhook |

---

## Features

- **Natural Language Input** — No YAML, no JSON configs, just describe what you want
- **AI-Powered Parsing** — Claude breaks descriptions into atomic, executable steps
- **Multi-Runtime** — Generates Python scripts, Ansible playbooks, or Shell commands
- **Safety First** — Destructive actions are flagged and require manual approval
- **Beautiful Dashboard** — React-based UI to create, review, approve, and monitor workflows
- **Execution Tracking** — Full history of every run with per-step output and error logs
- **Scheduling** — Cron-based scheduling for recurring workflows
- **Docker Ready** — One command to deploy the entire stack

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Django, Django REST Framework |
| Frontend | React, TypeScript, Tailwind CSS |
| AI Engine | Anthropic Claude API |
| Automation | Ansible, Python subprocess |
| Infrastructure | Docker, docker-compose |

---

## Quick Start

### Prerequisites

- Python 3.10+
- Node.js 18+
- [Anthropic API key](https://console.anthropic.com/)

### 1. Clone & Setup

```bash
git clone https://github.com/tanwigeetika1618/FlowForge.git
cd FlowForge

# Create .env from template
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Backend runs at `http://localhost:8000`

### 3. Frontend

```bash
cd frontend
npm install
npm start
```

Frontend runs at `http://localhost:3000`

### Docker (Alternative)

```bash
docker-compose up --build
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/stats/` | Dashboard statistics |
| `GET` | `/api/workflows/` | List all workflows |
| `POST` | `/api/workflows/` | Create workflow from natural language |
| `GET` | `/api/workflows/:id/` | Get workflow details with steps |
| `POST` | `/api/workflows/:id/generate_code/` | Generate executable code for steps |
| `POST` | `/api/workflows/:id/approve/` | Approve workflow for execution |
| `POST` | `/api/workflows/:id/execute/` | Execute the workflow |
| `GET` | `/api/executions/` | List all execution records |

---

## Project Structure

```
FlowForge/
├── backend/
│   ├── flowforge/          # Django project settings
│   ├── workflows/
│   │   ├── models.py       # Workflow, Step, Execution models
│   │   ├── views.py        # REST API views
│   │   ├── serializers.py  # DRF serializers
│   │   ├── ai_engine.py    # Claude AI integration
│   │   ├── executor.py     # Workflow execution engine
│   │   └── admin.py        # Django admin config
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/client.ts   # API client & types
│       ├── pages/          # Dashboard, NewWorkflow, Detail, Executions
│       └── App.tsx         # Router & layout
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

---

## Roadmap

- [ ] Webhook triggers (GitHub, Slack, PagerDuty)
- [ ] Workflow templates library
- [ ] Multi-user auth & RBAC
- [ ] Cron scheduler daemon
- [ ] Kubernetes deployment manifests
- [ ] Workflow versioning & rollback
- [ ] Slack/Teams notifications
- [ ] Terraform & CloudFormation support

---

## Contributing

Contributions are welcome! Please open an issue first to discuss what you'd like to change.

---

## License

MIT License — see [LICENSE](LICENSE) for details.
