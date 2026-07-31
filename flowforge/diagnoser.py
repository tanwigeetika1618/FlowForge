"""AI diagnoser — use Gemini or Claude to diagnose genuinely new CI failures."""

from __future__ import annotations

import json
import logging

from .config import ANTHROPIC_API_KEY, GEMINI_API_KEY, AI_PROVIDER, AI_MODEL
from .pattern import Pattern

logger = logging.getLogger(__name__)

DIAGNOSIS_PROMPT = """You are FlowForge, an AI that analyzes CI/build failure logs and creates 
structured failure patterns so the team never has to re-diagnose the same problem.

Given a CI failure log, you must:
1. Identify the root cause (not just the symptom)
2. Classify the failure type
3. Write a clear fix description
4. Create a log_pattern (a substring or regex) that would match this type of failure in future logs
5. Determine if this can be auto-fixed with a command

Respond ONLY with valid JSON:
{
  "title": "Short descriptive title (e.g., 'OpenAPI spec drift on new route')",
  "trigger_type": "ci_failure|build_error|test_failure|lint_error|config_error",
  "log_pattern": "A substring or regex that identifies this failure pattern in logs",
  "cause": "Root cause explanation (1-2 sentences)",
  "fix_description": "How to fix it (1-2 sentences)",
  "fix_steps": ["Step 1", "Step 2", "..."],
  "auto_fixable": false,
  "auto_fix_command": "",
  "tags": ["relevant", "tags"],
  "estimated_tokens_per_diagnosis": 1500
}

Guidelines:
- The log_pattern should be GENERAL enough to match similar failures, not just this exact one
- For example, if the error is about a specific file, use a regex that matches any file
- The fix_steps should be actionable by a developer
- Mark auto_fixable=true only for trivial fixes (e.g., 'run yarn fix', 'run prettier --write')
- Tags help with search — include the tool name, error category, and affected area"""


def _diagnose_with_gemini(user_prompt: str) -> tuple[str, int]:
    """Diagnose using Google Gemini."""
    from google import genai

    client = genai.Client(api_key=GEMINI_API_KEY)
    model = AI_MODEL or "gemini-2.5-flash"

    response = client.models.generate_content(
        model=model,
        contents=f"{DIAGNOSIS_PROMPT}\n\n{user_prompt}",
    )

    text = response.text.strip()
    tokens_used = 0
    if response.usage_metadata:
        tokens_used = (
            (response.usage_metadata.prompt_token_count or 0)
            + (response.usage_metadata.candidates_token_count or 0)
        )
    return text, tokens_used


def _diagnose_with_anthropic(user_prompt: str) -> tuple[str, int]:
    """Diagnose using Anthropic Claude."""
    import anthropic

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    model = AI_MODEL or "claude-sonnet-4-20250514"

    message = client.messages.create(
        model=model,
        max_tokens=2048,
        system=DIAGNOSIS_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )

    text = message.content[0].text.strip()
    tokens_used = (message.usage.input_tokens or 0) + (message.usage.output_tokens or 0)
    return text, tokens_used


def diagnose_failure(
    log_text: str,
    repo_name: str = "",
    ci_system: str = "",
) -> Pattern | None:
    """Diagnose a CI failure and return a new Pattern, or None if diagnosis fails."""
    api_key = GEMINI_API_KEY if AI_PROVIDER == "gemini" else ANTHROPIC_API_KEY
    if not api_key:
        logger.error("%s API key not set — cannot diagnose new failures",
                     "GEMINI_API_KEY" if AI_PROVIDER == "gemini" else "ANTHROPIC_API_KEY")
        return None

    context_parts = ["CI failure log:"]
    if repo_name:
        context_parts.insert(0, f"Repository: {repo_name}")
    if ci_system:
        context_parts.insert(1, f"CI system: {ci_system}")
    context_parts.append(log_text[-8000:])
    user_prompt = "\n".join(context_parts)

    try:
        if AI_PROVIDER == "gemini":
            response_text, tokens_used = _diagnose_with_gemini(user_prompt)
        else:
            response_text, tokens_used = _diagnose_with_anthropic(user_prompt)

        if response_text.startswith("```"):
            response_text = response_text.split("\n", 1)[1]
            response_text = response_text.rsplit("```", 1)[0]

        data = json.loads(response_text)
        data["estimated_tokens_per_diagnosis"] = tokens_used or 1500

        if repo_name:
            data.setdefault("contexts", []).append(repo_name)

        return Pattern.from_dict(data)

    except Exception as e:
        logger.error("AI diagnosis failed: %s", e)
        return None


def estimate_tokens(log_text: str) -> int:
    """Rough estimate of tokens a diagnosis would cost."""
    prompt_tokens = len(DIAGNOSIS_PROMPT.split()) + len(log_text[-8000:].split())
    return int(prompt_tokens * 1.3) + 500
