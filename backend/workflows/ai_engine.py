import json
import logging

import anthropic
from django.conf import settings

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are FlowForge, an AI that converts natural language workflow 
descriptions into structured, executable automation steps.

When the user describes a workflow, you must:
1. Break it into ordered steps
2. Classify each step as "python", "ansible", or "shell"
3. Detect if any step is destructive (deletes data, modifies production, etc.)
4. Extract scheduling info if mentioned (e.g., "every Friday at 6pm")
5. Generate a concise workflow name

Respond ONLY with valid JSON in this exact format:
{
  "name": "Short Workflow Name",
  "schedule": "cron expression or empty string",
  "is_destructive": true/false,
  "steps": [
    {
      "order": 1,
      "name": "Step Name",
      "description": "What this step does",
      "step_type": "python|ansible|shell",
      "is_destructive": false,
      "requires_approval": false,
      "action_description": "Detailed description of the action for code generation",
      "config": {}
    }
  ]
}

Guidelines:
- Use "ansible" for infrastructure tasks (server config, package installs, service management)
- Use "python" for data processing, API calls, notifications, file operations
- Use "shell" for simple CLI commands
- Mark destructive steps (DELETE, DROP, rm -rf, service stop) with is_destructive: true
- Steps that are destructive should also have requires_approval: true
- For schedules, convert human language to cron (e.g., "every Friday at 6pm" → "0 18 * * 5")
- Keep step names short and action-oriented
- Each step should be atomic and independently executable"""


def parse_workflow(description: str) -> dict:
    """Use Claude to parse a natural language workflow description into structured steps."""
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2048,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": description},
        ],
    )

    response_text = message.content[0].text.strip()

    if response_text.startswith("```"):
        response_text = response_text.split("\n", 1)[1]
        response_text = response_text.rsplit("```", 1)[0]

    return json.loads(response_text)


CODE_GEN_PROMPT = """You are a code generator for FlowForge automation platform.

Given a step description, generate production-ready, executable code.

Rules:
- For Python: generate a complete, runnable script with proper error handling and logging
- For Ansible: generate a valid YAML playbook with proper indentation  
- For Shell: generate a bash script with set -euo pipefail
- Include print/debug statements so execution output is informative
- Use environment variables for secrets (never hardcode)
- Add a main() function for Python scripts
- The code should be self-contained and ready to execute

Respond with ONLY the code, no markdown fences, no explanations."""


def generate_step_code(step_name: str, step_description: str, step_type: str, config: dict) -> str:
    """Generate executable code for a workflow step."""
    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    prompt = (
        f"Step name: {step_name}\n"
        f"Description: {step_description}\n"
        f"Type: {step_type}\n"
        f"Config: {json.dumps(config)}\n\n"
        f"Generate {step_type} code for this step."
    )

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        system=CODE_GEN_PROMPT,
        messages=[
            {"role": "user", "content": prompt},
        ],
    )

    return message.content[0].text.strip()
